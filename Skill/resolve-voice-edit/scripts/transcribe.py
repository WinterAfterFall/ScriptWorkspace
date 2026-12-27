"""Thai transcript with Whisper (installed in D:\\whisper).

  D:/whisper/Scripts/python.exe -I transcribe.py IN(.wav/.mp4) OUT.json --names "Astra Yao, Ellen Joe, ..." [--cpu]
  ... --windows 107-131.5 408-425      only these seconds, printed (garbled spots, joins)
Without --windows it also re-reads every hole over 2 s, because Whisper sometimes skips speech there.
"""
import argparse, json, sys

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
A = argparse.ArgumentParser(); A.add_argument("src"); A.add_argument("out"); A.add_argument("--names", default=""); A.add_argument("--cpu", action="store_true"); A.add_argument("--windows", nargs="*")
a = A.parse_args()
import torch, whisper
cuda = torch.cuda.is_available() and not a.cpu
if not cuda: torch.set_num_threads(4)
m = whisper.load_model("turbo", device="cuda" if cuda else "cpu"); x = whisper.load_audio(a.src); SR = 16000
P = a.names + ", แต้มสกิล, การโจมตีปกติ, การโจมตีเสริมพลัง, ท่าไม้ตาย, ดาเมจ, ATK, CRIT DMG, ไลท์โคน, Eidolon"


def part(s, e, **k):
    r = m.transcribe(x[int(s * SR):int(e * SR)], language="th", initial_prompt=P, condition_on_previous_text=False, fp16=cuda, **k)["segments"]
    return [dict(start=q["start"] + s, end=min(e, q["end"] + s), text=q["text"].strip()) for q in r]


if a.windows:
    out = []
    for w in a.windows:
        s, e = map(float, w.split("-")); g = part(s, e); out.append(dict(window=[s, e], segments=g)); print("##", w)
        for q in g: print("  %.1f-%.1f %s" % (q["start"], q["end"], q["text"]))
else:
    S = part(0, len(x) / SR, carry_initial_prompt=True); holes, p = [], 0
    for q in S + [dict(start=len(x) / SR, end=0)]:
        if q["start"] - p > 2: holes.append((p, q["start"]))
        p = max(p, q["end"])
    for s, e in holes: S += [dict(q, reread=True) for q in part(max(0, s - .3), e + .3) if q["text"]]
    out = sorted(S, key=lambda q: q["start"])
    for i, q in enumerate(out): print(i, "%.1f-%.1f" % (q["start"], q["end"]), "(reread)" if q.get("reread") else "", q["text"])
    print("silent or skipped:", ["%.1f-%.1f" % h for h in holes])
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
