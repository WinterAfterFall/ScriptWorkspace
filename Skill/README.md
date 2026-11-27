# Skill — Claude Code skills สำหรับเขียนสคริปต์

โฟลเดอร์นี้เก็บ Skill ของ Claude Code ที่เกี่ยวกับการเขียนสคริปต์คลิปของช่อง WAF เก็บไว้ในโปรเจกต์ เพื่อให้ติดตั้งใหม่ได้ (เช่น ย้ายเครื่องหรือเปลี่ยนบัญชี)

| Skill | ใช้ตอน |
|---|---|
| `waf-script-guide-char-hsr/` | เขียนสคริปต์คลิปไกด์ตัวละคร HSR ด้วยสำนวนของ WAF จากข้อมูลดิบ (สกิล, Trace, Relic/ไลท์โคน %, Teammate Score, Eidolon) และใช้แก้บางหัวข้อของสคริปต์ที่มีอยู่แล้ว |

## ติดตั้ง

ก๊อปโฟลเดอร์ Skill ไปไว้ในโฟลเดอร์ skills ของ Claude Code:

```powershell
Copy-Item -Recurse -Force "Skill\waf-script-guide-char-hsr" "$env:USERPROFILE\.claude\skills\"
```

จากนั้นเปิด Session ใหม่ใน Claude Code แล้ว Skill จะขึ้นในรายการ (หรือพิมพ์ `/waf-script-guide-char-hsr`)

## อัปเดต

ตัวที่ใช้งานจริงคือตัวที่อยู่ใน `%USERPROFILE%\.claude\skills\` ถ้าแก้ตรงนั้น ให้ก๊อปกลับมาไว้ที่นี่ด้วย เพื่อให้สองที่ตรงกัน:

```powershell
Copy-Item -Recurse -Force "$env:USERPROFILE\.claude\skills\waf-script-guide-char-hsr" "Skill\"
```
