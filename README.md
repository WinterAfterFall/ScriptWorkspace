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
├─ Skill/                         Claude Code skills สำหรับเขียนสคริปต์ (ติดตั้งได้)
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
| ชื่อไฟล์ | `<ชื่อ>_Draft.md` | `<ชื่อ> Complete.md` |
| ท้ายไฟล์ | — | หัวข้อ **"หมายเหตุ (ไม่ได้พูดในคลิป)"** รวมจุดที่ตัวเลขไม่ตรงกัน / ชื่อที่ซับถอดไม่ชัด ให้เช็คกับภาพในคลิป |

ไฟล์ Complete ทุกไฟล์มีบรรทัด `>` บนสุด บอกว่าถอดจากไฟล์ SRT ไหน (ซับทั้งช่องเก็บอยู่ที่ `Downloads/Channel_Subtitles/`)

### Script/Complete/HSR/Guide/ — ไกด์ตัวละคร

| ตัวละคร | ไฟล์ |
|---|---|
| Cipher | `Cipher_Guide Complete.md` |
| Phainon | `Phainon_Guide Complete.md` |
| Saber | `Saber_Guide Complete.md` |
| Hysilens | `Hysilens_Guide Complete.md` |
| Sparxie (ฮิบานะ) | `Sparxie_Guide Complete.md` |
| Silver Wolf Lv.999 | `Silver_Wolf_999_Guide Complete.md` |
| Evanescia | `Evanescia_Guide Complete.md` |
| ฮิเมโกะนวดารา | `Himeko_Nova_Guide Complete.md` |
| Gilgamesh | `Gilgamesh_Guide Complete.md` |
| Tohsaka Rin | `Tohsaka_Rin_Guide Complete.md` |
| Robin Summeretto | `Robin_Summeretto_Guide Complete.md` |
| Aventurine คลื่นสำราญ | `Aventurine_Waveflair_Script Complete.md` |
| Pearl | `Pearl_Script Complete.md` |
| Aeon Aha | `Aeon_Aha_Script Complete.md` |

### Script/Complete/HSR/ — คลิปอื่นๆ (กลไก / เทียบ / คำนวณ)

| คลิป | ไฟล์ |
|---|---|
| ช่วงเวลา Aha คืออะไร (กลไก Elation) | `Elation_Mechanic_Script-Complete.md` |
| จะกด Pearl หรือ Aeon Aha ดี | `Aha VS Pearl Complete.md` |
| MMR 300 จำเป็นจริงไหม (Pearl กดอัลติใส่ใคร) | `pearlwolf Complete.md` |
| Extra Eidolon ตัวไหนคุ้มที่สุด | `Affinitive_Eidolon Complete.md` |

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

เก็บ Skill ของ Claude Code ที่เกี่ยวกับการเขียนสคริปต์ ไว้ติดตั้งใหม่ได้ ตอนนี้มี `waf-script-guide-char-hsr` (เขียนสคริปต์ไกด์ตัวละคร HSR) วิธีติดตั้งอยู่ใน `Skill/README.md`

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
