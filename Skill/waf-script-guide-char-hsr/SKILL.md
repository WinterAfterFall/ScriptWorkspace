---
name: waf-script-guide-char-hsr
description: Write a Thai YouTube guide-video script for a Honkai Star Rail character in WAF's voice — hook, greeting, skills broken down by core mechanic, build & stats, Light Cone ranking, team comps with Teammate Score, and Eidolons (E1/E2/E4/E6 only) — from raw pasted data. Use this whenever the user hands over HSR character data (skills/traces A2 A4 A6, relic or planar %, light cone %, teammate %, eidolon % vs E0) and wants a script, "เขียนสคริปต์", "ทำสคริปต์ไกด์", "สคริปต์ตัวละคร", "ไกด์ <ชื่อตัวละคร>", or asks to fix/rewrite part of an existing WAF script (เกริ่นนำ, หัวข้อสกิล, Light Cone, จัดทีม, กลุ่มดาว) — even if they don't name the format.
---

# WAF HSR guide-video script

Turn raw character data into a ready-to-read Thai script for the **WAF** channel.
Source spec: `WAF_HSR_Script_Prompt_Guide.md` in the workspace root; this skill is the working version of it.

## Output contract

- All Thai. One **single** markdown code fence, nothing outside it — no greeting, no summary, no explanation of what you did. No nested fences.
- Persona: gamer friend explaining to friends — friendly, fun, tight, energetic. Speaker = **"ผม"** / **"WAF"**, audience = **"ทุกคน"** / **"เพื่อนๆ"**.
- Structure: `##`/`###` headings, `**bold**` for emphasis, `---` between sections, `*` bullets.

## สารบัญ at the very top (user 2026-11-26)

Every script — new or rewritten, guide or comparison video — opens with a **สารบัญ** block above the Hook, so the user sees the whole video at a glance. It's a note for the user, not narration.
- Say how many parts the script has, then one entry per part in script order (Hook + เกริ่นนำ / each Part / ปิดท้าย).
- Each entry: the part's name + **one line on what that part talks about** (its point, not just its title).
- Under each part, list its **sub-topics** (the `###` / `####` headings inside it: each skill topic, each character, each comparison) as nested bullets, a few words each.
- Keep it in sync: when a heading is added, renamed, moved or removed, update the สารบัญ in the same edit.

Write it as a **table** (user 2026-11-26), one row per part; put several sub-topics in one cell as `•` lines joined with `<br>`, and use `—` when a part has none. Shape (inside the script's single fence):

    ## สารบัญ (ไม่ได้พูดในคลิป)
    สคริปต์นี้มี [n] พาร์ท

    | # | พาร์ท | พูดถึงอะไร | หัวข้อย่อย |
    |---:|---|---|---|
    | 1 | **Hook + เกริ่นนำ** | [พูดถึงอะไร] | — |
    | 2 | **[ชื่อพาร์ท]** | [พูดถึงอะไร] | • **[หัวข้อย่อย]:** [สั้น ๆ]<br>• **[หัวข้อย่อย]:** [สั้น ๆ] |

## Hard rules (violating any of these ruins the script)

1. **Strict No-Hallucination.** Any section the raw data doesn't cover → leave blank or write "ไม่มีข้อมูล". Never invent, guess, or "reasonably fill in" numbers, effects, set names or teammates.
2. **Extract only 3 things** from numeric data: **ชื่อ** (item/set/LC/eidolon/teammate name), **%**, **หมายเหตุ** (short note or condition). Drop base stats, flavor text, extra math.
3. **1 decimal place, always**, on every % in the script — `100.0%`, `26.6%`, `-1.9%`. Never 2 decimals, never a bare integer.
4. **Base 100% Absolute Value Rule** for Light Cone, Relic Set, Planar Set, Teammate Score: print absolute values against a 100% base. Raw diff `+20.3%` → `120.3%`; `-4.4%` → `95.6%`. Raw already absolute → use as-is, don't add 100 again. **Eidolon is exempt** — see §7.

## Section order (never reorder)

### 1. เกริ่นนำ (Hook)
> "[ชื่อตัวละคร] ตัวละครพาร์ท [Path] ธาตุ [Element] ตัวล่าสุดของเกมรางดาว ในที่สุดก็ได้เข้าเกมมาให้เราได้ลองเล่นกันแล้วนะครับ [ฉายา/สโลแกน หรือจุดเน้นของคลิป] มีความสามารถอะไร Build แบบไหน ควรเล่นคู่กับใคร คลิปนี้มีคำตอบครับ"

### 2. ทักทาย & จุดเด่น
> "สวัสดีครับผม **WAF** และวันนี้คุณอยู่กับคลิปไกด์ **[ชื่อตัวละคร]** [aka/ฉายา] นะครับ โดย [ชื่อตัวละคร] เป็นตัวละครพาร์ท [Path] ที่จะเล่นเน้น [จุดเด่นสั้นๆ] ส่วนรายละเอียดจะเป็นยังไงนั้นเชิญรับชมครับ"

### 3. อธิบายสกิล — 3-step process
- **Step 1 — Intake:** take in every skill + trace line. Drop nothing, even if it looks redundant.
- **Step 2 — Classify (internal only):** sort into the 5 skill types (`BA`, `Skill`, `Ult`, `Talent`, `Tech`) plus traces `A2 / A4 / A6`. This is scaffolding in your head, never printed.
- **Step 3 — Present by keyword:** regroup into sub-topics by **Keyword / Core Mechanism**, following real gameplay flow. Topic count is **not fixed** — usually 3–6, judged from how complex the kit is. Don't copy the reference example's 5.

**Never label skill types.** No `(Talent & Trace A4)` after a heading, no telling the viewer which is BA/Skill/Ult/Talent/Tech or A2/A4/A6. Refer to them naturally ("สกิลต่อสู้", "ท่าไม้ตาย").

**Core Mechanic Grouping**
- A character's core resource (points/stacks/gauge) is explained **in one topic**. Never scatter the same mechanic across distant topics.
- *Forward-Reference:* if a source of that resource belongs to a skill explained later (e.g. Ultimate), mention only **the name and the amount** there — no full mechanic yet. e.g. "และถ้ากดอัลติ ก็จะได้ Gem Energy เพิ่มอีก 12 หน่วยด้วยครับ"
- *Round-trip Callback:* when you reach that skill's own topic, **never skip it** — mention the effect again briefly **without repeating the number** ("อัลตินี้ยังให้ Gem Energy เพิ่มด้วยนะครับ"), then explain the rest of the skill in full. Full numbers appear only at the forward reference.
- *Per-Stack Buff Binding:* traces/eidolons giving stats that scale with the same stack/resource all get explained together, in the same Core Mechanic topic or an adjacent one.

**Topic Priority Order:** Core Mechanic > BA & Skill > Ultimate.
- BA & Skill are always a pair — if only one touches the core mechanic, both go together.
- *Generator-before-Consumer:* the skill that generates the resource is explained before the one that spends it — unless the character starts with the resource already full/available.

**Bullet Ordering inside a topic:** condition/trigger → main mechanic (how it's gained/unlocked) → related bonus or secondary source → payoff from stacking (if any). Eidolon-specific notes ("สำหรับผู้มี E2…") are **always the last bullet**, never mid-explanation.

**Memosprite Rule:** if the character has a Memosprite (own skill/talent, e.g. Robin, March 7th Hunt), add a **separate sub-topic** for its abilities, placed after the topic that summons/uses it and before the Ultimate topic. Traces/eidolons that buff the Memosprite go in that topic as the last bullet.

### 4. กลุ่มดาว (Eidolon)
**Only E1, E2, E4, E6** — E3 and E5 are never mentioned in the script: no heading, no placeholder like "ไม่มีข้อมูล", no note such as "ข้าม E3 / E5" or "ไม่ได้ทำ E3 / E5". The viewer should not know they were left out. (user 2026-11-11)
Raw is cumulative vs E0. Convert to step-over-step vs the previous eidolon:

`% เพิ่มขึ้น = (ค่าปัจจุบัน ÷ ค่า Eidolon ก่อนหน้า − 1) × 100`

e.g. E1 = 126.6%, E2 = 192.9% (both vs E0) → E2 vs E1 = (192.9 ÷ 126.6 − 1) × 100 ≈ **52.4%**. E4 is compared against E3, E6 against E5 — so you still need the E3/E5 raw values for the math even though they aren't written up (use them only inside the calculation — never print them or name E3/E5 in the output). Never print the cumulative-vs-E0 number raw. If the raw already says it's vs the previous eidolon, use it directly.

Pattern per eidolon: describe **ความสามารถ** first, then close with **"โดย Eidolon นี้จะเพิ่มดาเมจอยู่ที่ x%"** — x is the raw increment, **no +100**.

### 5. แนวทางการปั้น (Build & Stats)
Main Stats (เสื้อ, รองเท้า, ลูกแก้ว, สร้อย) · Sub Stats · Relic Set 4-piece with % ranking · Planar Set 2-piece with % ranking.

### 6. Light Cone
Best first. Describe the signature cone's effect. **Base 100% = 4★ superimpose 1 (BP ขัด 1).** Raw arrives as a diff vs that base → add to 100% and print the full value (`+10%` → `110.0%`, `-5%` → `95.0%`). Already-absolute raw → use directly.

### 7. จัดทีม & Teammate Score
Teammate Score = how much more DMG that teammate enables vs another option. **The % comes with the raw data — don't compute or estimate it.** Pattern: `[ชื่อตัวละคร]: [x]%` followed by a short role note, e.g. `RMC: 135.0%` (ส่งเสริมดาเมจรวมและกลไกทีมได้อย่างทรงพลังที่สุด).
- *Chain Ratio Conversion:* raw given as a chain (`A -> B x` meaning B = A × x) → multiply along the chain, then **rebase so the character the user names = 100.0%** (not necessarily the first in the chain).
- *Manual Override via Ratio:* user supplies a new ratio between two characters ("A มากกว่า B 1.25 เท่า") → recompute that one character off the referenced character's current value; everyone else stays.
- *Variant Disambiguation:* same name, different version → separate rows with labels, never merged: `[ชื่อ] (ร่างเก่า): x%`, `[ชื่อ] (ร่างใหม่): y%`.
- *Row Removal:* user can drop characters from the list; **don't rebase** the rest unless they say so.

## References

- `references/master-prompt.md` — the copy-paste master prompt with the raw-data intake template. Use it when the user wants the prompt itself, or to see which fields to ask for when data is missing.
- `references/reference-example.md` — full Himeko Nova script, the gold standard for tone, heading style and number formatting. Read it before writing your first script; treat its 5 skill topics as one character's shape, not a quota.
