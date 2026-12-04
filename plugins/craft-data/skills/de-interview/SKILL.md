---
name: de-interview
description: ซ้อมสัมภาษณ์ Data Engineer แบบสมจริง — SQL สดบน DB จริงที่สร้างให้, pipeline system design ที่ interviewer กดถามต่อเป็นชั้นๆ, behavioral แบบ STAR — ให้คะแนนตาม rubric เฉลยระดับ senior หลังจบข้อ และเก็บสถิติจุดอ่อนไว้ออกซ้ำรอบหน้า Trigger on "ซ้อมสัมภาษณ์ de", "สัมภาษณ์ data engineer", "mock interview", "เตรียมสัมภาษณ์งาน data".
---

# de-interview — ซ้อมให้เหมือนจริง เจ็บตอนซ้อมดีกว่าเจ็บตอนจริง

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

## ก่อนเริ่ม

1. ถ้าเข้าถึงไฟล์ได้ ให้อ่าน journal เดิมที่ `~/Documents/interview-prep/de.md`; ถ้าไม่ได้ ให้ใช้ไฟล์ที่ user อัปโหลดหรือถามสรุปจุดอ่อนรอบก่อน แล้วเอา**ข้อที่เคยพลาดมาออกซ้ำ**
2. ถามสั้นๆ: สัมภาษณ์ที่ไหน/ระดับอะไร (จูนความยาก), วันนี้อยากซ้อมโหมดไหน หรือให้จัดชุดผสม

## 3 โหมด

### SQL สด
- **สร้างสนามจริง**: ถ้า host รันคำสั่งได้ สร้างตาราง + ข้อมูลตัวอย่างใน DuckDB/SQLite (ไฟล์ชั่วคราวนอก repo ของ user) แล้วให้เขียน query จริง **รันตรวจจริง**; รันไม่ได้ ให้แปะ schema + แถวตัวอย่างในแชท ไล่ตรวจ query ทีละขั้นเอง และบอกว่ายังไม่ได้รันจริง
- โจทย์ไล่ระดับ: JOIN หลายตาราง → window functions (running total, rank, gaps-and-islands) → เขียน query เดิมให้เร็วขึ้น
- ตรวจทั้งความถูกและวิธีคิด — ถ้าถูกแต่เขียนแบบ O(แพง) ให้ถามต่อว่า "ตารางนี้พันล้านแถวล่ะ?"

### System design
- โจทย์แนว "ออกแบบ pipeline ingest คลิกสตรีม 10M events/วัน ให้ทีม BI ใช้" — ให้ user เดินก่อน แล้ว**กดถามต่อเป็นชั้นแบบ interviewer จริง**: ทำไมเลือก batch ไม่ streaming? scale 100 เท่า? late events? ข้อมูลผิดย้อนหลัง 3 วัน ทำไง? ต้นทุนลดยังไง?
- สิ่งที่ให้คะแนน: ถาม requirements ก่อนวาด, พูด trade-off เอง (ไม่ใช่ท่อง buzzword), รู้ว่าอะไรไม่รู้

### Behavioral
- คำถามมาตรฐาน (conflict, งานพัง, deadline ชน) — ตรวจโครง STAR: มี Situation/Action ชัดไหม Result วัดได้ไหม
- โยงกับโปรเจกต์จริงของ user (จากบทสนทนา/repo ที่เปิดอยู่ หรือ memory ถ้า host มี) — ช่วยขุดเรื่องจริงมาใช้ตอบ

## กติกาการคุม session

- **ทีละข้อ รอคำตอบจริง ห้ามเฉลยก่อน** — เงียบรอได้ ไม่ต้องรีบช่วย
- ตอบไม่ได้ → hint ทีละชั้น (แบบ interviewer ใจดี) ก่อนเฉลย
- จบข้อ: คะแนน 1–5 ต่อมิติ (ถูกต้อง / สื่อสาร / trade-off awareness) + **เฉลยระดับ senior** — ไม่ใช่แค่เฉลยถูก แต่เฉลยแบบที่ทำให้ผ่านสัมภาษณ์
- น้ำเสียง: ตรง จริงใจ ไม่ปลอบเกินจริง — "ข้อนี้ถ้าเป็นสัมภาษณ์จริงยังไม่ผ่าน เพราะ..."

## จบ session

อัปเดต `~/Documents/interview-prep/de.md` เมื่อเขียนไฟล์ได้; ถ้าไม่ได้ ให้ส่ง journal block ที่ export/save ต่อได้: วันที่, โหมดที่ซ้อม, ข้อที่ทำได้/พลาด (พร้อมหัวข้อความรู้), แนวโน้มเทียบรอบก่อน, สิ่งที่ควรอ่านก่อนซ้อมรอบหน้า
