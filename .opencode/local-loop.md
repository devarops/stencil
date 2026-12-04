# Local workflow

Shared rules for the `local-*` commands. Read this file before acting.

## Queue and contract

- Work from the repository root.
- The queue is the skipped tests in `tests/test_acceptance_*.py`. Each test is one item, and its
  `Given:` / `When:` / `Then:` docstring is the contract. There are no `specs/*.spec.toml`.
- One item is in play: the test `/local-red` unskips or writes. Do not take a second.
- The backlog may remain, including at release. There is no completeness gate.
- Acceptance tests drive the Typer application in-process through `typer.testing.CliRunner`; they
  never shell out to the installed script.

## Test shape

- One test function per scenario.
- The docstring states `Given:`, `When:`, and `Then:` on three lines.
- The body carries `# Given`, `# When`, and `# Then` sections.
- Import the application at module level once the skeleton exists; until then, import inside the
  test so a missing module cannot break collection.
- The ten approval fixtures are for `/local-approve`; acceptance tests use small fixtures.

## Phases

Run the phases in order and never start the next one.

1. **Red** (`/local-red`): agree the three lines with the human, write or unskip exactly one test, and
   leave it failing. No production changes.
2. **Fail** (`/local-fail`): validate the test and commit it with `🛑🧪`.
3. **Green** (`/local-green`): implement the smallest production change that makes it pass; commit
   `✅🧪`. Production is frozen from here except for Refactor.
4. **Approve** (`/local-approve`): print, compare, review, and let the human approve; commit the
   baseline with `📝`. No change is a no-op.
5. **Mutation** (`/local-mutate`): add lower-level tests until no mutant survives in the changed
   modules; commit each kill with `👾🧪`. Tests only.
6. **Refactor** (`/local-refactor`): apply one safe, behavior-preserving refactoring; commit
   `♻️🧪`. Repeat the phase until no safe, CRAP-reducing refactoring remains; then the item is done.
   No mutation re-run.

## State checks

- Red: clean tree; one item chosen; exactly one failing test; no production diff.
- Fail: the only diff is the test and its fixtures; exactly one failure for an assertion or interface
  absence, never a collection error.
- Green: clean tree; exactly one failing test; no test or workflow edits; every suite passes after.
- Approve: clean tree; every suite passes; the baseline exists, or the first approval is manual.
- Mutation: clean tree; every suite passes; only `tests/test_*.py` changes.
- Refactor: clean tree; every suite passes; `approved/` is byte-identical before and after.

A dirty tree, a second failing test, or a missing target stops the command. Report and stop; do not
improvise.

## Invariants

- The same input and flags produce a byte-identical SVG: fixed seeds, stable ids, two-decimal
  coordinates, no timestamps.
- `tests/printer/approved/` holds canonical SVG text. The PNG is a review view and is never staged.
- Production changes only in Green and Refactor. Tests change only in Red, Fail, Mutation, and
  Refactor. Approved artifacts change only in Approve.
- Mutation never changes production or the approved artifact.
- The item ends after the final Refactor pass, when no safe, CRAP-reducing refactoring remains, with
  every suite green and the approved bytes unchanged.

## Approval

- `make print` runs the CLI over the ten fixtures at `--shapes 30` into `received/`.
- `make print-check` fails when any received SVG differs from `approved/`.
- `make review` writes the review page with the scenario docstrings and before/after PNGs rendered by
  `rsvg-convert`; only changed scenarios need human judgment.
- `make approve` copies the accepted files into `approved/` and stages them.
- The human decides all-or-nothing: approve all, approve all accepting the named exceptions, or
  reject. The command never approves on its own.
- There is no spec-gap classification. The Red commit's `Scenario and fixtures:` paragraph is the
  scope record.
- When every scenario is identical, report that there is nothing to approve and stop.

## Mutation

- Scope: the production files changed by the Green commit,
  `git show --name-only --format= HEAD -- stencil/`.
- Run `make mutants PATHS="<files>"`, which runs the full suite against each mutant.
- Kill one survivor per commit: add one test under `tests/test_*.py`, run `make tests`, commit
  `👾🧪 <mutation>`, then run the mutation command again.
- If a survivor cannot be killed without changing production, stop for the human. Do not write a test
  that encodes wrong behavior.
- A full-package run remains the release gate. Skipped acceptance tests are allowed at release.

## Commits

- Use `🛑🧪`, `✅🧪`, `📝 Approve print baseline:`, `👾🧪`, and `♻️🧪`. No Conventional Commits
  prefixes.
- Stage only the phase's files. Report the commit hash and `git revert <hash>`.
- Do not stage `received/`, `review.html`, or the review JSON.

## Targets

`make tests` (unit), `make acceptance` (BDD), `make print`, `make print-check`, `make review`,
`make approve`, `make mutants PATHS=...`, `make format`. A missing target is a stop, not a cue to run
the underlying command by hand.
