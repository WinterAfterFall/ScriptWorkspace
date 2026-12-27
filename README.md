# ScriptWorkspace — ที่ทำสคริปต์คลิปของช่อง WAF

โฟลเดอร์นี้เก็บทุกอย่างที่ใช้เขียนสคริปต์คลิป YouTube ของช่อง **WAF** (ส่วนใหญ่เป็น Honkai: Star Rail และมีบางส่วนเป็น Wuthering Waves) ได้แก่สคริปต์ฉบับที่พูดจริง ผลซิมฯ คลังศัพท์ และคู่มือ Prompt

```
ScriptWorkspace/
├─ Script/
│  ├─ Draft/                      สคริปต์ร่างที่กำลังทำอยู่ (ทุกเกม รวมกัน)
│  └─ Complete/
│     └─ HSR/                     สคริปต์ฉบับสมบูรณ์ คลิปที่ไม่ใช่ไกด์ตัวละคร
│        └─ Guide/                สคริปต์ฉบับสมบูรณ์ คลิปไกด์ตัวละคร
├─ Data/
│  └─ HSR/                        ไฟล์ผลคำนวณ / ผลซิม (.xlsx)
├─ Vocab/
│  ├─ HSR/                        คลังศัพท์ + Kit ตัวละคร HSR
│  └─ Wuwa/                       คลังศัพท์ + Kit ตัวละคร WuWa
├─ Skill/                         Claude Code skills สำหรับเขียนสคริปต์ (waf-script-*) ตัดเสียงพูด (resolve-voice-edit) และตั้งโปรเจกต์ตัดต่อ (resolve-project-setup, resolve-guide-presentation)
├─ AGENTS.md                      คำสั่งให้ AI อ่าน waf-script-video-structure ทุกครั้งที่ทำสคริปต์
├─ WAF_HSR_Script_Prompt_Guide.md คู่มือ Prompt สำหรับเขียนสคริปต์คลิป HSR
├─ WAF_HSR_Kit_Summary_Guide.md   คู่มือ Prompt สำหรับสรุป Kit ตัวละคร HSR ไว้อ่านเอง
├─ WAF_WuWa_Kit_Summary_Guide.md  คู่มือ Prompt สำหรับสรุป Kit ตัวละคร WuWa ไว้อ่านเอง
└─ Hsin_Kit.md                    สรุป Kit ของ Hsin (WuWa)
```

---

## Script/

### Draft vs Complete

| | **Draft** | **Complete** |
|---|---|---|
| คืออะไร | สคริปต์ที่เขียนก่อนอัด (หรือระหว่างอัด) | สคริปต์ตามที่พูดจริงในคลิปที่ลงช่องแล้ว |
| ที่มา | เขียนจากข้อมูลดิบ / ผลซิม | ถอดจากซับของคลิปที่ลงช่อง แล้วตัดเฉพาะช่วงที่พูดซ้ำหรือพูดผิด และแก้คำที่ซับถอดผิด |
| ชื่อไฟล์ | `<ชื่อ>_Draft.md` | `YYYYMMDD <ชื่อ>.md` (วันที่คลิปลงช่องนำหน้า ไม่ต้องมีคำว่า Complete เพราะอยู่ในโฟลเดอร์ Complete แล้ว) |
| ท้ายไฟล์ | — | หัวข้อ **"หมายเหตุ (ไม่ได้พูดในคลิป)"** รวมจุดที่ตัวเลขไม่ตรงกัน / ชื่อที่ซับถอดไม่ชัด ให้เช็คกับภาพในคลิป |

ไฟล์ Complete ทุกไฟล์มีบรรทัด `>` บนสุด บอกว่าถอดจากไฟล์ SRT ไหน (ซับทั้งช่องเก็บอยู่ที่ `Downloads/Channel_Subtitles/`)

### Script/Complete/HSR/Guide/ — ไกด์ตัวละคร

| ตัวละคร | ไฟล์ |
|---|---|
| Cipher | `20250622 Cipher_Guide.md` |
| Phainon | `20250707 Phainon_Guide.md` |
| Saber | `20250722 Saber_Guide.md` |
| Hysilens | `20250823 Hysilens_Guide.md` |
| Sparxie (ฮิบานะ) | `20260309 Sparxie_Guide.md` |
| Silver Wolf Lv.999 | `20260427 Silver_Wolf_999_Guide.md` |
| Evanescia | `20260518 Evanescia_Guide.md` |
| ฮิเมโกะนวดารา | `20260717 Himeko_Nova_Guide.md` |
| Gilgamesh | `20260725 Gilgamesh_Guide.md` |
| Tohsaka Rin | `20260729 Tohsaka_Rin_Guide.md` |
| Robin Summeretto | `20260830 Robin_Summeretto_Guide.md` |
| Aventurine คลื่นสำราญ | `20260917 Aventurine_Waveflair_Guide.md` |
| Pearl | `20261002 Pearl_Guide.md` |
| Aeon Aha | `20261114 Aeon_Aha_Guide.md` |

### Script/Complete/HSR/ — คลิปอื่นๆ (กลไก / เทียบ / คำนวณ)

| คลิป | ไฟล์ |
|---|---|
| MMR 300 จำเป็นจริงไหม (Pearl กดอัลติใส่ใคร) | `20261025 MMR300_Pearl_SilverWolf.md` |
| ช่วงเวลา Aha คืออะไร (กลไก Elation) | `20261029 Elation_Mechanic.md` |
| จะกด Pearl หรือ Aeon Aha ดี | `20261106 Aha_VS_Pearl.md` |
| Extra Eidolon ตัวไหนคุ้มที่สุด | `20261127 Affinitive_Eidolon.md` |

### Script/Draft/

ไว้เก็บสคริปต์ร่างของคลิปที่กำลังทำอยู่ ไม่แยกเกม พอคลิปลงช่องและทำฉบับ Complete แล้ว ก็ลบ Draft ทิ้งได้ (Draft เก่าทั้งหมดลบไปแล้ว ยังดูย้อนหลังได้ใน git history)

---

## Data/HSR/

ไฟล์ผลคำนวณจาก **WAF Simulator** (`D:\coding\WAF\StarRailSimulator`) ที่ใช้ประกอบคลิป

| ไฟล์ | ใช้กับคลิป |
|---|---|
| `Pearl_vs_Aha_Results.xlsx` | จะกด Pearl หรือ Aeon Aha ดี |
| `Pearl_vs_Aha_Results_beam.xlsx` | จะกด Pearl หรือ Aeon Aha ดี (ผลแบบ Beam Search) |
| `Aha Guide.xlsx` | ไกด์ Aeon Aha |
| `Affinitive_Eidolon_Results.xlsx` | Extra Eidolon ตัวไหนคุ้มที่สุด |

---

## Vocab/

คลังศัพท์ไว้เช็คชื่อเรียกให้ถูกตอนเขียนสคริปต์หรือแก้ซับ

* **`Vocab/HSR/`**: ศัพท์ HSR แยกเป็นหมวด (`01-Element` ถึง `09-Glossary`) รวมถึงรายชื่อตัวละคร ไลท์โคน Relic/Planar และ Stat ส่วน `Kits/` เก็บ Kit เต็มของตัวละครรายตัว อ่าน `Vocab/HSR/README.md` ก่อน
* **`Vocab/Wuwa/`**: ศัพท์และข้อมูล WuWa (Echo, Sonata, อาวุธ, ตัวละคร) และ AI Knowledge Pack ส่วน `Kits/` เก็บ Kit รายตัว

---

## Skill/

เก็บ Skill ของ Claude Code ที่เกี่ยวกับการเขียนสคริปต์และตัดเสียงพูด ไว้ติดตั้งใหม่ได้ ตอนนี้มี 5 ตัว

* `waf-script-video-structure`: โครงคลิป WAF ทุกเกมทุกประเภท (`AGENTS.md` ที่ root บังคับให้อ่านตัวนี้ทุกครั้งที่ทำสคริปต์)
* `waf-script-narration`: เกลาบทพูดให้เป็นเสียงเล่าแบบ WAF
* `waf-script-guide-char-hsr`: เขียนหรือแก้สคริปต์ไกด์ตัวละคร HSR
* `waf-script-transitions`: เกลาคำเชื่อมในบทพูดไทย
* `resolve-voice-edit`: ตัดและแต่งเสียงพูดที่อัดแล้วใน DaVinci Resolve (โปรเจกต์ Script Edit) จนได้ไฟล์เดียวพร้อมจุดตัดแบ่ง
* `resolve-project-setup`: ตั้งโปรเจกต์ตัดต่อหลังวางคลิป แบ่งหัวข้อ ใส่ทรานซิชันพร้อมเสียง เพลงพื้นหลัง และ end scene
* `resolve-guide-presentation`: วิธีนำเสนอบนจอของแต่ละหัวข้อในคลิปไกด์ (ฉบับร่าง ยังไม่สมบูรณ์)

วิธีติดตั้งอยู่ใน `Skill/README.md`

---

## คู่มือ Prompt (ไฟล์ `WAF_*.md`)

| ไฟล์ | ใช้ตอน |
|---|---|
| `WAF_HSR_Script_Prompt_Guide.md` | ให้ AI เขียน **สคริปต์คลิปไกด์ HSR** (Persona WAF, ภาษาพูด, ลำดับหัวข้อในคลิป) |
| `WAF_HSR_Kit_Summary_Guide.md` | ให้ AI สรุป **Kit ตัวละคร HSR ไว้อ่านเอง** (ไม่ใช่สคริปต์พูด) |
| `WAF_WuWa_Kit_Summary_Guide.md` | ให้ AI สรุป **Kit ตัวละคร WuWa ไว้อ่านเอง** |

`Hsin_Kit.md` เป็นตัวอย่างไฟล์ที่ทำตาม `WAF_WuWa_Kit_Summary_Guide.md`

---

## กติกาการเขียนสคริปต์ (สรุปย่อ)

* ใช้ภาษาไทยแบบพูด
* ไม่ใส่ชื่อท่า / ชื่อ Eidolon (ใช้ชื่อสถานะหรือแต้มที่ต้องใช้อธิบายกลไกได้)
* สคริปต์ใหม่ไม่ใช้คำว่า "พาร์ท" (ฉบับ Complete เขียนตามที่พูดจริง)
* เรียกตัวละครว่า **ตั้นเหิง**
* จำนวนทองใช้เลขกลมๆ (เช่น 3 ทอง, 6 ทอง)
* ตัวเลขดาเมจทั้งหมดมาจาก **WAF Simulator**
