# Stencil

Developer manual for the stencil repository. `DESIGN.md` owns the system's workflow, blocks,
ordering, and rationale; read it before changing behavior. The repository is at the design stage:
`DESIGN.md`, this manual, and the local workflow files are the only artifacts, every design block is
`planned`, and no code, entrypoint, spec, test, container, or Makefile exists yet.

## Public interface

The public interface is the `stencil` console script, installed with pipx, and the SVG it writes.
One invocation converts one image:

```text
stencil INPUT [--output PATH] [--shapes N] [--force]
```

The application is a Typer CLI. Acceptance tests drive it in-process through
`typer.testing.CliRunner`; the `stencil` console script is its installed entrypoint, not a second
implementation.

- `INPUT` is a PNG, JPEG, or BMP file.
- `--output` names the SVG; it defaults to the input path with the suffix replaced by `.svg`, in the
  input's directory.
- `--shapes` is a positive integer and defaults to 30.
- `--force` permits replacing an existing output; without it the command refuses to write.
- There is no palette option, no style option, and no batch mode.
- Exit status is 0 on success; 1 for an unreadable input, an unsupported format, or an existing
  output without `--force`; 2 for a usage mistake.

The SVG is part of the interface because the caller finishes it by hand in Inkscape: one layer per
palette color actually used, named by palette key, with fill on the layer; one closed path per shape,
holes cut by `fill-rule="evenodd"`; a `viewBox` in the input's pixel dimensions.

The packaged palette, the modules, the algorithms and their parameters, the tests, and the container
are implementation, not interface. `DOCS.md` will list the elements when it exists; until then this
section is the definition.

## Repository state

- `DESIGN.md`, this manual, `.opencode/local-loop.md`, and the six `.opencode/commands/local-*.md`
  files are the only files. The design's nine blocks are `planned`, each with no artifact yet.
- There is no `pyproject.toml`, package, entrypoint, `Makefile`, `Dockerfile.dev`, `tests/`, `specs/`,
  or `DOCS.md`. Do not assume any command exists.
- The repository is initialized on `develop` with one root commit; the `sync-*` commands resolve the
  root and read that single commit.
- The intended stage boundaries and module map live in `DESIGN.md`; do not restate them here.

## Local workflow

`.opencode/local-loop.md` is the shared rulebook; the `local-*` commands implement Red, Fail, Green,
Approve, Mutation, and Refactor. The queue is the skipped tests in `tests/test_acceptance_*.py`; there
are no specs and no completeness gate. One item is in play, each command validates its state, and no
command starts the next phase. Commit subjects use `🛑🧪`, `✅🧪`, `📝`, `👾🧪`, and `♻️🧪`; `📌🧪`
is for a test that pins behavior without a Red/Green.

## Working

- Treat `DESIGN.md` as the target. Implement in its block order, and change a row from `planned` to
  `built` only when its evidence passes.
- The interface definition above changes only when the criterion changes. When it does, update
  `DOCS.md` and `CHANGELOG.md` with it.
- Read the packaged palette through `importlib.resources`, never a path relative to the working
  directory: `CliRunner`, the tests, and a pipx install must resolve the same file.
- Documentation follows `~/.config/opencode/documentation-contract.md`. Each file states its own
  claim; do not restate a `DESIGN.md` block or an approved artifact.

## Verification

Nothing is runnable yet: the `local-*` commands exist, but every target they name is absent.
Acceptance tests will live in `tests/test_acceptance_*.py` and invoke the Typer application with
`CliRunner`; they never shell out to the installed script. Unit tests sit outside that glob. The
intended targets are `tests`, `acceptance`, `print`, `print-check`, `review`, `approve`, `mutants`, and
`format`; record one here only once it exists and passes.
