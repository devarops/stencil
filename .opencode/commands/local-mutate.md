---
description: Add lower-level tests until no mutant survives in the modules the Green commit changed.
---

We are in the Mutation phase. Read `.opencode/local-loop.md` and follow it.

## Task

- Verify the tree is clean and that `make tests` and `make acceptance` pass.
- Collect the production files changed by the Green commit:
  `git show --name-only --format= HEAD -- stencil/`.
- Run `make mutants PATHS="<files>"`. Read the survivors.
- For one survivor at a time:
  - Write one lower-level test under `tests/test_*.py` that pins the behavior the mutant changes.
  - Run `make tests`; it must pass on the current code.
  - Stage only that test and commit `👾🧪 <the mutation>`, naming the survivor and why the test kills
    it.
  - Run `make mutants PATHS="<files>"` again and take the next survivor.
- If a survivor cannot be killed without changing production, stop and report it. Do not change
  production and do not write a test that encodes wrong behavior.
- Do not touch `tests/printer/approved/`. When no survivor remains, report it. The next command is
  `/local-refactor`; do not start it.
