#!/usr/bin/env python3
"""Write the approval review page for the received scenarios."""

from __future__ import annotations

import base64
import difflib
import html
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RECEIVED = HERE / "received"
APPROVED = HERE / "approved"
REVIEW = HERE / "review.html"

sys.path.insert(0, str(HERE))

from scenarios import SCENARIOS  # noqa: E402


def status(name: str) -> str:
    """Return new, changed, same, or missing for one scenario."""
    received = RECEIVED / f"{name}.svg"
    approved = APPROVED / f"{name}.svg"
    if not received.exists():
        return "missing"
    if not approved.exists():
        return "new"
    if approved.read_bytes() == received.read_bytes():
        return "same"
    return "changed"


def image(path: Path) -> str:
    """Return a data URI for the SVG, rendered as PNG when possible."""
    tool = shutil.which("rsvg-convert")
    if tool is not None:
        completed = subprocess.run([tool, "--format=png", str(path)], capture_output=True)
        if completed.returncode == 0:
            encoded = base64.b64encode(completed.stdout).decode("ascii")
            return f"data:image/png;base64,{encoded}"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def figure(path: Path | None, caption: str, missing: str) -> str:
    """Return one before or after figure."""
    if path is None or not path.exists():
        return f"<figure><figcaption>{caption}</figcaption><p>{missing}</p></figure>"
    return (
        f'<figure><figcaption>{caption}</figcaption>'
        f'<img src="{image(path)}" alt="{html.escape(path.name)}"></figure>'
    )


def text_diff(received: Path, approved: Path | None) -> str:
    """Return the unified diff, or the received text when there is no baseline."""
    after = received.read_text(encoding="utf-8").splitlines()
    if approved is None or not approved.exists():
        return "\n".join(after)
    before = approved.read_text(encoding="utf-8").splitlines()
    return "\n".join(
        difflib.unified_diff(before, after, fromfile="approved", tofile="received", lineterm="")
    )


def main() -> int:
    rows: list[str] = []
    counts = {"new": 0, "changed": 0, "same": 0, "missing": 0}
    for scenario in SCENARIOS:
        state = status(scenario.name)
        counts[state] += 1
        received = RECEIVED / f"{scenario.name}.svg"
        approved = APPROVED / f"{scenario.name}.svg"
        before = approved if approved.exists() else None
        after = received if received.exists() else None
        diff = text_diff(received, before) if after is not None else ""
        rows.append(
            f'<section class="scenario">'
            f'<h2>{html.escape(scenario.name)} <span class="status {state}">{state}</span></h2>'
            f'<p>{html.escape(scenario.description)}</p>'
            f'<div class="pair">'
            f'{figure(before, "approved", "No approved baseline.")}'
            f'{figure(after, "received", "Missing; run make print.")}'
            f'</div>'
            f'<details><summary>SVG text</summary><pre>{html.escape(diff)}</pre></details>'
            f'</section>'
        )
    renderer = (
        "PNG rendered with rsvg-convert"
        if shutil.which("rsvg-convert")
        else "SVG embedded; rsvg-convert is not installed"
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>stencil approval review</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; }}
.scenario {{ border-top: 1px solid #ccc; padding: 1rem 0; }}
.status {{ font-weight: bold; text-transform: uppercase; }}
.new {{ color: #b00; }} .changed {{ color: #b60; }} .same {{ color: #070; }} .missing {{ color: #b00; }}
.pair {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
figure {{ margin: 0; }}
figcaption {{ font-size: 0.9rem; color: #555; }}
img {{ width: 480px; max-width: 100%; height: auto; border: 1px solid #ddd; background: #fff; }}
pre {{ max-height: 20rem; overflow: auto; background: #f6f6f6; padding: 0.5rem; }}
</style>
</head>
<body>
<h1>stencil approval review</h1>
<p>{renderer}. Received against approved; only changed and new scenarios need judgment.</p>
<p>new {counts["new"]} · changed {counts["changed"]} · same {counts["same"]} · missing {counts["missing"]}</p>
{''.join(rows)}
</body>
</html>
"""
    REVIEW.write_text(page, encoding="utf-8")
    print(REVIEW)
    print(
        f"new {counts['new']} changed {counts['changed']} "
        f"same {counts['same']} missing {counts['missing']}"
    )
    return 1 if counts["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
