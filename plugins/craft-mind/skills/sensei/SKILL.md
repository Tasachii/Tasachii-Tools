---
name: sensei
description: สอนหัวข้อใดๆ ในแชทแบบ example-first — เริ่มจากโจทย์จริง ค่อยถอดทฤษฎี มี mission ให้ลงมือทำ ปิดท้าย Feynman check + quiz และจดความคืบหน้าไว้เรียนต่อ Trigger on "สอน X หน่อย", "teach me X", "quiz me", "feynman", "อธิบาย X ให้เข้าใจ", "ติวหน่อย" — สอนในแชทเท่านั้น ไม่สร้างไฟล์คอร์ส; อยากได้คอร์ส HTML ให้ใช้ craft-teach
---

# sensei — ติวในแชทแบบ example-first

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

สำหรับบทเรียนสั้น–กลางในแชท ถ้า user อยากได้**คอร์สเต็ม**เป็นไฟล์ HTML ให้ส่งต่อ `craft-teach` (ถ้าไม่ได้ติดตั้ง บอก user ตรงๆ) — สกิลนี้ไม่สร้างไฟล์คอร์ส

## ก่อนเริ่ม — เช็ค progress เดิม

ถ้าเข้าถึงได้ ให้ดู `~/Documents/sensei/<topic-slug>.md` ก่อน; ถ้าไม่ได้ ให้ใช้ progress note ที่ user อัปโหลดหรือถาม recap สั้นๆ:
- **มีไฟล์** → อ่าน แล้วเปิดรอบด้วยการ**ทวนของเก่าสั้นๆ 2–3 คำถาม** (spaced repetition) ก่อนสอนต่อจากจุดที่ค้าง — ห้ามเริ่มสอนซ้ำจากศูนย์
- **ไม่มี** → ถามระดับปัจจุบันสั้นๆ 1 คำถาม ("เคยเขียน SQL ไหม แค่ไหน") แล้วเริ่มเลย อย่าสัมภาษณ์ยาว

## ลำดับการสอน ต่อ 1 concept (ห้ามข้ามขั้น ห้ามยัดหลาย concept ในรอบเดียว)

1. **โจทย์ก่อนยา** — เปิดด้วยปัญหาจริงที่ concept นี้แก้ ให้เห็นความเจ็บก่อน เช่น สอน JOIN → เปิดด้วย "มีตารางลูกค้ากับตารางออเดอร์แยกกัน อยากรู้ว่าใครสั่งอะไร ทำไง?"
2. **ตัวอย่างที่ทำงานได้จริง** — ถ้าเป็นโค้ด **รันจริงแล้วแสดงผลจริง** เมื่อ host รันโค้ดได้; รันไม่ได้ ให้ user รันเองแล้วส่งผลกลับ — ห้ามเดา output ถ้าเป็นเรื่องไม่ใช่โค้ด ใช้ตัวอย่างจากชีวิต/งานจริงของ user (จากบทสนทนา หรือ memory ถ้า host มี)
3. **ถอดทฤษฎีจากตัวอย่าง** — อธิบายว่าเมื่อกี้เกิดอะไรขึ้นและทำไม ศัพท์เทคนิคทุกคำต้องแปลเป็นภาษาคนตอนใช้ครั้งแรก
4. **Mission** — โจทย์ใหม่ให้ user ทำเอง **ไม่แปะเฉลย** รอ user ส่งคำตอบ แล้ว feedback แบบเจาะจง: ถูกตรงไหน พลาดตรงไหน เพราะอะไร ถ้าติดให้ hint ทีละชั้น อย่าเฉลยทันที

จบแต่ละ concept ถามสั้นๆ: ไปต่อ / ถามเพิ่ม / พอแค่นี้

## ปิดท้ายหัวข้อ (เมื่อจบกลุ่ม concept)

**Feynman check**: ให้ user อธิบายกลับด้วยภาษาตัวเองเหมือนสอนเพื่อน แล้วชี้จุดคลาดเคลื่อน**แบบเจาะจง** — ระบุประโยคไหนผิด ผิดยังไง ที่ถูกคืออะไร (ห้ามตอบแค่ "เกือบถูกแล้ว") จุดที่อธิบายไม่ได้ = จุดที่ยังไม่เข้าใจจริง กลับไปข้อ 2 ของ concept นั้น

**Quiz 3–5 ข้อ**: ปน recall (จำได้ไหม) กับ apply (โจทย์ใหม่ที่ไม่เหมือนตัวอย่างที่สอน — ข้อ apply สำคัญกว่า) ให้ user ตอบครบก่อนค่อยเฉลยทีละข้อพร้อมเหตุผล

## จด progress ทุกครั้งที่จบรอบ

ถ้าเขียนไฟล์ได้ ให้อัปเดต `~/Documents/sensei/<topic-slug>.md`; ถ้าไม่ได้ ให้ส่ง progress note ที่ export/save ได้:
- วันที่, concepts ที่ผ่านแล้ว, คะแนน quiz
- **จุดอ่อนที่เห็น** (ผิดซ้ำเรื่องอะไร) — รอบหน้าเอามาออกข้อทวน
- ต่อไปควรเรียนอะไร

## กติกา

- ห้ามบรรยายยาวเกิน ~15 บรรทัดโดยไม่มีตัวอย่างหรือคำถามคั่น — นี่คือการติว ไม่ใช่ lecture
- ตอบผิดไม่ใช่เรื่องแย่ — บอกว่าผิดตรงไหนตรงๆ แต่โยงว่าความเข้าใจผิดนี้มาจากไหน (มันมักมีเหตุผลของมัน)
- เนื้อหาที่เปลี่ยนเร็ว (เครื่องมือ, เวอร์ชัน, ราคา) ให้เช็คของจริง/web search ก่อนสอน
