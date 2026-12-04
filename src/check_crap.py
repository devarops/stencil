"""Report the CRAP score of every function in the stencil package.

CRAP(m) = comp(m) ** 2 * (1 - cov(m)) ** 3 + comp(m)

Reads coverage.json from `make coverage` and radon's cyclomatic complexity,
prints the mean and max over the whole population, and lists every function.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

from radon.complexity import cc_visit  # type: ignore[import-untyped]

DEFAULT_COVERAGE = "coverage.json"
DEFAULT_SOURCE = "stencil"
DEFAULT_THRESHOLD = 8.0


class Score(NamedTuple):
    """One function's CRAP score and the measurements behind it."""

    crap: float
    complexity: int
    coverage: float
    path: str
    name: str
    lineno: int


def crap_score(complexity: int, coverage: float) -> float:
    """Return the CRAP score of one function."""
    return complexity**2 * (1 - coverage) ** 3 + complexity


def coverage_fraction(
    executed_lines: Iterable[int],
    missing_lines: Iterable[int],
    lineno: int,
    endline: int,
) -> float:
    """Return the covered fraction of a function's executable lines."""
    executed = set(executed_lines)
    inside = {line for line in executed | set(missing_lines) if lineno <= line <= endline}
    if not inside:
        return 1.0
    return len(executed & inside) / len(inside)


def _functions(blocks: Iterable[Any], prefix: str = "") -> Iterator[tuple[Any, str]]:
    """Yield every function and closure with its qualified name."""
    for block in blocks:
        if hasattr(block, "methods"):
            continue
        name = f"{prefix}{block.fullname}"
        yield block, name
        yield from _functions(block.closures, f"{name}.")


def _coverage_index(document: dict[str, Any]) -> dict[Path, Any]:
    """Map each measured file to its coverage entry, by resolved path."""
    return {Path(name).resolve(): data for name, data in document["files"].items()}


def collect(source_dir: Path, coverage_document: dict[str, Any]) -> list[Score]:
    """Return one score per function under the source directory."""
    index = _coverage_index(coverage_document)
    results: list[Score] = []
    for path in sorted(source_dir.rglob("*.py")):
        data = index.get(path.resolve())
        for block, name in _functions(cc_visit(path.read_text(encoding="utf-8"))):
            fraction = (
                0.0
                if data is None
                else coverage_fraction(
                    data["executed_lines"],
                    data["missing_lines"],
                    block.lineno,
                    block.endline,
                )
            )
            results.append(
                Score(
                    crap=crap_score(block.complexity, fraction),
                    complexity=block.complexity,
                    coverage=fraction,
                    path=str(path),
                    name=name,
                    lineno=block.lineno,
                )
            )
    return results


def _print_report(results: list[Score], threshold: float) -> None:
    """Print the whole-population CRAP report."""
    values = [score.crap for score in results]
    mean = sum(values) / len(values) if values else 0.0
    maximum = max(values) if values else 0.0
    print(f"CRAP mean {mean:.2f} max {maximum:.2f} over {len(results)} functions")
    print(f"{'CRAP':>7}  {'CC':>3}  {'Coverage':>8}  Function")
    for score in sorted(results, key=lambda item: item.crap, reverse=True):
        print(
            f"{score.crap:7.2f}  {score.complexity:3d}  {score.coverage:7.1%}  "
            f"{score.path}:{score.lineno} {score.name}"
        )
    offending = [score for score in results if score.crap > threshold]
    print(f"{len(offending)} function(s) above the CRAP threshold of {threshold:g}.")


def main(argv: list[str] | None = None) -> int:
    """Print the CRAP report and return zero when it was produced."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--coverage", default=DEFAULT_COVERAGE, help="coverage.py JSON report")
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="package directory to score")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    args = parser.parse_args(argv)

    try:
        document = json.loads(Path(args.coverage).read_text())
    except FileNotFoundError:
        print(f"{args.coverage} not found; run make coverage first.", file=sys.stderr)
        return 2

    results = collect(Path(args.source), document)
    if not results:
        print("No functions found to score.", file=sys.stderr)
        return 2
    _print_report(results, args.threshold)
    return 0


if __name__ == "__main__":
    sys.exit(main())
