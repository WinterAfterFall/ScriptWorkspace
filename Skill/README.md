# Skill — Claude Code skills สำหรับเขียนสคริปต์และตัดเสียงพูด

โฟลเดอร์นี้เก็บ Skill ของ Claude Code ที่เกี่ยวกับการเขียนสคริปต์การตัดเสียงพูด และการตั้งโปรเจกต์ตัดต่อของช่อง WAF เก็บไว้ในโปรเจกต์ เพื่อให้ติดตั้งใหม่ได้ (เช่น ย้ายเครื่องหรือเปลี่ยนบัญชี) ตัวที่ใช้เขียนบทชื่อขึ้นต้นด้วย `waf-script-` ส่วนตัวที่ใช้ใน DaVinci Resolve คือ `resolve-voice-edit` (ตัดเสียง) , `resolve-project-setup` (ตั้งโปรเจกต์) และ `resolve-guide-presentation` (วิธีนำเสนอแต่ละหัวข้อ ยังเป็นฉบับร่าง)

| Skill | ใช้ตอน |
|---|---|
| `waf-script-video-structure/` | วางโครง เขียน แก้ หรือตรวจสคริปต์คลิป WAF ทุกเกมทุกประเภท (บทเปิด, Conclusion, ช่วงบ่นไปเรื่อย, รูปแบบไฟล์บทอ่าน) `AGENTS.md` บังคับให้อ่านตัวนี้ทุกครั้ง |
| waf-script-transitions/ | เกลาคำเชื่อมในบทพูดไทยทุกครั้ง พร้อมคลังคำตามสถานการณ์ |
| `waf-script-narration/` | เขียนหรือเกลาบทพูดให้เป็นเสียงเล่าแบบ WAF จากคิต ผลซิม และ xlsx (อธิบายสกิล, อธิบายตัวเลขและกราฟ, สอนตัดสินใจระหว่างเล่น) |
| `waf-script-guide-char-hsr/` | เขียนหรือแก้สคริปต์ไกด์การเล่นตัวละคร HSR จากคิต ข้อมูลตัวละคร และผลซิม |
| `resolve-voice-edit/` | หลังอัดเสียง: ตัดเทคเสีย เสียงกุกกัก ช่วงเงียบ แบ่งพาร์ทตามสคริปต์ แต่งเสียง และ export ในโปรเจกต์ Script Edit (มีสคริปต์ Python ใน `scripts/` ใช้ Whisper ที่ `D:\whisper` และ ffmpeg) |
| `resolve-project-setup/` | หลังวางคลิปลงไทม์ไลน์: แบ่งเป็นหัวข้อ ใส่ทรานซิชันพร้อมเสียงประกอบ เพลงพื้นหลัง และ end scene เป็นไทม์ไลน์ใหม่ (มีสคริปต์ Python ใน `scripts/` ใช้ DaVinci Resolve Studio) |
| `resolve-guide-presentation/` | **ฉบับร่าง ยังไม่สมบูรณ์** วิธีนำเสนอบนจอของแต่ละหัวข้อในคลิปไกด์: Ability, Relic / Build, Light Cone, Eidolon, Teammate Score |

## ติดตั้ง

ก๊อปทุกโฟลเดอร์ `waf-script-*`, `resolve-voice-edit`, `resolve-project-setup` และ `resolve-guide-presentation` ไปไว้ในโฟลเดอร์ skills ของ Claude Code:

```powershell
Copy-Item -Recurse -Force "Skill\waf-script-*", "Skill\resolve-voice-edit", "Skill\resolve-project-setup", "Skill\resolve-guide-presentation" "$env:USERPROFILE\.claude\skills\"
```

จากนั้นเปิด Session ใหม่ใน Claude Code แล้ว Skill จะขึ้นในรายการ (หรือพิมพ์ `/waf-script-video-structure` เป็นต้น)

## อัปเดต

ตัวที่ใช้งานจริงคือตัวที่อยู่ใน `%USERPROFILE%\.claude\skills\` ถ้าแก้ตรงนั้น ให้ก๊อปกลับมาไว้ที่นี่ด้วย เพื่อให้สองที่ตรงกัน:

```powershell
Copy-Item -Recurse -Force "$env:USERPROFILE\.claude\skills\waf-script-*", "$env:USERPROFILE\.claude\skills\resolve-voice-edit", "$env:USERPROFILE\.claude\skills\resolve-project-setup", "$env:USERPROFILE\.claude\skills\resolve-guide-presentation" "Skill\"
```
