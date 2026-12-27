"""Read the Script Edit timeline into state.json, or rebuild it from the plan. Resolve must be open.

  python -I voice_resolve.py WORKDIR snapshot [--project "Script Edit"] [--timeline "Timeline 1"]
  python -I voice_resolve.py WORKDIR apply LABEL             dry run: checks and prints, changes nothing
  python -I voice_resolve.py WORKDIR apply LABEL --go        rebuild on a copy; the old one stays as "<name> (before LABEL)"
"""
import argparse, json, os, sys

API = r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules"
MARK = ["Blue", "Cyan", "Green", "Yellow", "Red", "Pink", "Purple", "Fuchsia", "Rose", "Lavender", "Sky", "Sand", "Mint", "Lemon", "Cocoa", "Cream"]


def connect():
    sys.path.append(API); os.environ.setdefault("RESOLVE_SCRIPT_LIB", r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll")
    import DaVinciResolveScript as d
    r = d.scriptapp("Resolve"); assert r, "Resolve is not open"
    return r


def items(t, kind, n=1):
    return t.GetItemListInTrack(kind, n) or []


def read(t, fps):
    """pieces as they are on V1 / A1, or stop with the reason they cannot be rebuilt safely"""
    V, A = items(t, "video"), items(t, "audio"); bad = []
    if len(V) != len(A): bad.append("V1 has %d clips but A1 has %d" % (len(V), len(A)))
    for k in range(2, t.GetTrackCount("video") + 1):
        if items(t, "video", k): bad.append("V%d is not empty" % k)
    for k in range(2, t.GetTrackCount("audio") + 1):
        if items(t, "audio", k): bad.append("A%d is not empty (if it is silent, let the user clear it)" % k)
    P = []; pos = t.GetStartFrame(); marks = t.GetMarkers() or {}
    def part(f):
        return next((m["name"] for a, m in marks.items() if a <= f < a + m["duration"] and m["duration"] > 1), None)
    for v, a in zip(V, A):
        n = v.GetName(); m = v.GetMediaPoolItem()
        if not m: bad.append(n + " is offline"); continue
        vi, ai = v.GetSourceStartFrame(), a.GetSourceStartFrame(); vs, ve, as_, ae = v.GetStart(), v.GetEnd(), a.GetStart(), a.GetEnd()
        if a.GetName() != n or as_ < vs or ae > ve or ai - vi != as_ - vs: bad.append("picture and sound of %s do not line up" % n)
        if v.GetFusionCompCount(): bad.append(n + " has a Fusion comp, which a rebuild would lose")
        if not v.GetClipEnabled() or not a.GetClipEnabled(): bad.append(n + " is disabled")
        if abs(float(m.GetClipProperty("FPS") or fps) - fps) > .01: bad.append("%s is not %s fps" % (n, fps))
        P.append(dict(name=n, path=m.GetClipProperty("File Path"), color=v.GetClipColor() or "", part=part(vs - t.GetStartFrame()),
                      vi=vi, vo=vi + ve - vs, ai=ai, ao=ai + ae - as_, gap=vs - pos)); pos = ve
    assert not bad, "cannot edit this timeline:\n  " + "\n  ".join(bad)
    assert P, "timeline is empty"
    return P


def rows(P, start):
    v, a, t = [], [], start
    for p in P:
        t += p["gap"]; v.append((p["vi"], p["vo"], t)); a.append((p["ai"], p["ao"], t + p["ai"] - p["vi"])); t += p["vo"] - p["vi"]
    return v, a, t


def part_marks(P, vr, start):
    out = []
    for p, r in zip(P, vr):
        if not p.get("part"): return []
        a, b = r[2] - start, r[2] - start + r[1] - r[0]
        if out and out[-1][0] == p["part"]: out[-1][2] = b
        else: out.append([p["part"], a, b])
    return out


def apply(r, st, label, go):
    pm = r.GetProjectManager(); p = pm.GetCurrentProject(); t = p.GetCurrentTimeline(); P = st["pieces"]; name = st["timeline"]
    assert (p.GetName(), t.GetName()) == (st["project"], name), "open project / timeline is %s / %s" % (p.GetName(), t.GetName())
    assert not p.IsRenderingInProgress(), "Resolve is rendering"
    assert read(t, st["fps"]) == st["base"], "the timeline changed after the snapshot: take a new snapshot so the user's own edits are kept"
    assert P != st["base"], "nothing to apply"
    assert all(q["ao"] > q["ai"] for q in P), "a clip has no sound left: cut its picture too"
    start = t.GetStartFrame(); vr, ar, end = rows(P, start); M = part_marks(P, vr, start)
    print("%d -> %d clips, %.2f s -> %.2f s, %d parts" % (len(st["base"]), len(P), (t.GetEndFrame() - start) / st["fps"], (end - start) / st["fps"], len(M)))
    own = [m["name"] for m in (t.GetMarkers() or {}).values() if m["name"] not in {q.get("part") for q in st["base"]}]
    if own: print("WARNING markers that are not parts will be dropped from the new timeline:", own)
    names = {p.GetTimelineByIndex(i).GetName() for i in range(1, p.GetTimelineCount() + 1)}; backup = "%s (before %s)" % (name, label); n = 2
    while backup in names: backup = "%s (before %s %d)" % (name, label, n); n += 1
    if not go: print("dry run only; old timeline would be kept as", repr(backup)); return False
    pool = {i.GetMediaPoolItem().GetClipProperty("File Path"): i.GetMediaPoolItem() for i in items(t, "video")}
    page = r.GetCurrentPage(); tmp = name + " (building)"; assert tmp not in names, "delete the leftover %r first" % tmp
    new = t.DuplicateTimeline(tmp); assert new, "could not duplicate the timeline"
    p.SetCurrentTimeline(new); assert p.GetCurrentTimeline().GetName() == tmp
    new.DeleteClips(items(new, "video") + items(new, "audio"), False)
    mp = p.GetMediaPool()
    for kind, R in ((1, vr), (2, ar)):
        mp.AppendToTimeline([{"mediaPoolItem": pool[q["path"]], "startFrame": a, "endFrame": b, "recordFrame": s, "trackIndex": 1, "mediaType": kind} for q, (a, b, s) in zip(P, R)])
    for k in range(2, new.GetTrackCount("audio") + 1):      # recordings with two audio streams also land on A2
        if items(new, "audio", k): new.DeleteClips(items(new, "audio", k), False)
    V, A = items(new, "video"), items(new, "audio")
    got = lambda L: [(i.GetSourceStartFrame(), i.GetSourceStartFrame() + i.GetEnd() - i.GetStart(), i.GetStart()) for i in L]
    ok = got(V) == vr and got(A) == ar and [i.GetName() for i in V] == [q["name"] for q in P] == [i.GetName() for i in A]
    if not ok:
        p.SetCurrentTimeline(t); r.OpenPage(page)
        raise SystemExit("REBUILD DID NOT MATCH. %r is untouched and open again; the failed copy is %r" % (name, tmp))
    for i, j, q in zip(V, A, P):
        if q["color"]: i.SetClipColor(q["color"]); j.SetClipColor(q["color"])
        new.SetClipsLinked([i, j], True)
    if M:
        new.DeleteMarkersByColor("All")
        for k, (nm, a, b) in enumerate(M): assert new.AddMarker(a, MARK[k % len(MARK)], nm, "", b - a), nm
    assert t.SetName(backup) and new.SetName(name); r.OpenPage(page)
    print("applied; old timeline kept as", repr(backup), "| saved", pm.SaveProject())
    st["base"] = read(new, st["fps"]); st["pieces"] = json.loads(json.dumps(st["base"])); return True


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument("work"); A.add_argument("cmd", choices=["snapshot", "apply"]); A.add_argument("label", nargs="?")
    A.add_argument("--project", default="Script Edit"); A.add_argument("--timeline"); A.add_argument("--go", action="store_true")
    a = A.parse_args(); f = os.path.join(a.work, "state.json"); r = connect()
    if a.cmd == "snapshot":
        p = r.GetProjectManager().GetCurrentProject(); t = p.GetCurrentTimeline()
        assert p.GetName() == a.project, "open project is %r, not %r: ask the user" % (p.GetName(), a.project)
        assert t and (not a.timeline or t.GetName() == a.timeline), "open timeline is %r" % (t and t.GetName())
        fps = float(t.GetSetting("timelineFrameRate")); assert fps == int(fps), "frame rate %s is not supported" % fps
        P = read(t, int(fps)); os.makedirs(a.work, exist_ok=True)
        if os.path.exists(f): os.replace(f, f + ".old")
        json.dump(dict(project=p.GetName(), timeline=t.GetName(), fps=int(fps), base=P, pieces=P), open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(p.GetName(), "/", t.GetName(), len(P), "clips", "%.2f s" % ((t.GetEndFrame() - t.GetStartFrame()) / fps))
    else:
        assert a.label, "give a short label, e.g. retakes"
        st = json.load(open(f, encoding="utf-8"))
        if apply(r, st, a.label, a.go): json.dump(st, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
