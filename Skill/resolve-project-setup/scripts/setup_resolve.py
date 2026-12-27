"""Apply a setup plan to the open Resolve project. Needs Resolve Studio running, project and timeline in front.

  setup_resolve.py look                      what is on the timeline (read only)
  setup_resolve.py clips PLAN.json           plan from numbered clips (1.mp4, 2.mp4 ...), one part per clip
  setup_resolve.py apply PLAN.json           dry run: every check, changes nothing
  setup_resolve.py apply PLAN.json --go      builds a NEW timeline; the old one stays as it is
  setup_resolve.py key --go                  DeltaKeyer_Green on every speech clip of the new timeline
  setup_resolve.py check PLAN.json OUTDIR    re-verify + one picture per transition title and part start
"""
import argparse, json, os, re, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setup_build as B
sys.path.append(r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules")
os.environ.setdefault("RESOLVE_SCRIPT_LIB", r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll")
SPEECH = re.compile(r"^(script.*|\d+)\.(mp4|mov|mkv)$", re.I)


def connect():
    import DaVinciResolveScript as d
    r = d.scriptapp("Resolve")
    if not r:
        sys.exit("Resolve is not reachable")
    pm = r.GetProjectManager(); p = pm.GetCurrentProject(); t = p and p.GetCurrentTimeline()
    if not t:
        sys.exit("no timeline is open")
    return r, pm, p, t


def tracks(t):
    s = t.GetStartFrame()
    return {(k[0].upper(), n): [(x.GetName(), x.GetStart() - s, x.GetDuration(), x) for x in t.GetItemListInTrack(k, n) or []]
            for k in ("video", "audio") for n in range(1, t.GetTrackCount(k) + 1)}


def pool(f):
    yield from f.GetClipList() or []
    for x in f.GetSubFolderList() or []:
        yield from pool(x)


def folders(f):
    yield f
    for x in f.GetSubFolderList() or []:
        yield from folders(x)


def look():
    _, _, p, t = connect()
    print(p.GetName(), "|", t.GetName(), "|", t.GetSetting("timelineFrameRate"), "fps")
    for (k, n), v in tracks(t).items():
        if v:
            print(f"{k}{n}: {len(v)} clips", [(a[:28], s, d) for a, s, d, _ in v[:4]], "..." if len(v) > 4 else "")


def clips(plan_file):
    _, _, _, t = connect()
    c = sorted([x for (k, _), v in tracks(t).items() if k == "V" for x in v if re.match(r"^\d+\.", x[0])], key=lambda x: int(x[0].split(".")[0]))
    if not c:
        sys.exit("no numbered clips on this timeline")
    f, parts = 0, []
    for x in c:
        parts.append({"name": x[0], "start_frame": f, "end_frame": f + x[2], "title": ""}); f += x[2]
    B.save(argparse.Namespace(plan=plan_file), {"name": "", "clip": c[0][0], "total_frames": f, "parts": parts})


def precheck(p, t, plan):
    T, err, note = tracks(t), B.check_plan(plan), []
    if float(t.GetSetting("timelineFrameRate")) != B.FPS:
        err.append("the timeline is not 60 fps")
    names = [p.GetTimelineByIndex(i).GetName() for i in range(1, p.GetTimelineCount() + 1)]
    if not plan.get("name"):
        err.append("the plan has no timeline name")
    elif plan["name"] in names:
        err.append(f"a timeline called {plan['name']} already exists")
    if T.get(("V", B.V_TRANS)):
        err.append("V6 already has clips (transitions are in place?)")
    sp = {k: [(n, x) for (kk, n), v in T.items() if kk == k for x in v if SPEECH.match(x[0])] for k in "VA"}
    seen = {x[0] for _, x in sp["V"]}
    numbered = len(seen) > 1 and all(re.match(r"^\d+\.", s) for s in seen)
    if numbered:
        c = sorted(sp["V"], key=lambda x: int(re.match(r"\d+", x[1][0])[0]))
        if len(c) != len(plan["parts"]) or len(seen) != len(c):
            err.append(f"{len(c)} numbered clips on the timeline, {len(plan['parts'])} parts in the plan")
        else:
            f = 0
            for (_, x), q in zip(c, plan["parts"]):
                if x[2] != q["end_frame"] - q["start_frame"]:
                    err.append(f"{x[0]} is {x[2]} f long, the plan says {q['end_frame'] - q['start_frame']}")
        plan["numbered"], plan["clip"] = True, c[0][1][0] if c else ""
        plan["in"] = [x[3].GetSourceStartFrame() for _, x in c]
    else:
        plan["numbered"] = False
        m = [x for _, x in sp["V"] if x[0] == plan["clip"]]
        if len(m) != 1 or len([1 for _, x in sp["A"] if x[0] == plan["clip"]]) != 1:
            err.append(f"expected {plan['clip']} once, uncut, with its sound; found video {[(x[0], x[2]) for _, x in sp['V']]}")
        elif m[0][2] != plan["total_frames"]:
            err.append(f"{plan['clip']} is {m[0][2]} f long but the split points are for {plan['total_frames']} f: wrong or older export")
    for k, v in sp.items():
        for _, x in v:
            if k == "V" and x[3].GetFusionCompCount():
                note.append(f"{x[0]} already has a Fusion comp; every piece will carry a copy of it")
    for f in json.load(open(B.ELEMENTS, encoding="utf8"))["files"].values():
        if not os.path.exists(f):
            err.append(f"missing file: {f}")
    L = B.layout(plan["parts"])
    music = T.get(("A", B.A_BG), [])
    plan["bg"] = not music
    if music:
        e = max(s + d for _, s, d, _ in music)
        note.append(f"A4 already has {music[0][0]}: left alone" + ("" if e >= L["total"] else f", but it stops at {B.tc(e)} and the video ends at {B.tc(L['total'])}"))
    elif L["total"] > 109000:
        err.append("the video is longer than BGSound.mp4 (30:17); decide how to continue the music")
    other = [f"{k}{n} ({len(v)})" for (k, n), v in T.items() for v in [[x for x in v if not SPEECH.match(x[0])]] if v and (k, n) not in (("A", B.A_BG),)]
    if other:
        note.append("other clips keep their old position and may no longer match the speech: " + ", ".join(other))
    return err, note, L


def verify(t, plan, L):
    """Everything on the new timeline against the plan. Returns a list of problems."""
    T, bad = tracks(t), []
    E = json.load(open(B.ELEMENTS, encoding="utf8"))
    pos = lambda k, n, f=lambda x: True: [(s, d) for a, s, d, x in T[(k, n)] if f(a)]
    want = [(s, d) for s, d, _ in L["clips"]]
    for k, n in (("V", B.V_SPEECH), ("A", B.A_SPEECH)):
        if pos(k, n) != want:
            bad.append(f"{k}{n}: speech positions differ")
        if [x[3].GetSourceStartFrame() for x in T[(k, n)]] != [c[2] for c in L["clips"]]:
            bad.append(f"{k}{n}: speech source frames differ")
    if pos("V", B.V_TRANS) != L["trans"]:
        bad.append("V6: transition positions differ")
    sfx = sorted((s + o, int(B.get(e, "Duration"))) for i, (s, _) in enumerate(L["trans"]) for o, e in (E["intro_sfx"] if i == 0 else E["topic_sfx"]))
    if sorted(pos("A", B.A_SFX, lambda a: a in E["files"])) != sfx:
        bad.append("A1: SFX positions differ")
    for a, s, d, x in T[("A", B.A_SFX)] + T[("A", B.A_BG)]:
        if not x.GetMediaPoolItem():
            bad.append(f"{a} at {s} is offline")
    if (L["end"], B.END_LEN) not in pos("V", B.V_END):
        bad.append("V2: end scene is not where it should be")
    if plan.get("bg", True) and pos("A", B.A_BG) != [(0, B.BG_HEAD), (B.BG_HEAD, L["total"] - B.BG_HEAD)]:
        bad.append("A4: music positions differ")
    if plan.get("bg", True) and any(abs(x[3].GetProperty("AudioVolume") + 10) > .01 for x in T[("A", B.A_BG)]):
        bad.append("A4: music is not at -10 dB")
    for i, (x, want_t) in enumerate(zip(T[("V", B.V_TRANS)], B.titles(plan))):
        o = title_tool(x[3], i == 0)
        if not o or o.GetInput("StyledText") != want_t:
            bad.append(f"transition {i+1}: title is {o and o.GetInput('StyledText')!r}")
        n = len(x[3].GetLinkedItems() or [])
        if n != (3 if i == 0 else 2):
            bad.append(f"transition {i+1}: linked to {n} sounds")
    return bad


def title_tool(item, first):
    c = item.GetFusionCompByIndex(1)
    for o in (c.GetToolList(False, "TextPlus") or {}).values():
        if re.match(r"^Title(_\d+)*$" if first else r"^Test_TextPreview(_\d+)*$", o.GetAttrs()["TOOLS_Name"]):
            return o


def apply(plan_file, go):
    r, pm, p, t = connect()
    plan = json.load(open(plan_file, encoding="utf8"))
    err, note, L = precheck(p, t, plan)
    print(f"project {p.GetName()} | timeline {t.GetName()} -> new timeline {plan.get('name')} | total {B.tc(L['total'])}")
    print(f"speech {len(L['clips'])} parts on V5/A5, {len(L['trans'])} transitions on V6 with SFX on A1, end scene V2 {B.tc(L['end'])}, music A4 {'placed' if plan['bg'] else 'kept'}")
    for n in dict.fromkeys(note):
        print("note:", n)
    if err:
        sys.exit("STOP: " + "\nSTOP: ".join(err))
    if not go:
        return print("dry run only; add --go to build it")
    if p.IsRenderingInProgress():
        sys.exit("STOP: a render is running")
    if plan.get("in"):
        for q, i in zip(plan["parts"], plan["in"]):
            q["start_frame"], q["end_frame"] = i, i + q["end_frame"] - q["start_frame"]
        L = B.layout(plan["parts"])
    print("saved", pm.SaveProject())
    mp, base, old = p.GetMediaPool(), t.GetStartFrame(), t.GetName()
    E = json.load(open(B.ELEMENTS, encoding="utf8"))
    have = {os.path.normcase(x.GetClipProperty("File Path") or ""): x for x in pool(mp.GetRootFolder())}
    items = {}
    for n, f in E["files"].items():
        x = have.get(os.path.normcase(f)) or (mp.ImportMedia([f]) or [None])[0]
        if not x:
            sys.exit(f"STOP: could not import {f}")
        items[n] = x
    tmp = t.DuplicateTimeline(f"{plan['name']} (setup temp)")
    if not tmp:
        sys.exit("STOP: could not duplicate the timeline")
    new, done = None, False
    try:
        p.SetCurrentTimeline(tmp)
        for kind, need in (("video", B.V_TRANS), ("audio", B.A_SPEECH)):
            while tmp.GetTrackCount(kind) < need:
                ok = tmp.AddTrack(kind) if kind == "video" else tmp.AddTrack(kind, "stereo")
                assert ok, f"could not add a {kind} track"
        # one second of every sound past the end, only so the export carries this project's media ids
        at = max([s + d for v in tracks(tmp).values() for _, s, d, _ in v]) + 600
        for i, (n, x) in enumerate(items.items()):
            fps = float(x.GetClipProperty("FPS") or 60)
            a = mp.AppendToTimeline([{"mediaPoolItem": x, "startFrame": 0, "endFrame": int(fps * .3), "mediaType": 2,
                                      "trackIndex": B.A_SFX, "recordFrame": base + at + i * 120}])
            assert a, f"could not place {n}"
        d = tempfile.mkdtemp(prefix="waf_setup_")
        src, dst = os.path.join(d, "old.drt"), os.path.join(d, "new.drt")
        assert tmp.Export(src, r.EXPORT_DRT, r.EXPORT_NONE), "export failed"
        xml = B.read_drt(src)
        S, media = B.Seq(xml), {}
        for e in S.clips("A", B.A_SFX):
            if B.get(e, "Name") in E["files"]:
                media[B.get(e, "Name")] = B.get(e, "MediaRef")
        B.write_drt(src, dst, B.build(xml, plan, base, plan["bg"], media))
        names = {p.GetTimelineByIndex(i).GetUniqueId() for i in range(1, p.GetTimelineCount() + 1)}
        root, cur = mp.GetRootFolder(), mp.GetCurrentFolder()
        mp.SetCurrentFolder(root)
        new = mp.ImportTimelineFromFile(dst, {"timelineName": plan["name"], "importSourceClips": False, "sourceClipsFolders": list(folders(root))})
        mp.SetCurrentFolder(cur)
        assert new and new.GetUniqueId() not in names, "import failed"
        p.SetCurrentTimeline(new)
        if new.GetName() != plan["name"]:
            new.SetName(plan["name"])
        T = tracks(new)
        for v, a in zip(T[("V", B.V_SPEECH)], T[("A", B.A_SPEECH)]):
            new.SetClipsLinked([v[3], a[3]], True)
        for i, (x, title) in enumerate(zip(T[("V", B.V_TRANS)], B.titles(plan))):
            g = [a[3] for a in T[("A", B.A_SFX)] if a[0] in E["files"] and x[1] <= a[1] < x[1] + x[2]]
            new.SetClipsLinked([x[3]] + g, True)
            o = title_tool(x[3], i == 0)
            assert o, f"transition {i+1}: title tool not found"
            o.SetInput("StyledText", title)
            o.SetInput("Size", plan.get("sizes", {}).get(title, B.size_for(title, i == 0)))
        bad = verify(new, plan, L)
        done = True
    finally:
        mp.DeleteTimelines([tmp])
        if not done:
            p.SetCurrentTimeline(t)
            print(f"FAILED: back on {old}." + (f" The unfinished timeline {new.GetName()} is still in the project." if new else ""))
    plan["done"] = {"project": p.GetName(), "timeline": new.GetName()}
    json.dump(plan, open(plan_file, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("saved", pm.SaveProject(), "| old timeline kept:", old)
    print("ALL OK" if not bad else "PROBLEMS:\n - " + "\n - ".join(bad))


KEY = """\t\tDeltaKeyer_Green = DeltaKeyer {
\t\t\tCtrlWZoom = false,
\t\t\tInputs = {
\t\t\t\tBackgroundRed = Input { Value = 0, },
\t\t\t\tBackgroundGreen = Input { Value = 1, },
\t\t\t\tBackgroundBlue = Input { Value = 0.258823529411765, },
\t\t\t\tInput = Input {
\t\t\t\t\tSourceOp = "%s",
\t\t\t\t\tSource = "%s",
\t\t\t\t},
\t\t\t},
\t\t\tViewInfo = OperatorInfo { Pos = { 275, 16.5 } },
\t\t},
"""


def key(go):
    _, pm, p, t = connect()
    V = tracks(t).get(("V", B.V_SPEECH), [])
    todo = [x for x in V if not x[3].GetFusionCompCount()]
    print(p.GetName(), "|", t.GetName(), "|", len(todo), "of", len(V), "speech clips have no comp yet")
    if not go:
        return
    d = tempfile.mkdtemp(prefix="waf_key_")
    for i, x in enumerate(todo):
        v, f, g = x[3], os.path.join(d, f"{i}.comp"), os.path.join(d, f"k{i}.comp")
        v.AddFusionComp(); v.ExportFusionComp(f, 1)
        s = open(f, encoding="utf8").read()
        m = re.search(r"\n\t\tMediaOut1 = .*?\n\t\t\}", s, re.S)
        so = m and re.search(r'Input = Input \{\s*SourceOp = "(\w+)",\s*Source = "(\w+)"', m[0])
        assert so, "MediaOut1 is not wired as expected"
        nb = m[0][:so.start()] + 'Input = Input {\n\t\t\t\t\tSourceOp = "DeltaKeyer_Green",\n\t\t\t\t\tSource = "Output"' + m[0][so.end():]
        open(g, "w", encoding="utf8", newline="\n").write(s.replace(m[0], "\n" + KEY % (so[1], so[2]) + nb.lstrip("\n")))
        v.DeleteFusionCompByName(v.GetFusionCompNameList()[0])
        assert v.ImportFusionComp(g) and v.GetFusionCompByIndex(1).FindTool("DeltaKeyer_Green"), f"keyer failed on clip {i+1}"
    print("keyed", len(todo), "| saved", pm.SaveProject())


def check(plan_file, out):
    r, _, p, t = connect()
    plan = json.load(open(plan_file, encoding="utf8"))
    L = B.layout(plan["parts"])
    bad = verify(t, plan, L)
    print("ALL OK" if not bad else "PROBLEMS:\n - " + "\n - ".join(bad))
    os.makedirs(out, exist_ok=True)
    page, tc0, s = r.GetCurrentPage(), t.GetCurrentTimecode(), t.GetStartFrame()
    r.OpenPage("edit")
    try:
        shots = [(f"{i+1:02d}_title", a + (100 if i == 0 else 120)) for i, (a, _) in enumerate(L["trans"])]
        shots += [(f"{i+1:02d}_start", a + 60) for i, (a, _, _) in enumerate(L["clips"])] + [("99_end", L["end"] + 120)]
        for n, f in shots:
            f += s
            t.SetCurrentTimecode("%02d:%02d:%02d:%02d" % (f // 216000, f // 3600 % 60, f // 60 % 60, f % 60))
            time.sleep(.6)
            if not p.ExportCurrentFrameAsStill(os.path.join(os.path.abspath(out), n + ".png")):
                print("no picture for", n)
    finally:
        t.SetCurrentTimecode(tc0); r.OpenPage(page)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    s.add_parser("look")
    q = s.add_parser("clips"); q.add_argument("plan")
    q = s.add_parser("apply"); q.add_argument("plan"); q.add_argument("--go", action="store_true")
    q = s.add_parser("key"); q.add_argument("--go", action="store_true")
    q = s.add_parser("check"); q.add_argument("plan"); q.add_argument("outdir")
    a = ap.parse_args()
    {"look": look, "clips": lambda: clips(a.plan), "apply": lambda: apply(a.plan, a.go), "key": lambda: key(a.go), "check": lambda: check(a.plan, a.outdir)}[a.cmd]()
