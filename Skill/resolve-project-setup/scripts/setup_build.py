"""Plan a WAF video timeline and build it as timeline XML. Offline: never talks to Resolve.

  setup_build.py points CUTPOINTS.json PLAN.json [--name "Astra Yao"]   plan from the saved split points
  setup_build.py times  MEDIA TIMES.json PLAN.json [--name ...]         plan from times read in the SRT, snapped to silence
  setup_build.py show   PLAN.json [--srt FILE.srt]                      layout table + first/last line spoken in each part
  setup_build.py learn  TIMELINE.drt                                    re-read assets/elements.json from a finished timeline
"""
import argparse, json, os, re, subprocess, sys, unicodedata, uuid, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ELEMENTS = os.path.join(HERE, "..", "assets", "elements.json")
FPS = 60
BEFORE, AFTER = 34, 21            # transition starts 34 f before a part ends; next part starts 21 f before it ends
INTRO, TOPIC = 367, 210
END_AT, END_LEN = 175, 541        # end scene: 175 f into the last transition, 9 s long
BG_HEAD = 1250                    # first music piece carries the fade-in
THANKS = "Thanks for watching"
V_END, V_SPEECH, V_TRANS = 2, 5, 6
A_SFX, A_BG, A_SPEECH = 1, 4, 5


def layout(parts):
    """parts: [{start_frame,end_frame,title}] -> positions, all relative to the timeline start."""
    pos, clips, trans = 0, [], []
    for i, p in enumerate(parts):
        d = p["end_frame"] - p["start_frame"]
        clips.append((pos, d, p["start_frame"]))
        ts = pos + d - BEFORE
        n = INTRO if i == 0 else TOPIC
        trans.append((ts, n))
        pos = ts + n - AFTER
    end = trans[-1][0] + END_AT
    return {"clips": clips, "trans": trans, "end": end, "total": end + END_LEN}


def titles(plan):
    return [p.get("title", "") for p in plan["parts"][1:]] + [plan.get("end_title", THANKS)]


def size_for(title, first=False):
    """Text size that fitted in the Astra clip, by the longest line (Thai marks have no width)."""
    n = max(sum(unicodedata.category(c) != "Mn" for c in l) for l in title.split("\n"))
    if first:
        return 0.17 if n <= 16 else 0.14
    return 0.22 if n <= 11 else 0.17 if n <= 15 else 0.14


def check_plan(plan):
    P, bad = plan["parts"], []
    if len(P) < 2:
        bad.append("needs at least 2 parts (hook + introduction)")
    for i, p in enumerate(P):
        if p["end_frame"] - p["start_frame"] < 120:
            bad.append(f"part {i+1} is shorter than 2 s")
        if i and p["start_frame"] != P[i-1]["end_frame"]:
            bad.append(f"part {i+1} does not start where part {i} ends")
        if i and not p.get("title", "").strip():
            bad.append(f"part {i+1} ({p['name']}) has no title")
    if P[0]["start_frame"] != 0 or P[-1]["end_frame"] != plan["total_frames"]:
        bad.append("the parts do not cover the whole clip")
    return bad


# ---------------------------------------------------------------- timeline XML
CLIP = re.compile(r"[ \t]*<Element>\s*<Sm2Ti(?:Video|Audio)Clip .*?</Sm2Ti(?:Video|Audio)Clip>\s*</Element>\r?\n", re.S)


def get(e, k):
    m = re.search(rf"<{k}>([^<]*)</{k}>", e)
    return m[1] if m else ""


def put(e, k, v):
    v = "" if v in (None, 0, "0", "") else str(v)
    new = f"<{k}>{v}</{k}>" if v else f"<{k}/>"
    e, n = re.subn(rf"<{k}/>|<{k}>[^<]*</{k}>", lambda m: new, e, count=1)
    assert n == 1, k
    return e


def clone(e, start, dur=None, inn=None):
    for i in set(re.findall(r'DbId="([0-9a-f-]{36})"', e)):
        e = e.replace(i, str(uuid.uuid4()))
    e = put(e, "Start", start)
    if dur is not None:
        e = put(e, "Duration", dur)
    if inn is not None:
        e = put(e, "In", inn)
    return e


class Seq:
    """The SeqContainer XML of an exported timeline, split into tracks."""
    def __init__(self, xml):
        a = xml.index("<AudioTrackVec")
        z = xml.index("<SubtitleTrackVec")
        heads = [m.start() for m in re.finditer(r"<Sm2TiTrack ", xml)]
        assert heads and heads[-1] < z
        self.pre, self.tail = xml[:heads[0]], xml[z:]
        cut = heads + [z]
        self.t = [xml[cut[i]:cut[i+1]] for i in range(len(heads))]
        self.nv = sum(h < a for h in heads)
        self.nl = "\r\n" if "\r\n" in xml else "\n"

    def i(self, kind, n):
        k = n - 1 + (self.nv if kind == "A" else 0)
        assert n >= 1 and k < (self.nv if kind == "V" else len(self.t)), f"no track {kind}{n}"
        return k

    def clips(self, kind, n):
        return CLIP.findall(self.t[self.i(kind, n)])

    def write(self, kind, n, clips):
        k = self.i(kind, n)
        s = self.t[k]
        for c in CLIP.findall(s):
            s = s.replace(c, "", 1)
        clips = sorted(clips, key=lambda e: int(get(e, "Start")))
        body = "".join(re.sub(r"\r?\n", lambda m: self.nl, c) for c in clips)
        s, done = re.subn(r"<Items>\s*</Items>|<Items/>", lambda m: "<Items>" + self.nl + body + "    </Items>", s, count=1)
        assert done == 1, f"track {kind}{n}: items not found"
        self.t[k] = s

    def xml(self):
        return self.pre + "".join(self.t) + self.tail


def build(xml, plan, base, bg=True, media=None):
    """Return the new sequence XML. `media` maps file name -> MediaRef of this project."""
    L, E, S = layout(plan["parts"]), json.load(open(ELEMENTS, encoding="utf8")), Seq(xml)
    media = media or {}

    def tpl(e, start, *a):
        e = clone(e, start + base, *a)
        if "<MediaRef>" in e:
            ref = media.get(get(e, "Name"))
            assert ref, f"{get(e,'Name')} is not in this project's timeline export"
            e = put(e, "MediaRef", ref)
        return e

    name = plan["clip"]
    where = {}
    for kind, count in (("V", S.nv), ("A", len(S.t) - S.nv)):
        for n in range(1, count + 1):
            for c in S.clips(kind, n):
                if get(c, "Name") == name or (plan.get("numbered") and re.match(r"^\d+\.\w+$", get(c, "Name"))):
                    where.setdefault(kind, []).append((n, c))
    for kind, dst in (("V", V_SPEECH), ("A", A_SPEECH)):
        src = where.get(kind, [])
        assert src, f"speech clip {name} not found on {kind}"
        key = lambda x: int(re.match(r"\d+", get(x[1], "Name"))[0]) if plan.get("numbered") else 0
        src.sort(key=key)
        if plan.get("numbered"):
            assert len(src) == len(plan["parts"]), "clip count differs from the plan"
        else:
            assert len(src) == 1, f"{name} is already cut ({len(src)} pieces on {kind})"
        new = [clone(src[i if plan.get("numbered") else 0][1], a + base, d, inn) for i, (a, d, inn) in enumerate(L["clips"])]
        for n in {n for n, _ in src} | {dst}:
            S.write(kind, n, [c for c in S.clips(kind, n) if c not in [x for _, x in src]] + (new if n == dst else []))

    assert not S.clips("V", V_TRANS), "V6 is not empty: this timeline already has transitions"
    S.write("V", V_TRANS, [tpl(E["intro"] if i == 0 else E["topic"], s) for i, (s, _) in enumerate(L["trans"])])
    old = [c for c in S.clips("A", A_SFX) if get(c, "Name") not in E["files"]]
    S.write("A", A_SFX, old + [tpl(e, s + off) for i, (s, _) in enumerate(L["trans"])
                               for off, e in (E["intro_sfx"] if i == 0 else E["topic_sfx"])])
    v2 = S.clips("V", V_END)
    mine = [c for c in v2 if get(c, "Name") == "Fusion Composition" and get(c, "Duration") == str(END_LEN)]
    S.write("V", V_END, [c for c in v2 if c not in mine] +
            [clone(mine[-1], L["end"] + base) if mine else tpl(E["end"], L["end"])])
    if bg:
        S.write("A", A_BG, [tpl(E["bg"][0], 0), tpl(E["bg"][1], BG_HEAD, L["total"] - BG_HEAD)])
    return S.xml()


def read_drt(path):
    with zipfile.ZipFile(path) as Z:
        n = [x for x in Z.namelist() if x.startswith("SeqContainer")]
        assert len(n) == 1, n
        return Z.read(n[0]).decode("utf8", "surrogateescape")


def write_drt(src, dst, xml):
    with zipfile.ZipFile(src) as Z, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as O:
        for n in Z.namelist():
            O.writestr(n, xml.encode("utf8", "surrogateescape") if n.startswith("SeqContainer") else Z.read(n))


def learn(drt):
    S = Seq(read_drt(drt))
    T, F, B = S.clips("V", V_TRANS), S.clips("A", A_SFX), S.clips("A", A_BG)
    st = lambda e: int(get(e, "Start"))
    base = st(B[0])
    sfx = lambda t: [[st(x) - st(t), x] for x in F if st(t) <= st(x) < st(t) + int(get(t, "Duration"))]
    end = [c for c in S.clips("V", V_END) if get(c, "Name") == "Fusion Composition"][-1]
    out = {"intro": T[0], "topic": T[2], "intro_sfx": sfx(T[0]), "topic_sfx": sfx(T[2]), "bg": B, "end": end}
    assert (get(T[0], "Duration"), get(T[2], "Duration"), get(end, "Duration")) == (str(INTRO), str(TOPIC), str(END_LEN))
    assert (len(out["intro_sfx"]), len(out["topic_sfx"]), len(B)) == (3, 2, 2), "SFX or music pieces differ"
    assert (st(end) - st(T[-1]), st(B[1]) - base) == (END_AT, BG_HEAD), "end scene or music offsets differ"
    out["files"] = {get(e, "Name"): get(e, "MediaFilePath") for e in [x for _, x in out["intro_sfx"] + out["topic_sfx"]] + B}
    json.dump(out, open(ELEMENTS, "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("learned", list(out["files"].values()), os.path.getsize(ELEMENTS))


# ---------------------------------------------------------------- plan helpers
def sec(x):
    if isinstance(x, (int, float)):
        return float(x)
    v = 0.0
    for p in x.replace(",", ".").split(":"):
        v = v * 60 + float(p)
    return v


def tc(f):
    return f"{f//FPS//60}:{f/FPS%60:05.2f}"


def cmd_points(a):
    d = json.load(open(a.points, encoding="utf8"))
    assert d["fps"] == FPS, f"split points are at {d['fps']} fps"
    parts = [{"name": p["name"], "start_frame": p["start_frame"], "end_frame": p["end_frame"], "title": ""} for p in d["parts"]]
    save(a, {"name": a.name or "", "clip": "Script.mp4", "total_frames": d["total_frames"], "parts": parts})


def cmd_times(a):
    import array
    rate = 8000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.media, "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = array.array("h", raw[:len(raw)//2*2])
    q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames,r_frame_rate",
                        "-of", "csv=p=0", a.media], capture_output=True, text=True, check=True).stdout.strip().split("\n")[0].split(",")
    assert q[0] == "60/1", f"{a.media} is {q[0]} fps, not 60"
    total, w = int(q[1]), rate // 20
    lev = [sum(v*v for v in x[i:i+w]) / w for i in range(0, len(x) - w, w)]        # 50 ms steps
    quiet = sorted(lev)[len(lev)//10] * 6 + 1
    T, starts = json.load(open(a.times, encoding="utf8")), []
    for k, p in enumerate(T):
        if k == 0:
            starts.append(0); continue
        c = int(sec(p["start"]) * 20)
        lo, hi, best, run = max(0, c - 40), min(len(lev), c + 20), None, None        # 2 s before .. 1 s after
        for i in range(lo, hi + 1):
            if i < hi and lev[i] <= quiet:
                run = i if run is None else run
            elif run is not None:
                if best is None or i - run > best[1] - best[0]:
                    best = (run, i)
                run = None
        if best is None or best[1] - best[0] < 3:
            print(f"!! part {k+1} {p['name']}: no silence near {tc(c*3)}; check this cut by hand"); f = c * 3
        else:
            f = round((best[0] + best[1]) / 2 * 3)
        starts.append(f)
        print(f"part {k+1}: asked {tc(c*3)} -> cut {tc(f)}")
    parts = [{"name": p["name"], "start_frame": s, "end_frame": e, "title": p.get("title", "")} for p, s, e in zip(T, starts, starts[1:] + [total])]
    save(a, {"name": a.name or "", "clip": os.path.basename(a.media), "total_frames": total, "parts": parts})


def save(a, plan):
    assert not os.path.exists(a.plan), f"{a.plan} exists; delete it or use another name"
    json.dump(plan, open(a.plan, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("saved", a.plan, len(plan["parts"]), "parts; now fill in name and titles")


def cmd_show(a):
    plan = json.load(open(a.plan, encoding="utf8"))
    L, T = layout(plan["parts"]), titles(plan)
    lines = []
    if a.srt:
        for b in re.split(r"\n\s*\n", open(a.srt, encoding="utf-8-sig").read().replace("\r", "")):
            m = re.search(r"([\d:,]+) --> ([\d:,]+)\n(.*)", b, re.S)
            if m:
                lines.append((sec(m[1]) * FPS, m[3].replace("\n", " ")))
        if lines and lines[-1][0] > plan["total_frames"]:
            print("!! this SRT is longer than the clip: it belongs to an older cut")
    print(f"{'clip':>9} {'timeline':>9} {'length':>8}  part")
    for i, (p, (s, d, _)) in enumerate(zip(plan["parts"], L["clips"])):
        print(f"{tc(p['start_frame']):>9} {tc(s):>9} {tc(d):>8}  {p['name']}")
        x = [t for f, t in lines if p["start_frame"] - 12 <= f < p["end_frame"] - 12]
        if x:
            print(f"{'':>30}first: {x[0][:70]}\n{'':>30}last:  {x[-1][:70]}")
        t = T[i]
        print(f"{'':>9} {tc(L['trans'][i][0]):>9} {'intro' if i == 0 else 'topic':>8}  >> {' / '.join(t.split(chr(10))) or '(no title)'}  size {plan.get('sizes', {}).get(t, size_for(t, i == 0)) if t else '-'}")
    print(f"{'':>9} {tc(L['end']):>9} {tc(END_LEN):>8}  END SCENE\ntotal {tc(L['total'])}")
    bad = check_plan(plan)
    print("OK" if not bad else "FIX: " + "; ".join(bad))
    return not bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("points"); p.add_argument("points"); p.add_argument("plan"); p.add_argument("--name")
    p = s.add_parser("times"); p.add_argument("media"); p.add_argument("times"); p.add_argument("plan"); p.add_argument("--name")
    p = s.add_parser("show"); p.add_argument("plan"); p.add_argument("--srt")
    p = s.add_parser("learn"); p.add_argument("drt")
    a = ap.parse_args()
    if a.cmd == "learn":
        learn(a.drt)
    else:
        ok = {"points": cmd_points, "times": cmd_times, "show": cmd_show}[a.cmd](a)
        sys.exit(0 if ok in (None, True) else 1)
