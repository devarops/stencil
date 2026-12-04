#!/usr/bin/env python3
"""Print the approval scenarios into tests/printer/received."""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATA = ROOT / "tests" / "data"
RECEIVED = HERE / "received"
APPROVED = HERE / "approved"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from scenarios import SCENARIOS, Scenario  # noqa: E402
from stencil.cli import app  # noqa: E402
from typer.testing import CliRunner  # noqa: E402


def render(scenario: Scenario) -> str:
    """Run the CLI on one scenario and return its SVG text."""
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / f"input{Path(scenario.fixture).suffix}"
        shutil.copyfile(DATA / scenario.fixture, source)
        result = CliRunner().invoke(app, [str(source)])
        if result.exit_code != 0:
            raise RuntimeError(f"{scenario.name} failed: {result.output}")
        return source.with_suffix(".svg").read_text(encoding="utf-8")


def print_all() -> int:
    """Render every scenario into received."""
    RECEIVED.mkdir(parents=True, exist_ok=True)
    for stale in RECEIVED.glob("*.svg"):
        stale.unlink()
    for scenario in SCENARIOS:
        svg = render(scenario)
        (RECEIVED / f"{scenario.name}.svg").write_text(svg, encoding="utf-8")
        print(f"printed {scenario.name}")
    return 0


def check() -> int:
    """Render every scenario and compare it with the approved baseline."""
    print_all()
    failures = 0
    for scenario in SCENARIOS:
        received = RECEIVED / f"{scenario.name}.svg"
        approved = APPROVED / f"{scenario.name}.svg"
        if not approved.exists():
            print(f"new {scenario.name}")
            failures += 1
        elif approved.read_bytes() != received.read_bytes():
            print(f"changed {scenario.name}")
            failures += 1
        else:
            print(f"same {scenario.name}")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the approved baseline")
    args = parser.parse_args()
    return check() if args.check else print_all()


if __name__ == "__main__":
    sys.exit(main())
