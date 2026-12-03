---
description: Agree one BDD acceptance scenario with the human, write or unskip it, and leave it failing.
---

We are in the Red phase of the local loop. Read `.opencode/local-loop.md` and follow it.

## Task

- Work from the repository root and verify the tree is clean.
- Choose the item with the human: a skipped test in `tests/test_acceptance_*.py`, or a new scenario.
  Do not take a second item.
- Agree the `Given:`, `When:`, and `Then:` lines before writing anything. Ask one question at a time
  and keep revising until the human accepts all three.
- Write exactly one test function: the three-line docstring, the `# Given` / `# When` / `# Then`
  sections, and `CliRunner`. If the scenario already exists as a skipped test, remove its skip and
  refine the body; do not rewrite unrelated tests.
- Run the single test node. Confirm exactly one test fails, and that the failure is an assertion or
  an interface absence inside the body. A collection, import, or syntax error is not a valid Red.
- Do not modify production, other tests, `.opencode/`, or `tests/printer/approved/`.
- Leave the test uncommitted.

Report the path, the failing assertion, and that the next command is `/local-fail`.
