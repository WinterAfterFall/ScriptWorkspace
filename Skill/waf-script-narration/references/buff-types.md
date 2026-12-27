# Buff types for WAF HSR scripts

Name the bucket of every buff or debuff you mention. Buffs in the same bucket add together; different buckets multiply, so the type tells the viewer how much the number is worth. Avoid a bare "บัฟดาเมจ" or "บัฟ" when the kit says which kind. A measured result (team damage +15%) is not a buff type: say it is a damage result.

Source for buckets: Vocab/HSR/03-Stats.md (damage formula). Use the Thai wording below; the creator set these terms on 2026-12-21 and they replace older wording such as เจาะต้านทาน, มองข้าม DEF or ศัตรูรับดาเมจเพิ่ม.

## Damage formula buckets

| Type (game) | Thai in script | Note |
|---|---|---|
| ATK% / HP% / DEF% | เพิ่ม ATK x% | Percentage of base stat |
| Flat ATK / HP / DEF | เพิ่ม ATK x หน่วย | Say หน่วย. Formula-based (24% of Astra's ATK + 300) is flat for the receiver |
| Multiplier increase | เพิ่มตัวคูณ (เช่น 160% เป็น 256%) | Changes the skill multiplier itself |
| DMG Boost | เพิ่มดาเมจ x% หรือ เพิ่มโบนัสดาเมจ x% | Say the scope only when limited (การโจมตีปกติ, ประเภทน้ำแข็ง). For all damage types say nothing extra, not ทุกประเภท or ทุกธาตุ |
| CRIT Rate / CRIT DMG | CRIT Rate / CRIT DMG | |
| DEF ignore | ignore DEF x% | Buff on attacker |
| DEF reduction | ลด DEF x% | Debuff on enemy, same bucket as DEF ignore. Pick the term that matches the buff |
| RES PEN | RES PEN x% | Say the element only when limited to one; for all types say nothing extra |
| RES reduction | ลดต้านทาน x% | Debuff on enemy, same bucket as RES PEN |
| Vulnerability | เปราะบาง x% | Debuff on enemy, its own bucket. If it applies only to one damage type, keep the descriptive wording instead: ศัตรูรับดาเมจจากการโจมตีปกติเพิ่มขึ้น x% |
| Broken multiplier | ตอนศัตรูโดน Break | Not a buff, mention only when relevant |

## Extra damage instances (not multipliers)

| Type | Thai | Note |
|---|---|---|
| Additional DMG | ดาเมจเสริม | A separate hit, not an attack; does not trigger attack effects |
| True DMG | True DMG | A % of another hit's damage, ignores the formula |
| Follow-up attack | การโจมตีต่อเนื่อง | An attack type, receives buffs for that type |
| Break / Super Break DMG | ดาเมจ Break / Super Break | Scales with Break Effect |
| Elation DMG | ดาเมจปิติสุข | Elation Path; Merrymake = เพิ่มเสียงหัวเราะ |

## Tempo and resources

| Type | Thai | Note |
|---|---|---|
| SPD | เพิ่มสปีด x หน่วย หรือ x% | Say flat or % |
| Action advance | เร่งแอคชัน x% | Not the same as an immediate action |
| Immediate action / Extra Turn | ได้แอคชันทันที / Extra Turn | |
| Energy | ได้พลังงาน x หน่วย | Flat energy |
| Energy Regen Rate | เพิ่มอัตราการฟื้นฟูพลังงาน x% | Multiplies energy gained |
| Skill Points | คืน/ใช้แต้มสกิล | |

## Other stats

Break Effect, Effect Hit Rate, Effect RES, Outgoing Healing, Shield, DMG Mitigation (ลดดาเมจที่รับ), Weaken (ศัตรูทำดาเมจลดลง), Toughness reduction (ลดเกจ Toughness).

## For every buff, say

1. Type, from the tables above.
2. Recipient: ผู้สวมใส่, ตัวเอง, ทั้งทีม, เพื่อนหนึ่งคน, or the enemy for a debuff.
3. Value with unit (% or หน่วย) and its scope.
4. Condition, duration and cap when they exist.
