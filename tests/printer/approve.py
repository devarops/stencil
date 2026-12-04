#!/usr/bin/env python3
"""Copy the received scenarios into the approved baseline and stage them."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RECEIVED = HERE / "received"
APPROVED = HERE / "approved"

sys.path.insert(0, str(HERE))

from scenarios import SCENARIOS  # noqa: E402


def main() -> int:
    APPROVED.mkdir(parents=True, exist_ok=True)
    expected = {f"{scenario.name}.svg" for scenario in SCENARIOS}
    for name in sorted(expected):
        source = RECEIVED / name
        if not source.exists():
            print(f"missing {name}; run make print")
            return 1
        shutil.copyfile(source, APPROVED / name)
    for stale in APPROVED.glob("*.svg"):
        if stale.name not in expected:
            stale.unlink()
    subprocess.run(["git", "add", str(APPROVED)], check=True, cwd=ROOT)
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        check=True,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    print(staged.stdout, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
