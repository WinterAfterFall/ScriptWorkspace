---
name: resolve-project-setup
description: Set up a WAF guide-video project in DaVinci Resolve right after the user drops the recorded clip on the timeline - split it into topics from the saved split points, SRT and script, put IntroduceTransitionV1 on the first cut and Transition2.0 on every other cut with their sound effects, lay the background music if it is missing, and add the end scene ("Thanks for watching") at the end. Use whenever the user says "set up โปรเจกต์", "เซ็ตอัปโปรเจกต์", "ตั้งโปรเจกต์ตัดต่อ", "วางคลิปแล้ว", "แบ่งเป็นหัวข้อ", "แบ่งคลิปตาม script / srt", "ใส่ทรานซิชันพร้อมเสียง", "ใส่ SFX ทรานซิชัน", "วาง BG sound", "ใส่เพลงพื้นหลัง", "ใส่ end scene", "ฉากจบ", or starts editing a new WAF video, even if only one of these is wanted. Not for cutting bad takes (resolve-voice-edit) or graphics.
---

# WAF project setup

From one dropped clip to a timeline ready for footage and graphics. The user decided the parts of this on
2026-12-24; the numbers were read from the finished Astra Yao timeline. Answer in Thai, short.

**Act, don't ask.** The split comes from data already agreed on, and the result is a new timeline, so a wrong
guess costs nothing. Ask only when the topics cannot be known: no split points, no script and no SRT.

## What it makes

| Track | Content |
|---|---|
| V5 / A5 | the speech clip, one piece per topic, picture and sound linked |
| V6 | first cut: `IntroduceTransitionV1` (367 f). Every other cut, and the end: `Transition2.0` (210 f) |
| A1 | SFX linked to their transition: **3** on the first, **2** on the others, −20 dB |
| A4 | `BGSound.mp4` from 0 to the last frame, −10 dB, fades in by itself. Only if A4 is empty |
| V2 | end scene: 541 f (9 s), starts 175 f into the last transition |

- The first transition introduces the channel, so it is always between the hook and the introduction, never elsewhere.
- A transition starts 34 f before a part ends; the next part starts 21 f before the transition ends. The user
  chose 21; do not "fix" it.
- After the last part comes one more `Transition2.0` titled `Thanks for watching`, then the end scene. It starts
  while the navy still covers the screen, so there is no black gap. The music runs to its last frame.
- If the timeline already has the user's end scene, that one is moved into place, not replaced.
- V1 (footage) stays empty: that is the user's next step. It has to reach the last transition.

## Steps

Scripts are in `scripts/`. Work files go in the scratchpad.

### 1. Look
`python -X utf8 setup_resolve.py look` shows the project, the timeline and where the clip is. The clip may sit on any
track. If the setup is already there, say so and stop, or do only the missing piece.

### 2. Topics
Use the first source that fits:

| Have | Do |
|---|---|
| `E:\Youtube\YT Work\Script\<timeline> (cut points).json`, same length as the clip | `setup_build.py points CUTS.json PLAN.json --name "<video>"` |
| only SRT / script | find where each script heading starts in the SRT, write `[{"name","title","start":"4:54.5"}, …]`, then `setup_build.py times CLIP TIMES.json PLAN.json --name …`; it moves each cut into the nearest silence |
| numbered clips 1.mp4, 2.mp4 … already on the timeline | `setup_resolve.py clips PLAN.json`; one clip is one topic |

- Topics follow the script headings: hook, introduction, abilities, build, Light Cone, Eidolon, **each team on its
  own**, conclusion, บ่นไปเรื่อย. Scripts are in `E:\Youtube\Workspace\WAF\ScriptWorkspace\Script\`.
- Split points of another length belong to an older export. Do not stretch them; use the SRT way.

### 3. Titles
Fill `title` for every part except the first: it is the title of the transition that **leads into** that part.

| Part | Title |
|---|---|
| introduction | `ไกด์ <character>\nฉบับสมบูรณ์`, or the words spoken in the clip for other formats |
| abilities / build / Light Cone / Eidolon | `Ability` / `Build` / `Light Cone` / `Eidolon` |
| a team | `Teammate Score\n<DPS>` |
| conclusion | `Conclusion` |
| sign-off | `บ่นไปเรื่อย` |

- Names in full: `Ellen Joe`, not `Ellen`. Text size is set from the line length; override with
  `"sizes": {"<title>": 0.15}` in the plan.
- Another kind of video: a short title from its script heading, and tell the user what was chosen.

### 4. Check the split before building
`setup_build.py show PLAN.json --srt FILE.srt` prints the times with the first and last line spoken in each part.
**Read them.** The first line has to open that topic. If they are all shifted, the SRT is from another cut (it warns when
the SRT is longer than the clip): find the right SRT, or transcribe around the cuts with `transcribe.py` of
`resolve-voice-edit`. Matching split points win over an old SRT.

### 5. Build
`setup_resolve.py apply PLAN.json`, read the notes, then the same with `--go`.
- It saves the project, builds a new timeline named after the video, and leaves the old one alone.
- It ends with `ALL OK` or a list of what differs. Fix those before going on.
- The note "other clips keep their old position" means footage or graphics were already there. They do not follow
  the speech, so tell the user which tracks.

### 6. Green screen
If the avatar clip has WAF's green (#00ff42) and no keyer: `setup_resolve.py key`, then `--go`. Same keyer as
`resolve-waf-remove-greenscreen`.

### 7. Look at it
`setup_resolve.py check PLAN.json OUTDIR` verifies again and saves a picture of every title, every part start and the end
scene (it switches to the Edit page for a moment, then back). Look at them: titles spelled right and inside the frame, no
empty boxes for Thai letters, green gone, end scene showing. Claude cannot hear; ask the user to listen to one
transition and to the music under the voice.

## Report
The new timeline's name, a table (time, topic, transition title), what was already there and left alone, and what the user
should look at. Next for the user: footage on V1. Graphics come after that: `resolve-guide-presentation`.

## Limits

- 60 fps only. The build goes through an exported timeline file, because Resolve's API cannot create Adjustment
  Clips. `assets/elements.json` holds the pieces (transitions, SFX, music, end scene) taken from Astra Yao.
- **When the user changes the look** of a transition, a sound, the music level or the end scene, take the pieces
  again from the finished timeline: export it as DRT, then `setup_build.py learn FILE.drt`. It stops if the offsets
  differ from the numbers in `setup_build.py`; then change those numbers and the table above too.
- It stops if a sound file is missing. They live in `C:\Users\ADMIN\Downloads\SFX-whoosh\` and `E:\Youtube\BGSound.mp4`
  (30:17 long; a longer video needs a decision about the music). The end scene uses `C:\Users\ADMIN\Pictures\SnowFlex.png`.
- If `apply` fails halfway it goes back to the old timeline and removes its temporary copy.
- Tested against the finished Astra timeline (every position equal) and a simulated Resolve, **not yet on a live
  project**. On the first real use, look at the result with the user. Then delete this line.
