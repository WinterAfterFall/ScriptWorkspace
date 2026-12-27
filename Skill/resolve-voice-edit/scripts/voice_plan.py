"""Plan edits to WAF's spoken-script timeline. Never touches Resolve: reads and writes state.json.

A state is a list of pieces in timeline order. Every frame number is a SOURCE frame, except
`gap`, the empty timeline frames in front of the piece:
  {name, path, color, part, vi, vo, ai, ao, gap}   picture vi..vo, sound ai..ao

  python -I voice_plan.py WORKDIR show
  python -I voice_plan.py WORKDIR audio                      extract 16 kHz wavs (ffmpeg)
  python -I voice_plan.py WORKDIR cut 90.2-94.3 1:48-1:57.6  remove timeline ranges
  python -I voice_plan.py WORKDIR edges                      trim desk noise at clip ends (sound only)
  python -I voice_plan.py WORKDIR parts parts.json           [{"start_clip":"1.mp4","name":"01 Hook"}, ...]
  python -I voice_plan.py WORKDIR gaps [--target .5] [--part-gap 2]
  python -I voice_plan.py WORKDIR knocks                     list knocks between words, cuts nothing
  python -I voice_plan.py WORKDIR preview                    preview.wav of the planned edit
  python -I voice_plan.py WORKDIR srt OLD.srt NEW.srt        move subtitles from the snapshot to the plan
  python -I voice_plan.py WORKDIR points OUT_BASE            OUT_BASE.json / .txt with the join points
  python -I voice_plan.py WORKDIR undo                       go back one plan step
"""
import argparse, copy, json, math, os, re, subprocess, sys, wave
import numpy as np

SR, HOP, WIN = 16000, 160, 512            # 10 ms steps
AUDIBLE = 800 / 32768                     # quieter tails are not heard as speech
COLORS = ["Blue", "Teal", "Green", "Yellow", "Orange", "Pink", "Purple", "Navy", "Lime", "Violet", "Tan",
          "Chocolate", "Apricot", "Olive", "Beige", "Brown"]


def load(w):
    return json.load(open(os.path.join(w, "state.json"), encoding="utf-8"))


def save(w, st, step):
    p = os.path.join(w, "state.json")
    hist = os.path.join(w, "history"); os.makedirs(hist, exist_ok=True)
    n = 1 + max([int(f[:3]) for f in os.listdir(hist)] or [0])
    os.replace(p, os.path.join(hist, "%03d before %s.json" % (n, step)))
    json.dump(st, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def tc(sec):
    return "%d:%05.2f" % divmod(round(sec, 2), 60)


def sec(s):
    v = 0.0
    for x in s.split(":"):
        v = v * 60 + float(x)
    return v


def layout(pieces):
    """timeline start frame of every piece, counted from the start of the timeline"""
    out, t = [], 0
    for p in pieces:
        t += p["gap"]; out.append(t); t += p["vo"] - p["vi"]
    return out, t


def wav_path(w, p):
    key = re.sub(r"[^\w.-]", "_", os.path.splitext(p["name"])[0])
    return os.path.join(w, "wav", key + ".wav")


_cache = {}


def sound(w, p, fps, a=None, b=None):
    f = wav_path(w, p)
    if f not in _cache:
        with wave.open(f) as h:
            assert h.getframerate() == SR and h.getnchannels() == 1, f
            _cache[f] = np.frombuffer(h.readframes(h.getnframes()), np.int16).astype(np.float32) / 32768
    a = p["ai"] if a is None else a; b = p["ao"] if b is None else b
    return _cache[f][round(a / fps * SR):round(b / fps * SR)]


def spectrum(x):
    n = max(0, (len(x) - WIN) // HOP)
    if not n:
        return n, np.zeros(0), np.zeros(0), np.zeros(0)
    f = np.stack([x[i * HOP:i * HOP + WIN] for i in range(n)])
    pk = np.abs(f[:, :HOP]).max(1)
    F = np.abs(np.fft.rfft(f * np.hanning(WIN))) ** 2 / WIN / 192
    q = np.fft.rfftfreq(WIN, 1 / SR)
    db = lambda z: 10 * np.log10(z.sum(1) + 1e-10)
    return n, pk, db(F[:, (q > 600) & (q < 7500)]), db(F)


def speech_edges(x):
    """(first, last) 10 ms step to keep: just before the first word, just after the last one"""
    n, pk, hi, lo = spectrum(x)
    A = hi > -52                                        # speech band; desk knocks sit below 600 Hz
    if n < 40:
        return None
    good = np.where(np.convolve(A, np.ones(40), "valid") >= 26)[0]   # 0.4 s that is mostly speech
    if not len(good):
        return None
    s, e = good[0], good[-1] + 40
    while not A[s]: s += 1
    while s > 0 and A[max(0, s - 4):s].any(): s -= 1
    while not A[e - 1]: e -= 1
    while e < n and A[e:e + 4].any(): e += 1
    # a quiet voiced tail (or onset) may still touch the word: keep it, a clipped word is worse than a soft knock
    q = s
    while q > 0 and s - q < 30 and lo[q - 1] > -50: q -= 1
    u = e
    while u < n and u - e < 30 and lo[u] > -50: u += 1
    p = q
    while p > 0 and s - p < 12 and lo[p - 1] < -50: p -= 1
    p = min(p, max(0, s - 3)); t = u
    while t < n and t - e < 20 and (t - e < 6 or lo[t] < -50): t += 1
    return int(p), int(t if t < n - 1 else len(x) // HOP), lo


def audible(x):
    """boolean per 10 ms: is speech heard here (blips under 70 ms standing alone are dropped)"""
    n, pk, hi, lo = spectrum(x)
    sp = (pk > AUDIBLE) | (hi > -47); i = 0
    while i < n:
        if sp[i]:
            j = i
            while j < n and sp[j]: j += 1
            if j - i < 7 and not sp[max(0, i - 15):i].any() and not sp[j:j + 15].any(): sp[i:j] = False
            i = j
        else:
            i += 1
    return sp, pk


def split_piece(p, a, b):
    """piece without source frames a..b"""
    L, R = dict(p), dict(p)
    L["vo"] = a; L["ao"] = min(p["ao"], a); R["vi"] = b; R["ai"] = max(p["ai"], b); R["gap"] = 0
    return [q for q in (L, R) if q["vo"] > q["vi"]]


def clean(pieces):
    for p in pieces:                                    # a piece whose sound was all removed keeps a silent picture
        if p["ao"] <= p["ai"]: p["ai"] = p["ao"] = p["vi"]
    return pieces


def do_cut(st, ranges):
    fps = st["fps"]; P = st["pieces"]
    R = sorted([round(a * fps), round(b * fps)] for a, b in ranges)
    assert all(a < b for a, b in R) and all(R[i][1] <= R[i + 1][0] for i in range(len(R) - 1)), "ranges overlap or are reversed"
    pos, end = layout(P); assert R[-1][1] <= end + 1, "range is past the end of the timeline"
    out = []; carry = 0                                 # a removed clip hands its leading gap to the next one
    for p, s in zip(P, pos):
        g0 = s - p["gap"]
        gap = carry + p["gap"] - sum(max(0, min(b, s) - max(a, g0)) for a, b in R)
        cur = [dict(p)]
        for a, b in reversed(R):
            x, y = max(a, s), min(b, s + p["vo"] - p["vi"])
            if x < y and cur:
                cur = split_piece(cur[0], p["vi"] + x - s, p["vi"] + y - s) + cur[1:]
        if cur: cur[0]["gap"] = gap; carry = 0
        else: carry = gap
        out += cur
    st["pieces"] = clean(out)
    print("removed %.2f s: %s -> %s" % (sum(b - a for a, b in R) / fps, tc(end / fps), tc(layout(out)[1] / fps)))


def do_edges(w, st):
    fps = st["fps"]; doubt = []
    pos, _ = layout(st["pieces"])
    for k, p in enumerate(st["pieces"]):
        prev = st["pieces"][k - 1] if k else None; nxt = st["pieces"][k + 1] if k + 1 < len(st["pieces"]) else None
        # an edge that continues the same recording is a cut inside speech, not a clip end
        head = not (prev and prev["path"] == p["path"]); tail = not (nxt and nxt["path"] == p["path"])
        r = speech_edges(sound(w, p, fps)) if p["ao"] > p["ai"] else None
        if r is None:
            print("NO SPEECH  %-10s %s (left as it is)" % (p["name"], tc(pos[k] / fps))); continue
        a, b, lo = r; top = lambda z: round(float(z.max())) if len(z) else -99
        ai = p["ai"] + max(0, math.floor(a / 100 * fps)) if head else p["ai"]
        ao = min(p["ao"], p["ai"] + math.ceil(b / 100 * fps) + 1) if tail else p["ao"]
        h, t = top(lo[:a]) if head else -99, top(lo[b:]) if tail else -99
        if h > -30: doubt.append((tc((pos[k] + p["ai"] - p["vi"]) / fps), p["name"], "head", "%.2f s" % ((ai - p["ai"]) / fps), h))
        if t > -30: doubt.append((tc((pos[k] + ao - p["vi"]) / fps), p["name"], "tail", "%.2f s" % ((p["ao"] - ao) / fps), t))
        print("%-10s %s  head -%.2f s (loudest %d dB)  tail -%.2f s (loudest %d dB)" % (
            p["name"], tc(pos[k] / fps), (ai - p["ai"]) / fps, h, (p["ao"] - ao) / fps, t))
        p["ai"], p["ao"] = ai, ao
    print("\nCHECK THESE (loud sound removed, could be a word):", len(doubt))
    for d in doubt: print("  ", *d)


def pads(w, st):
    out = []
    for p in st["pieces"]:
        sp, _ = audible(sound(w, p, st["fps"])); L = max(0, len(sp))
        if not sp.any():
            out.append((0, 0)); continue
        h = int(np.argmax(sp)); t = max(0, (p["ao"] - p["ai"]) / st["fps"] * 100 - (L - int(np.argmax(sp[::-1]))))
        out.append((int(h * st["fps"] / 100), int(t * st["fps"] / 100)))
    return out


def heard(P, D, k):
    """silence in frames between the last word of k and the first word of k+1"""
    a, b = P[k], P[k + 1]
    return D[k][1] + a["vo"] - a["ao"] + b["gap"] + b["ai"] - b["vi"] + D[k + 1][0]


def do_gaps(w, st, target, part_gap):
    fps = st["fps"]; P = st["pieces"]; T = round(target * fps); D = pads(w, st); before = layout(P)[1]
    assert all(p.get("part") for p in P), "run `parts` first, or the part joins get squeezed as well"
    changed = 0; flags = []
    closed = sum(p["gap"] > 0 for p in P)
    for p in P: p["gap"] = 0                            # empty timeline shows black: always closed
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; same = a["part"] == b["part"]; g = heard(P, D, k)
        lim = T if same else round(part_gap * fps)
        if g <= lim: continue
        x = g - lim
        ta, hb = a["vo"] - a["ao"], b["ai"] - b["vi"]; c1 = min(ta, max(x // 2, x - hb)); c2 = min(hb, x - c1)
        a["vo"] -= c1; b["vi"] += c2; changed += 1
        if x - c1 - c2 > 1: flags.append("%s -> %s still %.2f s" % (a["name"], b["name"], heard(P, D, k) / fps))
    out = []; pos, _ = layout(P); inner = []
    for p, s in zip(P, pos):
        sp, pk = audible(sound(w, p, fps)); cur = [dict(p)]
        if sp.any():
            i, end = int(np.argmax(sp)), len(sp) - int(np.argmax(sp[::-1])); found = []
            while i < end:
                if sp[i]: i += 1; continue
                j = i
                while not sp[j]: j += 1
                x = round((j - i) / 100 * fps) - T
                if x > 0:
                    at = tc((s + p["ai"] - p["vi"]) / fps + i / 100); top = round(float(20 * np.log10(pk[i + 3:j - 3].max() + 1e-5)))
                    if top > -30: flags.append("%s %s pause %.2f s has a sound inside (%d dB): listen, not cut" % (p["name"], at, (j - i) / 100, top))
                    elif x > 1:
                        a = p["ai"] + round(i / 100 * fps) + math.ceil(T / 2); found.append((a, a + x)); inner.append((p["name"], at, (j - i) / 100))
                i = j
            for a, b in reversed(found): cur = split_piece(cur[0], a, b) + cur[1:]
        out += cur
    st["pieces"] = clean(out)
    print("empty gaps closed: %d | between clips: %d squeezed | inside clips: %d squeezed to %.2f s" % (closed, changed, len(inner), target))
    for n, at, l in inner: print("   %-10s %s  %.2f s" % (n, at, l))
    for f in flags: print("CHECK", f)
    D = pads(w, st); P = st["pieces"]
    H = [heard(P, D, k) / fps for k in range(len(P) - 1) if P[k]["part"] == P[k + 1]["part"]]
    J = [heard(P, D, k) / fps for k in range(len(P) - 1) if P[k]["part"] != P[k + 1]["part"]]
    print("longest silence between clips of one part: %.2f s | at part joins: %s" % (max(H or [0]), " ".join("%.2f" % j for j in J)))
    print("length %s -> %s" % (tc(before / fps), tc(layout(P)[1] / fps)))


def do_parts(st, spec):
    """spec rows: start_clip (first clip of the part, matched in order) or start (timeline time); name; color optional"""
    P = st["pieces"]; fps = st["fps"]; pos, _ = layout(P); first = []
    for q, s in enumerate(spec):
        lo = first[-1] + 1 if first else 0
        if "start" in s:
            f = round(sec(str(s["start"])) * fps); k = min(range(len(P)), key=lambda i: abs(pos[i] - f))
            assert abs(pos[k] - f) <= fps, "part %r does not start at a clip edge (nearest %s): cut there first" % (s["name"], tc(pos[k] / fps))
        else:
            k = next((i for i in range(lo, len(P)) if P[i]["name"] == s["start_clip"]), None)
            assert k is not None, "clip %s not found after the previous part" % s["start_clip"]
        assert k >= lo and (q or k == 0), "parts must be in timeline order and start at the first clip"
        first.append(k)
    used = [s.get("color") or COLORS[q % len(COLORS)] for q, s in enumerate(spec)]
    assert all(used[i] != used[i + 1] for i in range(len(used) - 1)), "neighbouring parts need different colours"
    for q, k in enumerate(first):
        for p in P[k:first[q + 1] if q + 1 < len(first) else len(P)]: p["part"], p["color"] = spec[q]["name"], used[q]
        print("%-28s %8s  %-10s %s" % (spec[q]["name"], tc(pos[k] / fps), P[k]["name"], used[q]))


def do_knocks(w, st):
    fps = st["fps"]; pos, _ = layout(st["pieces"]); n_ = 0
    for p, s in zip(st["pieces"], pos):
        n, pk, hi, lo = spectrum(sound(w, p, fps)); act = lo > -45; i = 0
        while i < n:
            if not act[i]: i += 1; continue
            j = i
            while j < n and act[j]: j += 1
            if hi[i:j].max() < -48 and lo[i:j].max() > -40 and not act[max(0, i - 8):i].any() and not act[j:j + 8].any():
                n_ += 1; print("%s  %-10s %.2f s  %d dB" % (tc((s + p["ai"] - p["vi"]) / fps + i / 100), p["name"], (j - i) / 100, lo[i:j].max()))
            i = j
    print("knocks between words:", n_, "(listed for the user to hear, nothing was cut)")


def do_preview(w, st):
    fps = st["fps"]; pos, end = layout(st["pieces"]); y = np.zeros(round(end / fps * SR) + SR, np.float32)
    for p, s in zip(st["pieces"], pos):
        x = sound(w, p, fps); a = round((s + p["ai"] - p["vi"]) / fps * SR); y[a:a + len(x)] = x
    f = os.path.join(w, "preview.wav")
    with wave.open(f, "wb") as h:
        h.setnchannels(1); h.setsampwidth(2); h.setframerate(SR); h.writeframes((y * 32767).astype(np.int16).tobytes())
    P = st["pieces"]; same = lambda a, b: a["path"] == b["path"] and a["vo"] == b["vi"] and not b["gap"]
    J = [pos[k] / fps for k in range(1, len(P)) if not same(P[k - 1], P[k])]
    print(f, tc(end / fps)); print("joins to re-transcribe:", " ".join("%.1f-%.1f" % (max(0, j - 4), j + 4) for j in J))


def do_srt(st, src, dst):
    fps = st["fps"]; B = st["base"]; P = st["pieces"]; bp, _ = layout(B); np_, _ = layout(P); n = 0; out = []; lost = []
    def when(s): h, m, x = s.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
    def show(t): m = round(t * 1000); return "%02d:%02d:%02d,%03d" % (m // 3600000, m // 60000 % 60, m // 1000 % 60, m % 1000)
    for blk in re.split(r"\r?\n\r?\n+", open(src, encoding="utf-8-sig").read().strip()):
        L = blk.splitlines(); a, b = [when(z.strip()) * fps for z in L[1].split("-->")]; hit = []
        for p, s in zip(B, bp):                         # old time -> source frame -> new time
            x, y = max(a, s) - s + p["vi"], min(b, s + p["vo"] - p["vi"]) - s + p["vi"]
            for q, t in zip(P, np_):
                if q["path"] == p["path"] and min(y, q["vo"]) > max(x, q["vi"]):
                    hit.append((t + max(x, q["vi"]) - q["vi"], t + min(y, q["vo"]) - q["vi"]))
        kept = sum(d - c for c, d in hit)
        if not hit or kept < .35 * (b - a): lost.append(" ".join(L[2:])); continue
        n += 1; out.append("%d\n%s --> %s\n%s" % (n, show(min(h[0] for h in hit) / fps), show(max(h[1] for h in hit) / fps), "\n".join(L[2:])))
    open(dst, "w", encoding="utf-8").write("\n\n".join(out) + "\n"); print(dst, n, "lines | dropped with the cuts:", len(lost))
    for l in lost: print("  -", l)


def points(st):
    P = st["pieces"]; pos, end = layout(P); out = []
    for k, p in enumerate(P):
        if k == 0 or p["part"] != P[k - 1]["part"]:
            if out: out[-1]["end_frame"] = pos[k]; out[-1]["last_clip"] = P[k - 1]["name"]
            out.append(dict(part=len(out) + 1, name=p["part"], start_frame=pos[k], end_frame=end, first_clip=p["name"], last_clip=P[-1]["name"]))
    return out, end


def do_points(st, base):
    assert all(p["gap"] == 0 for p in st["pieces"]), "there are still empty gaps: run `gaps` first"
    assert st["pieces"] == st["base"], "plan not applied to Resolve yet: save the points only after the last apply"
    fps = st["fps"]; out, end = points(st)
    f = lambda x: "%02d:%02d:%02d:%02d" % (x // fps // 3600, x // fps // 60 % 60, x // fps % 60, x % fps)
    json.dump(dict(source_project=st["project"], timeline=st["timeline"], fps=fps, total_frames=end,
                   note="frames count from the start of the exported file; cut at start_frame of parts 2 and up", parts=out),
              open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["จุดตัดแบ่ง %d จุด ของไฟล์ export จาก %s / %s (%d fps, นับจากต้นไฟล์)" % (len(out) - 1, st["project"], st["timeline"], fps), ""]
    L += ["จุด %2d  %s  เฟรม %6d  ก่อน %s  (%s)" % (x["part"] - 1, f(x["start_frame"]), x["start_frame"], x["name"], x["first_clip"]) for x in out[1:]]
    L.append("จบไฟล์  %s  เฟรม %d" % (f(end), end)); open(base + ".txt", "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument("work"); A.add_argument("cmd", choices="show audio cut edges parts gaps knocks preview srt points undo".split())
    A.add_argument("args", nargs="*"); A.add_argument("--target", type=float, default=.5); A.add_argument("--part-gap", type=float, default=2.0)
    a = A.parse_args(); w = a.work; st = load(w); old = copy.deepcopy(st)
    if a.cmd == "show":
        pos, end = layout(st["pieces"])
        for p, s in zip(st["pieces"], pos): print("%8s %-10s %6.2f s  %-10s %s" % (tc(s / st["fps"]), p["name"], (p["vo"] - p["vi"]) / st["fps"], p["color"], p.get("part") or ""))
        print("length", tc(end / st["fps"]), "| plan differs from Resolve:", st["pieces"] != st["base"])
    elif a.cmd == "audio":
        os.makedirs(os.path.join(w, "wav"), exist_ok=True); seen = {}
        for p in st["pieces"]:
            f = wav_path(w, p); assert seen.setdefault(f, p["path"]) == p["path"], "two recordings share the name " + p["name"]
        for f, src in seen.items():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), f], check=True)
        print("wavs:", len(seen))
    elif a.cmd == "cut": do_cut(st, [tuple(sec(x) for x in r.split("-")) for r in a.args])
    elif a.cmd == "edges": do_edges(w, st)
    elif a.cmd == "parts": do_parts(st, json.load(open(a.args[0], encoding="utf-8")))
    elif a.cmd == "gaps": do_gaps(w, st, a.target, a.part_gap)
    elif a.cmd == "knocks": do_knocks(w, st)
    elif a.cmd == "preview": do_preview(w, st)
    elif a.cmd == "srt": do_srt(st, *a.args)
    elif a.cmd == "points": do_points(st, a.args[0])
    elif a.cmd == "undo":
        h = os.path.join(w, "history"); f = sorted(os.listdir(h))[-1]; os.replace(os.path.join(h, f), os.path.join(w, "state.json")); print("back to", f); return
    if st != old: save(w, st, a.cmd)


if __name__ == "__main__":
    main()
