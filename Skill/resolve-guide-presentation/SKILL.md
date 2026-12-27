---
name: resolve-guide-presentation
description: DRAFT. How each section of a WAF character guide video is shown on screen in DaVinci Resolve - Ability (info box on the right), Relic / Build (centre popup), Light Cone (horizontal bars + side box), Eidolon (vertical bars + side box), Teammate Score (horizontal bars + side box) - which element, page order, what goes in each box, avatar on or off. Use before building the graphics of any guide section, or when the user asks "นำเสนอยังไง", "ช่วงสกิลใช้อะไร", "พาร์ท build ทำยังไง", "Light Cone นำเสนอยังไง", "Eidolon นำเสนอยังไง", "Teammate Score นำเสนอยังไง", "แต่ละพาร์ทใช้ element ไหน", "สไตล์การนำเสนอ", "เริ่มแก้สกิลนำเสนอ", or approves / changes how a section looks. It picks the element and content; the other resolve-* skills build it.
---

# WAF guide presentation

> ## ⚠ ยังไม่สมบูรณ์
> **สกิลนี้ยังไม่สมบูรณ์ เพราะวิธีนำเสนอยังไม่ไฟนอล**
> - Status: **DRAFT**, 0 of 5 sections final
> - เริ่มแก้ไข: **ยังไม่ได้กำหนด** (user has not said when)
> - Based on one video: the Astra Yao guide, 2026-12-22/23

**While this block is here, every use of this skill must warn the user**, once per session, before building:

> สกิลการนำเสนอยังเป็นฉบับร่าง วิธีนำเสนอยังไม่ไฟนอล จะเริ่มแก้ไขเมื่อไหร่ดี? ระหว่างนี้ผมทำตามแบบของคลิป Astra ไปก่อน

- Then carry on with the draft; do not wait for the answer.
- If the user gives a time or event ("หลังคลิป Ellen"), write it on the `เริ่มแก้ไข` line, with the real date if it is a
  day. From then on, say that instead of asking, and when it has come, offer to start.
- Follow the draft, but when the user wants something else, the user wins. Record it (see *Finishing this skill*).

Pictures of every page type: [references/astra-pages.jpg](references/astra-pages.jpg). Look at it first.

## At a glance

| Section | Element | Avatar | Status |
|---|---|---|---|
| 1 Ability | Info Box on the right, over gameplay. Recap: centre popup, pie for damage source | on | draft |
| 2 Relic / Build | Centre popup, pages swap inside it | on | draft |
| 3 Light Cone | Full screen, horizontal bars, then a side box | **off** | draft |
| 4 Eidolon | Full screen, vertical bars, then a side box | **off** | draft |
| 5 Teammate Score | Full screen, horizontal bars per team, then a side box | **off** | draft |

"User" below means the user said it. Everything else is what the Astra video did and may change.

## Rules for all sections

- Text on screen is short points taken from **what is said**, and it appears when it is said (timed from the SRT).
  Not full sentences.
- Navy content background: **Blend 0.9**, so the game shows through faintly (user).
- Section title in English, names in full: `Ellen Joe` (user). `»` means "leads to"; never `- »` together.
- **Avatar off** means deleting only the picture on V5; the voice on A5 stays (user).
- Portrait circle: the character that **owns** the graph, with 2 **light** colours sampled from that same picture (user).
- Never invent a number. Values come from the script or the sim, and the screen matches the voice.

## 1. Ability

**Info Box on the right with a heading and bullets** (user). The gameplay stays visible: the viewer watches the move
while reading.

- One box per topic: heading = the ability's Thai name (`ท่าไม้ตาย`) or the mechanic's name (`Syncopation`).
- 2-5 short bullets: cost, effect with its number, limit or duration. Eidolons that change it go in the same box as
  `E1: …`, `E2: …`.
- Order follows the narration. A long topic gets a second page under the same heading. The box slides out and in when
  the topic changes.
- An interaction with a teammate is its own box (`คอมโบกับ Ellen Joe`), numbered in the order it happens.

**Recap at the end of the section: centre popup** (user):
1. the list of what raises damage, then one page per item with an emote on the left
2. the combo as a **flow of boxes with arrows** growing one by one
3. **damage source as a pie chart**, labels spread over both sides

Build with: `resolve-info-box`, `resolve-pie-chart`, popup spec in `resolve-basic` (`references/PopupTextBoxWithTitle.md`).

## 2. Relic / Build

**One centre popup whose content swaps page by page.** No graph. Order:

| Page | Content |
|---|---|
| `Main Stats` | 4 icons in a row: body, feet, sphere, rope. The stat under each appears when it is said |
| `Target Stats` | left: target values. Right: `Sub Stat Priority`, numbered. A line between them |
| `Relic Set` | one page per set: picture left, set name and 3-4 bullets right |
| `Planar Set` | the same, one page per set |

- Set bullets: how good it is for this character, why, and who should use it instead of the best one.
- The best set comes first.

Build with: popup spec in `resolve-basic`.

## 3. Light Cone

**Horizontal bars, full screen.** Two stages:
1. **Ranking:** portrait circle top left, title `Light Cone`, bars from best to worst with `%`. No side box while the
   ranking is read.
2. **One card at a time:** the portrait leaves, the graph moves left, and the **side box** opens on the right: card
   picture, name, 3-4 bullets. The graph stays the whole time.

- 100% = the agreed free card (`DDD ขัด 5` for Astra). Superimposed cards show `S5` on the bar, `ขัด 5` in the box.
- Boxes only for cards the narration explains: signature first, then alternatives, then the free one.
- Bullets: what it gives, what it is good or bad at for this character, who should take it.
- **Pictures** (user): small `LC\Mini` icon on the bar, full `LC\Standard` card in the box.
- Bars: dark blue shades, the top one darkest but not too dark (user).

Build with: `resolve-hsr-compare-graph`, `resolve-bar-graph`, NoteBox spec in `resolve-basic`.

## 4. Eidolon

**Vertical bars, full screen**, title `Eidolon & LC`. Three stages:
1. **All bars:** LC, E1, E2, E4, E6 with `%` above and the picture below.
2. **One level at a time:** side box with the Eidolon picture, `Eidolon N`, its effects, and last the damage it adds.
3. **Upgrade order:** the box closes, the portrait returns, and the bars **rearrange into the order to buy them**
   (Astra: E1 → E2 → LC).

- E values are the gain **over the step before**. LC is the gain over the free card.
- Keep the bottom margin small, 0.1324 (user). This is why the avatar is off: it covered the pictures.

Build with: `V_BarGraph` and NoteBox specs in `resolve-basic`.

## 5. Teammate Score

**Horizontal bars, one graph per team**, same scene as Light Cone. Title `Teammate Score: <DPS>`, with the Eidolon if the
test used one (`Acheron E2`). Portrait and circle colours are the DPS's.
1. **Ranking** of all supports, best to worst, `Robin Summer` = 100%.
2. **Side box per support**, in the order spoken: chibi emote, name, 2-5 bullets on **why** it ranks there.
3. When the last explained support is done, the box closes and the ranking stays until the transition.

- What to say comes from the script: ranking → why #1 is #1 → the one that differs from what people expect → advice.
- Box only for supports with a real reason. The user removed boxes that just repeated "buffs the team".
- Advice such as speed tuning gets its own page (`Sunday: จูนสปีด`), split in two if long.
- Never average scores across teams (user).

Build with: the same skills as Light Cone.

## Not settled

Seen in the Astra video, **no decision from the user**. Do not fix them silently; raise the ones for the section
being built.

- Eidolon: nothing on screen says what the `%` is compared with.
- Teammate Score: the screen does not show which team was tested.
- Bars: a negative `Min` makes short bars readable, but the lengths no longer match the numbers (198.6% looks close to 100%).
- Side box in the graphs: the bullets are small next to the empty space under them.
- Light Cone: the same card is `Robin's Signature` on the bar and `ใบประจำตัว Robin` in the box.
- Relic: bullets give advice but often not the set's actual effect. The Pearl guide gave the effect first.
- Introduction and sign-off have no graphics, only the avatar.

The conclusion used a full-screen board (`resolve-explainer-board`), one question per page, avatar off (user). It is not one
of the five sections; ask if it should be added when the revision starts.

## Finishing this skill

When the user approves or changes a section:
1. Rewrite that section with the decision and the reason given. Remove its line from *Not settled*.
2. Set its status in the table to `final (date)` and update the count in the warning block.
3. Replace its picture if the look changed.
4. Copy the folder to `E:\Youtube\Workspace\WAF\ScriptWorkspace\Skill\`.

Only the user can call a section final; using it without complaints does not count. When all 5 are final, delete the
warning block, the warning rule and `DRAFT.` in the description.

## Reference files

The Astra generators in `E:\Youtube\Workspace\WAF\DavinciResolveComponent\component\`: `gen_astra_c03_skills.py` and
`astra_c03_popup.py` (Ability, Recap), `gen_astra_c04_build.py` (Build), `gen_hbar_pages.py` with `cfg_astra_bars.py` (Light Cone,
Teammate Score), `gen_astra_c06_eidolon.py` (Eidolon). Copy and edit them instead of starting over. After building, cut each
page into its own piece and export settled graphs as still images: a graph redrawn every frame took up to 2 hours.
