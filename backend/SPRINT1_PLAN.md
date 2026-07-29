# Sprint 1 (Milestone 3) — 2–3 Day Execution Plan

Everything in `backend/` is already written, tested (48/48 passing, 95%
coverage), and documented. What's left is genuinely yours to do: making it
*your* repo history, running a real feedback session, and assembling the
submission. Budget accordingly — this is lighter than building it from
scratch.

## Day 1 — Repo setup + code landed with a real history

- [ ] Create the 13 GitHub issues (`GITHUB_WORKFLOW.md` has the list + a
      `gh` CLI one-liner).
- [ ] Copy `backend/` into your repo (or this zip's structure directly if
      it's not there yet).
- [ ] Instead of one giant commit, land the code in logical slices that
      match the issues — e.g. models → schemas → services → routes →
      tests, or epic-by-epic (auth, then finance, then security, then
      complaints). Doing this in a handful of meaningful, reviewable PRs
      (even solo) gives you real commit history instead of one dump, which
      is what reviewers actually look for.
- [ ] Push, open PRs, self-review or have a teammate glance over 1–2 of
      them, merge.
- [ ] Add `.github/workflows/ci.yml`; confirm it goes green on a PR.
- [ ] Run `flask --app run seed` locally and `python run.py`; smoke-test a
      few endpoints with curl/Postman so you've personally verified it
      works on your machine too (not just in this conversation).

## Day 2 — Real user feedback + fill gaps

- [ ] Run the demo script in `docs/user_feedback_and_next_sprint.md`
      against at least 2–3 real people (reuse your Milestone 1 interview
      contacts if possible — continuity looks good and is genuinely
      easier to arrange).
- [ ] Fill in the feedback table for real.
- [ ] If feedback surfaces a quick fix, do it now, with its own issue/PR —
      shows the feedback loop actually closing, which the rubric rewards.
- [ ] Optional stretch, if time allows: wire up a Postman collection
      exported from `docs/openapi.yaml` so future demos are one-click.

## Day 3 — Assemble and submit

- [ ] Compile the Milestone 3 PDF report from:
  - `docs/openapi.yaml` → paste into
    [editor.swagger.io](https://editor.swagger.io), screenshot the
    rendered spec for the report (evaluators respond better to the
    rendered Swagger UI than raw YAML in a PDF).
  - `docs/test_case_matrix.md` → copy tables directly into the report.
  - `docs/pytest_run_output.txt` → screenshot or paste the coverage
    summary.
  - Screenshots: GitHub Issues board, a merged PR, the green CI check.
  - `docs/user_feedback_and_next_sprint.md` → your filled-in version.
- [ ] Double check the rubric's four Sprint 1 criteria are each
      recognisably answered in the report:
  1. APIs + YAML + story mapping
  2. Code implementation quality
  3. Test case design
  4. pytest presence
- [ ] Zip per the submission guide's naming convention and submit.

## If you're short on time, cut here — not there

If 2–3 days gets tight, the safest place to compress is **Day 2's scope**
(2 feedback sessions instead of 3, skip the Postman collection) — not
Day 1's real-commit-history step or Day 3's report assembly, since those
are what's actually graded per the rubric plus the "consistent process"
criteria in the final evaluation.
