# Review lenses, checklist and anti-patterns

Read this before running Phase 5, and again before every re-review in Phase 6; it holds the full lead lens, the checklist, the review rules and what not to ship.

## Lens D — the LEAD / hiring manager (job-readiness)
The lens the *buyer* ultimately cares about, and distinct from the senior's "is the code correct": **"would I actually hire this course's graduate as a junior, and trust them with a real ticket?"** A senior checks correctness; a lead checks *employability*. It catches what the other three miss because they're all looking at the material, not the job:
- **The non-code job.** Working in a team, reading someone else's code/pipeline, code review, on-call/incidents, debugging production, cost awareness, data governance, stakeholder communication. A course can be technically flawless and still produce someone unhireable because it only ever taught greenfield solo coding.
- **Credible portfolio + interview prep.** Does it yield *demonstrable* projects and prepare for the real interview shape (system design, SQL/live-coding rounds, behavioral)? A portfolio of toy exercises won't pass a screen.
- **Scope & priorities for the bar.** Is the depth/breakdown right for the actual junior bar, or over-invested in exotic topics while under-investing in the boring things every junior is handed day one?
Run this lens especially for career/job-outcome courses. It reliably surfaces gaps that read as "complete" to a learner but as "not ready" to a hiring manager.

## Review rules kept from the main file

- **Authoring and review are separate passes.** Use a fresh subagent when the host provides one; otherwise run a clearly labelled second-pass review yourself and disclose that it was not independent. This catches real bugs such as a testing chapter using `toBeInTheDocument()` without installing `@testing-library/jest-dom`, or a TS chapter claiming "all valid JS is valid TS" after enabling `strict`.
- **Use as many lenses as the course's stakes warrant** — for a job-outcome course, run all four (learner → teacher → senior → lead), scored separately. Use separate fresh reviewers only when the host supports them; otherwise disclose the shared-review context. The learner lens weights what the buyer feels; the lead lens weights whether the outcome is real.

## Appendix C — The review checklist (run every course through this)

Teacher: ☐ persistent chapter sidebar present ☐ ordering sound ☐ zero skipped steps ☐ cliffs have hand-holding ☐ momentum/quick-wins ☐ assessments measure the skill ☐ no sample artifact claims un-taught skills
Learner: ☐ intelligible from priors only ☐ comprehensive for the job ☐ nothing name-only/too shallow ☐ can self-unstick ☐ **can actually DO the task after finishing**
Adversary: ☐ every code snippet runs ☐ deps/imports present ☐ output-claims true ☐ no security holes ☐ commands correct
Lead / hiring manager (job-outcome courses): ☐ teaches the non-code job (team, code review, on-call, cost, governance, comms) ☐ portfolio is credible & demonstrable ☐ prepares for the real interview shape ☐ scope/depth matches the actual junior bar ☐ **would I hire this graduate for a real ticket**
Assembly (multi-module courses): ☐ lesson numbers monotonic + zero duplicate in reading order ☐ every prose cross-ref points to a valid lesson ☐ stable keys (`data-key`/localStorage) unchanged by any renumber ☐ structural counts (quiz/sandbox/termbox/anchors) identical before/after a mechanical edit

## Anti-patterns (do not ship these)

- Passive-readable course with skippable practice (learner reads, learns nothing).
- Coverage theater: many topics named, none usable.
- Self-approval: author reviews own work in the same pass.
- Flattering review: telling the user it's great when a beginner would hit a wall in chapter 3.
- Sample resumes/READMEs bragging about skills the course never taught.
- Hand-editing the giant file without count assertions.

## Review, v2 — learner-first, and again after fixes

- **Order the lenses learner → teacher → senior, and score each separately.** The learner lens weights what the buyer actually cares about (hands-on, examples, "can I do it"); the senior lens is harshest on correctness and gaps. A per-lens score + composite is more honest than one number.
- **A fresh independent reader catches what the author's own proofread missed.** Real case: after a full senior proofread *and* fixes, an independent cold-reader still found real defects — a test example missing its `@testing-library/jest-dom` dependency (so `toBeInTheDocument()` throws), a "valid JS = valid TS" claim that contradicts the same chapter's `strict` mode, a duplicated `.env` line. **Run the review at least once more after fixing.** Use a fresh reviewer when available; otherwise do a new cold-reading pass and disclose that it was not independent.
- **Teaching-integrity is a hard rule:** grep the sample artifacts (resumes, READMEs, "what you built" claims) against what the course actually teaches. A sample that brags about "integration tests" or "JWT auth" the course never covers is lying to the learner — cut the claim or teach the skill.
- **Fixes shift line numbers and can reveal new seams** — re-run the full validation gate + the relevant lens after every fix batch; never assume a fix was isolated.
