# GitHub Workflow — Sprint 1 (Milestone 3)

This is the concrete process for managing this sprint's work in GitHub, per
the project guide's Do's/Don'ts (feature branches, tagged reviewers, linked
issues, no direct pushes to `main`). As the person managing GitHub for this
sprint, this doc is your checklist.

## Repo layout assumption

```
your-repo/
  backend/      <- this folder's contents go here
  frontend/     <- already exists from Milestone 2
  .github/      <- from this folder, at the REPO ROOT (not inside backend/)
```
If your actual layout differs, only the CI workflow's `working-directory`
and `paths` filters in `.github/workflows/ci.yml` need adjusting.

## Branching

- `main` — always deployable; protected, no direct pushes.
- `develop` — integration branch for the sprint (optional if your team is
  small enough to PR straight into `main`; either is fine, just be
  consistent).
- Feature branches, one per issue:
  ```
  feature/<story-id>-<short-slug>
  ```
  e.g. `feature/1.1-record-expense`, `feature/2.1-otp-verification`

## Commit messages

```
<type>(<scope>): <short summary>

<optional body>
```
Types: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`.
Scope: the epic or module, e.g. `finance`, `security`, `complaints`, `auth`.

Examples:
```
feat(finance): implement expense creation endpoint (Story 1.1)
test(security): add OTP verification conflict/404 cases
docs(openapi): map all Sprint 1 endpoints to user stories
```

## Issues for this sprint (create these first, then branch from them)

Copy this list into GitHub Issues (or import via the GitHub CLI — see
below). Each maps 1:1 to a section of `docs/test_case_matrix.md`.

| # | Title | Story | Suggested branch |
|---|---|---|---|
| 1 | Auth: login + JWT issuance with role claim | Infra | `feature/auth-login-jwt` |
| 2 | Finance: record society expense | 1.1 | `feature/1.1-record-expense` |
| 3 | Finance: financial dashboard aggregation | 1.2 | `feature/1.2-financial-dashboard` |
| 4 | Finance: resident views + pays maintenance bill | 1.3 | `feature/1.3-pay-maintenance-bill` |
| 5 | Security: resident pre-approves visitor (OTP issuance) | 2.2 | `feature/2.2-visitor-preapproval` |
| 6 | Security: guard verifies visitor OTP at gate | 2.1 | `feature/2.1-otp-verification` |
| 7 | Security: courier logging + collection | 2.3 | `feature/2.3-courier-tracking` |
| 8 | Complaints: resident raises complaint + auto-routing | 3.1, 6.7 | `feature/3.1-raise-complaint` |
| 9 | Complaints: secretary updates status/remarks | 3.2 | `feature/3.2-complaint-resolution` |
| 10 | Complaints: tracking/listing + detail view | 3.3 | `feature/3.3-complaint-tracking` |
| 11 | Test suite + coverage report | all | `feature/test-suite-sprint1` |
| 12 | OpenAPI spec + test case matrix docs | all | `feature/sprint1-docs` |
| 13 | CI pipeline (GitHub Actions) | — | `feature/ci-pipeline` |

Quick way to create all of these via the `gh` CLI (adjust labels/assignee):
```bash
gh issue create --title "Auth: login + JWT issuance with role claim" \
  --body "See .github/ISSUE_TEMPLATE/user_story_task.md" --label "sprint-1,backend"
# repeat per row, or script a loop over the table above
```

## Per-issue flow

1. `git checkout -b feature/<story-id>-<slug>`
2. Implement + write tests locally; run `python -m pytest -v --cov=app`.
3. Commit with the convention above; push the branch.
4. Open a PR using `.github/PULL_REQUEST_TEMPLATE.md` (auto-populated),
   link `Closes #<issue>`, tag your code reviewer.
5. Reviewer checks: tests pass in CI, error handling present, YAML/test
   matrix updated. Address all comments before merging.
6. Merge via **squash merge** into `develop`/`main` — keeps history one
   commit per story, easy to scan for the milestone report.
7. Delete the feature branch after merge.

## What NOT to do (from the project guide)

- Don't push directly to `main`.
- Don't share one branch across multiple people — one branch per person
  per issue.
- Don't merge without the tagged reviewer's approval, even under deadline
  pressure.
- Don't let CI fail silently — a red check on a PR blocks merge by
  convention here, even though branch protection isn't force-enabled.

## Screenshots you'll want for the Milestone 3 report

- GitHub Issues board (all 13, showing status)
- One merged PR showing the review conversation
- The green CI check on a PR
- `docs/pytest_run_output.txt` output (already captured for you)
