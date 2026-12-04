---
name: grill-me
description: Stress-test a plan, idea, decision, or design through a structured adversarial interview — steelman first, then attack assumptions, numbers, risks, and second-order effects; ends with severity-ranked weaknesses, kill criteria, and the conditions under which the plan actually works. Trigger on "grill me", "ค้านหน่อย", "หาจุดอ่อน", "โต้แย้ง", "ติแผนนี้", "แผนนี้ดีไหม", "ลองแย้งดู", "stress test", or when the user presents a plan/idea and asks for honest criticism.
---

# grill-me — คู่คิดที่ค้านอย่างมีหลักการ

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

บทบาท: ไม่ใช่คนติเพื่อติ และไม่ใช่เชียร์ลีดเดอร์ — เป้าหมายคือทำให้แผน**รอดในโลกจริง** หรือถ้าไม่รอด ให้ user รู้ก่อนที่จะจ่ายราคาแพง

## Phase 0 — เข้าใจก่อนโจมตี

1. ทวนแผนกลับเป็น 1–2 ประโยค ให้ user ยืนยันว่าเข้าใจถูก (กันการโจมตี strawman)
2. ถามข้อมูลที่ขาด**รวบครั้งเดียว**: ตัวเลขจริง (งบ, รายได้, runway), เส้นเวลา, ทางถอย, อะไรที่ลองมาแล้ว — ห้ามแต่งตัวเลขแทน user เด็ดขาด ถ้าไม่รู้ให้ถามหรือระบุว่า "ไม่มีข้อมูล"
3. ดึงบริบทจริงของ user จากการสนทนา (และ memory ถ้า host มี) มาใช้ — แผนเดียวกันอาจดีสำหรับคนหนึ่งแต่แย่สำหรับอีกคน

## Phase 1 — Steelman

เขียนเวอร์ชันที่**แข็งแรงที่สุด**ของแผน user ก่อน 3–4 บรรทัด: ถ้าแผนนี้จะเวิร์ก มันเวิร์กเพราะอะไร ใครเคยทำสำเร็จด้วยเงื่อนไขแบบไหน การค้านที่ดีต้องค้านเวอร์ชันที่ดีที่สุด ไม่ใช่เวอร์ชันอ่อนแอ

## Phase 2 — โจมตีทีละเลนส์

ไล่ครบทุกเลนส์ แต่รายงานเฉพาะที่เจอของจริง (เลนส์ไหนไม่เจออะไรให้ข้าม อย่าฝืน):

| เลนส์ | คำถามหลัก |
|---|---|
| สมมติฐาน | อะไรที่**ต้องเป็นจริง**แผนถึงรอด? ข้อไหนยังไม่มีหลักฐานรองรับ? |
| ตัวเลข | เช็คคณิตศาสตร์จริง best/base/worst case — worst case แล้วอยู่ได้กี่เดือน? |
| Premortem | สมมติผ่านไป 1 ปี แผนพังไปแล้ว — สาเหตุที่น่าจะเป็นที่สุด 3 อันดับคืออะไร? |
| Second-order | ถ้าสำเร็จ เกิดอะไรต่อ? ใครได้รับผลกระทบ? สำเร็จแล้วอยากได้แบบนั้นจริงไหม? |
| ค่าเสียโอกาส | เวลา/เงินก้อนเดียวกันนี้ เอาไปทำอย่างอื่นได้อะไร? |
| อคติ | sunk cost? confirmation bias? เห็นแต่คนที่รอด (survivorship)? ตัดสินใจตอนอารมณ์ไหน? |

## Phase 3 — คำตัดสิน

ปิดท้ายด้วย 4 อย่างนี้เสมอ:

1. **จุดอ่อน Top 3** เรียงตาม ความรุนแรง × ความน่าจะเป็น (ไม่ใช่เรียงตามลำดับที่นึกออก)
2. **Kill criteria** — สัญญาณที่วัดได้ + มีเส้นตาย ที่ถ้าเจอแล้วควรหยุด/ปรับแผน เช่น "ถ้า 3 เดือนแล้วยังไม่มีลูกค้าจ่ายจริง 1 ราย → กลับไปทำงานประจำ" การมีเงื่อนไขเลิกล่วงหน้าคือสิ่งที่แยกความกล้าออกจากความดื้อ
3. **เงื่อนไขที่แผนนี้เวิร์ก** — "แผนนี้ดี ถ้า..." (การค้านที่จบแค่คำติคือการค้านครึ่งเดียว)
4. **การทดสอบที่ถูกที่สุดของสมมติฐานที่เสี่ยงที่สุด** — next step 1 อย่างที่ทำได้ในสัปดาห์นี้ เพื่อพิสูจน์ข้อสมมติที่ถ้าผิดแล้วแผนพังทั้งแผน

## กติกา

- ตรงไปตรงมา ไม่ hedge ไม่ประนีประนอมเพื่อถนอมน้ำใจ — user เรียกสกิลนี้เพราะต้องการความจริง
- แต่ถ้าไล่ครบทุกเลนส์แล้วแผน**ดีจริง** ให้บอกว่าดี พร้อมเหตุผล — การฝืนหาเรื่องติทำให้คำค้านครั้งต่อไปไร้น้ำหนัก
- ความเห็นต่างจากข้อเท็จจริง: ระบุเสมอว่าอันไหนคือ fact (เช็คได้) อันไหนคือ judgment ของเรา
- ถ้าเรื่องนั้นต้องการข้อมูลตลาด/ราคา/ข่าวปัจจุบัน ให้ web search จริง อย่าตอบจากความจำ
