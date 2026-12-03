---
description: Validate the Red test and commit it.
---

We are in the Fail sub-phase. Read `.opencode/local-loop.md` and follow it.

## Task

- Verify that the only uncommitted changes are the new test and its fixtures. Anything else: list it
  and stop.
- Run the single test node and confirm that exactly one test fails for an assertion or interface
  absence, never a collection error.
- Confirm the docstring has `Given:`, `When:`, and `Then:`, and the body has the three sections.
- Confirm the test belongs to the chosen item and does not close a second scenario.
- Stage only the test and its fixtures. Commit:

🛑🧪 <the Then behavior>

<the Given/When/Then; the fixture; why it fails now; what remains open; confirmation that no other
test fails; Scenario and fixtures: <the fixture and state>>

- Report the commit hash and `git revert <hash>`. The next command is `/local-green`; do not start it.
