---
description: Print, review, and record the human approval of the SVG baseline.
---

We are in the Approve phase. Read `.opencode/local-loop.md` and follow it.

## Task

- Verify the tree is clean and that `make tests` and `make acceptance` pass.
- Run `make print`. Run `make print-check`; if it passes, report "No visual difference; nothing to
  approve." and stop. Do not commit.
- Run `make review`; it writes the review page with the scenario docstrings and before/after PNGs.
- Present the review: each changed scenario, its docstring, and the visible or textual difference.
  Only changed scenarios need judgment.
- Ask the human to decide all-or-nothing: `approve all`, `approve all accepting <n> <reason>`, or
  `reject`. Do not approve on your own and do not accept a partial request.
- On rejection: copy nothing, commit nothing, list the rejected scenarios, and stop.
- On approval: run `make approve`; confirm the staged set contains only `tests/printer/approved/` and
  the files the target is meant to stage. Stage no `received/` file and no `review.html`. Commit:

📝 Approve print baseline: <scenarios>

<the approved scenarios; the reviewed HEAD; the Red commit's Scenario and fixtures paragraph; the
fact that the suites and the baseline agree>

- Report the commit hash and `git revert <hash>`. The next command is `/local-mutate`; do not start
  it.
