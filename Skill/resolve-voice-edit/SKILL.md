---
name: resolve-voice-edit
description: Cut and clean WAF's recorded voice-over (numbered recordings 1.mp4, 2.mp4 … on V1/A1 of the DaVinci Resolve project "Script Edit"), from raw takes to one joined export with saved split points - transcribe with Whisper, remove bad takes, trim desk noise at clip ends, divide into parts by the script, squeeze silence to 0.5 s, voice FX preset, YT Script export. Use whenever the user says "ตัดเสียง", "แก้เสียง script", "ตัดเทคเสีย", "พูดผิดพูดใหม่", "หาจุดที่พูดผิด", "ตัดเสียงกุกกัก", "เสียงขยับของบนโต๊ะ", "บีบช่องไฟ", "ช่วงเงียบ", "เว้นเกิน 0.5 วิ", "แบ่งพาร์ท", "แต่งเสียง A1", "ต่อเป็นคลิปเดียว", "จุดตัดแบ่ง", "export script", or has just laid new recordings on the Script Edit timeline, even if only one of these steps is wanted. Not for graphics, transitions, music or the final video project (resolve-waf-editing-video and the other resolve-* skills).
---

# WAF voice edit (Script Edit project)

The user records the script as numbered clips and lays them on the timeline. This skill turns that into
one clean spoken file. The rules come from the Astra Yao guide (2026-12-22/23). Answer in Thai, short.

If the user asks for one step only, do that step and its checks, not the whole chain.

## Rules for every step

- **Claude cannot hear.** Everything is transcript or measurement. Say so where it matters, and give the
  user the times to listen to instead of claiming a spot sounds fine.
- **Never clip a word.** When a sound might be speech, keep it and list it.
- **Work on a copy.** The old timeline stays under `Timeline 1 (before <step>)`. Recordings are never edited.
- **Keep the user's own cuts.** They edit between steps, so take a fresh snapshot before each step.
- Picture and sound stay in sync. Only desk-noise trimming touches sound alone.
- Do not delete backups, exports or leftover timelines unless the user says so.

## Order

Cut everything first, process the sound after. Parts come before the silence step because the joins
between parts keep a longer pause than the clips inside a part.

| # | Step | Tool |
|---|---|---|
| 0 | Ask for the script if it is not known | |
| 1 | Transcribe, compare with the script | `transcribe.py` |
| 2 | Remove bad takes | `cut` |
| | **Stop once: one list of questions, user re-records** | |
| 3 | Desk noise at clip ends | `edges`, `knocks` |
| 4 | Divide into parts | `parts` |
| 5 | Squeeze silence, join everything | `gaps` |
| 6 | Voice FX on A1 | preset `WAF Script Voice` |
| 7 | Save the split points | `points` |
| 8 | Export | preset `YT Script` |

### 0. Script

Look in `E:\Youtube\Workspace\WAF\ScriptWorkspace\Script\Draft\` for the clip's script. If none fits, or
more than one does, **ask before starting**: the script is needed for the words, the numbers and the parts.
If the user has no script, go on, and propose the parts at the stop below.

### 1. Transcribe

Transcribe the timeline as it stands (`preview` makes the wav; no export needed), then correct the words
from the script. Whisper mangles Thai game terms, so read for meaning.
- The words follow **what was said**, not what the script says.
- **A spoken number that differs from the script is reported, never silently corrected.** Whisper also
  mishears numbers, so re-read that window first, then ask the user to listen.
- Note script lines that were never spoken, and recordings that are nearly silent (stopped too early).

### 2. Bad takes

The user's own three cases: misspoke and said it again; was not happy with it and said it again; decided
mid-sentence that it was not needed and stopped.
- **Said again → keep the take that is complete**, normally the last one. A wrong number in one take
  settles it. This holds for a whole passage said twice, not only a sentence.
- **Abandoned → cut it** from the end of the sentence before to the start of the sentence after.
- Cut in the silence between sentences and close the hole.
- **Not a bad take:** a thinking pause (step 5 handles it), a phrase that may be a spoken heading, a
  stutter, a wrong number with no second take. List these.

Cut the clear ones. Then **stop once** with everything that needs the user, in one message:
clear cuts made · unsure spots (with times) · wrong numbers · missing lines · the proposed parts if there
is no script. Wrong or missing lines are fixed by re-recording now, or by showing the right number on
screen. Adding a recording after step 5 means redoing steps 3-5.

### 3. Desk noise

He moves things on the desk when starting and stopping a recording. Sound starts just before the first
word and ends just after the last one; the picture does not move.
- `edges` prints **CHECK THESE**: loud sounds it removed. Transcribe those spots or draw a spectrogram
  before applying. In the Astra clip 2 of 18 were quiet words 0.2 s long. Fix with `ai` / `ao` in state.json.
- `knocks` lists knocks **between words**. Give the list to the user and cut only the ones they pick,
  because these touch speech.

### 4. Parts

- **With a script:** one part per script heading, with the heading's name, numbered (`01 …`). The opening is
  two parts (hook, introduction). In the team section **each team is its own part**. All of the abilities
  section is one part, and so is the conclusion. "บ่นไปเรื่อย" is its own part.
- Spoken in another order than the script, or a heading skipped → tell the user, don't guess.
- **Without a script:** draft the part list from the transcript and ask. **Never divide before the answer.**
- A part starts at a clip edge between sentences. If it starts inside a recording, `cut` there first.
- Parts are clip colours plus named markers on the same timeline. **Never split into separate files.**
- Leave a gap between parts only if the user asks for room to edit (last time: 5 s).

### 5. Silence

- Inside a part: at most **0.5 s**, measured **from the last heard word to the next heard word**, not between
  clip edges. Shorter pauses are left alone.
- Pauses inside a recording follow the same limit over the whole clip. The picture may jump a little there.
- At part joins: up to 2 s stays, so the file is easy to split later.
- A pause with a sound in it is listed, not cut. It may be a short word.

### 6. Voice FX (A1)

Apply the Fairlight track preset, don't rebuild it: Fairlight → Presets Library → **Global Track Presets**
→ `WAF Script Voice` → A1 → Apply. It needs the mouse (computer use). It holds Voice Isolation 40, Dialogue
Separator (Ambience −11.6), EQ, De-Esser, Compressor. If A1 already has it, leave it.
- The Limiter on Bus 1 is **off** here. Limiting and final loudness belong to the video project, otherwise the
  voice gets squashed twice.
- **Open question:** the voice sounded "แตก" last time and the cause was never proven. First suspect: Dialogue
  Separator on top of Voice Isolation, then the +2 dB at 3 kHz. The separator lowered the room echo by only
  about 0.1 dB. Let the user compare with it off; update the preset only when they say which one is better.
- Room echo cannot be removed here. It is fixed when recording: mic 10-15 cm away, lower gain, soft material
  behind the speaker.

### 7. Split points

Save them **after the last edit**, next to the export: `E:\Youtube\YT Work\Script\<timeline> (cut points)`.
Any later edit makes them wrong, so save again. To split in the video project: check that the imported file's
length equals `total_frames`, put it on **A5**, and cut at each `start_frame`
(`resolve-project-setup` does this and the transitions).

### 8. Export

Deliver → `YT Script` (−23 LUFS). Check **Format = MP4** and the Location folder; both change by themselves.
Use a file name that does not overwrite an older export. Start the render only when the user asks, then
measure the loudness and compare the length with `total_frames`.

## Scripts

Run with `D:/whisper/Scripts/python.exe -I` from this skill's `scripts/` folder. `W` is a work folder in the
scratchpad. `voice_plan.py` only plans; `voice_resolve.py apply … --go` is the only command that changes Resolve.

```
voice_resolve.py W snapshot                    # Resolve open, Script Edit, right timeline in front
voice_plan.py W audio
voice_plan.py W preview                        # W/preview.wav = the timeline as planned
transcribe.py W/preview.wav W/words.json --names "Astra Yao, Ellen Joe, ..."
voice_plan.py W cut 90.2-94.3 6:48.5-6:57.6    # all ranges in one call: times are before the cut
voice_plan.py W edges | knocks
voice_plan.py W parts W/parts.json             # [{"start_clip":"1.mp4","name":"01 Hook"}, {"start":"5:06","name":"04 …"}]
voice_plan.py W gaps
voice_plan.py W srt OLD.srt NEW.srt            # before apply: moves subtitles to the new times
voice_plan.py W undo | show
voice_resolve.py W apply retakes               # dry run, then the same with --go
voice_plan.py W points "E:/Youtube/YT Work/Script/Timeline 1 (cut points)"
```

- Before every `--go`: run `preview`, re-read the joins with `transcribe.py … --windows` (it prints the times),
  and check that no word is cut. Long lists: check the joins that were changed in this step.
- Run `transcribe.py` in the background for a full clip. It needs about 5 GB of video memory; if a game or
  Resolve is using the card, add `--cpu`.
- `snapshot` stops when a rebuild would lose something: Fusion comps, disabled or offline clips, other
  tracks in use, another frame rate. Tell the user the reason. Volume changes or FX set on a **single clip**
  are not detected and would be lost, so ask if they made any.
- If `apply` says the timeline changed, the user edited it: take a new snapshot and plan again.
- The rebuild was tested on the Astra recordings and a simulated Resolve, **not yet on a live timeline**. On the
  first real use, look at the result with the user before going to the next step. Then delete this line.

## Report after each step

What was cut (time, reason), length before → after, what to listen to, and the name of the backup timeline.
