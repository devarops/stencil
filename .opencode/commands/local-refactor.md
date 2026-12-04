---
description: Apply one behavior-preserving refactoring; repeat until none remains.
---

We are in the Refactor phase. Read `.opencode/local-loop.md` and follow it. Read
`~/.config/opencode/refactor-references.md`.

## Task

- Verify the tree is clean and that `make tests` and `make acceptance` pass.
- Read the full text of the last few commit messages for the lessons and the current position.
- Identify safe, behavior-preserving refactorings. Name each from Fowler's catalog with its
  motivation, improvement, and trade-offs.
- A refactoring must lower the mean or the max CRAP without raising the other. Use the ISO 5055
  practices and the reference material only to break a tie.
- If no safe refactoring can lower either aggregate, report that no CRAP-reducing refactoring remains
  and stop without writing or committing.
- Apply only the single most important one. Tests and production may change; behavior may not.
- Run `make tests` and `make acceptance`. Any failure: restore with `git restore .` and stop; do not
  patch the refactoring.
- Run `make print` and `make print-check`. Any difference from `approved/`: restore and stop.
- Stage only the refactored files. Commit:

♻️🧪 <catalog name>

<rationale; improvement; how behavior is preserved; the approved artifact is unchanged; trade-offs;
the lesson>

- Do not run mutation. Show `git diff HEAD~1` and report the undo command. If another safe,
  CRAP-reducing refactoring remains, run `/local-refactor` again; otherwise the item is done.
