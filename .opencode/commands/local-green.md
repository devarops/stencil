---
description: Implement the smallest production change that makes the Red test pass.
---

We are in the Green phase. Read `.opencode/local-loop.md` and follow it.

## Task

- Verify the tree is clean and run the suite. Exactly one test must fail; more or none: report and
  stop.
- Implement only what the failing test requires. Prefer the simplest change, including a naive one.
- Do not modify the test, `.opencode/`, or `tests/printer/approved/`.
- Generalize only when a naive change breaks a passing test.
- Run `make tests` and `make acceptance`; every test must pass.
- Stage only the production files the change requires. Commit:

✅🧪 <summary>

<how the change satisfies the test; why it is minimal; the lesson>

- Show `git diff HEAD~1` and report the undo command. The next command is `/local-approve`; do not
  start it.
