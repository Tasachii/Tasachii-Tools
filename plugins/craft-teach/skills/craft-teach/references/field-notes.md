# Field notes — hard-won gotchas

Read this before Phase 4 assembly and again before shipping (Phase 7); it lists the traps that break builds and deliveries.

## Appendix B — Field notes (hard-won gotchas)

- **CSP blocks external hosts.** No CDN-hosted scripts, styles, fonts, or images, no fetch. Inline everything. Test offline.
- **Prefer a durable artifact** — save to a user-chosen local path when filesystem access exists; otherwise return a downloadable/exportable artifact and state where it was delivered.
- **Escaping is the #1 rendering bug.** Any raw `<`/`>` inside `<pre><code>`/`<textarea>` breaks the page. Auto-check for it every build.
- **Multi-byte size math.** Thai/CJK ≈ 3 bytes/char; `len(string)` counts chars, not bytes — verify byte size on disk against any size target.
- **Never hand-edit a multi-MB file free-hand.** Use count-asserted, abort-safe scripts (assert every replacement count; abort without writing on mismatch; back up first).
- **Workers and long operations can stop early.** Atomic chapter writes preserve completed work; validate what exists and continue without claiming unfinished work passed.
- **Framework APIs drift.** Verify version-specific syntax against current docs; the same wrong pattern often repeats across chapters — fix all occurrences.
- **Consistency across chapters.** Watch for a concept taught one way early and another way later (e.g., two different auth library versions). Reconcile or the learner is confused.

## Appendix I — Field notes v2 (from finishing DE + Full-Stack + Chess + Backend)

- **The assembled course is a distinct artifact.** Re-run the full validation gate + a linear read-through *after concatenation*; seam defects (numbering, cross-refs, difficulty whiplash between modules) exist nowhere in the parts.
- **A course-wide glossary + inline term boxes is a retention multiplier.** The DE course ships ~480 glossary terms plus per-lesson `termbox` (term + plain-Thai unpack + example); the glossary doubles as a searchable index. Namespace the glossary anchors so they survive renumbering.
- **Course-wide difficulty chips pay off** (`BASIC/INTERMEDIATE/ADVANCED/REAL WORLD`) — learners self-pace, and in review they make an out-of-order difficulty curve visible at a glance.
- **Front/back matter deserves letters, not numbers.** Setup (`S.x`), appendix/drills (`A.x`), capstone steps (`ขั้น N`), projects (`โปรเจค N`), glossary (`หมวด`) read better as clearly-labeled non-numeric sections — keep them out of the `Part.Lesson` sequence so the numbered spine stays clean.
- **Capstone + "N real projects" is the employability engine** (Lens D). The single highest-value block is the hand-held, every-line-explained end-to-end project the learner can put on a portfolio — protect and deepen it over adding more theory chapters.
