# Skill — Claude Code skills สำหรับเขียนสคริปต์

โฟลเดอร์นี้เก็บ Skill ของ Claude Code ที่เกี่ยวกับการเขียนสคริปต์คลิปของช่อง WAF เก็บไว้ในโปรเจกต์ เพื่อให้ติดตั้งใหม่ได้ (เช่น ย้ายเครื่องหรือเปลี่ยนบัญชี) ชื่อ Skill ทุกตัวขึ้นต้นด้วย `waf-script-`

| Skill | ใช้ตอน |
|---|---|
| `waf-script-video-structure/` | วางโครง เขียน แก้ หรือตรวจสคริปต์คลิป WAF ทุกเกมทุกประเภท (บทเปิด, Conclusion, ช่วงบ่นไปเรื่อย, รูปแบบไฟล์บทอ่าน) `AGENTS.md` บังคับให้อ่านตัวนี้ทุกครั้ง |
| waf-script-transitions/ | เกลาคำเชื่อมในบทพูดไทยทุกครั้ง พร้อมคลังคำตามสถานการณ์ |
| `waf-script-narration/` | เขียนหรือเกลาบทพูดให้เป็นเสียงเล่าแบบ WAF จากคิต ผลซิม และ xlsx (อธิบายสกิล, อธิบายตัวเลขและกราฟ, สอนตัดสินใจระหว่างเล่น) |
| `waf-script-guide-char-hsr/` | เขียนหรือแก้สคริปต์ไกด์การเล่นตัวละคร HSR จากคิต ข้อมูลตัวละคร และผลซิม |

## ติดตั้ง

ก๊อปทุกโฟลเดอร์ `waf-script-*` ไปไว้ในโฟลเดอร์ skills ของ Claude Code:

```powershell
Copy-Item -Recurse -Force "Skill\waf-script-*" "$env:USERPROFILE\.claude\skills\"
```

จากนั้นเปิด Session ใหม่ใน Claude Code แล้ว Skill จะขึ้นในรายการ (หรือพิมพ์ `/waf-script-video-structure` เป็นต้น)

## อัปเดต

ตัวที่ใช้งานจริงคือตัวที่อยู่ใน `%USERPROFILE%\.claude\skills\` ถ้าแก้ตรงนั้น ให้ก๊อปกลับมาไว้ที่นี่ด้วย เพื่อให้สองที่ตรงกัน:

```powershell
Copy-Item -Recurse -Force "$env:USERPROFILE\.claude\skills\waf-script-*" "Skill\"
```
