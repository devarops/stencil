"""The stencil command line interface."""

from __future__ import annotations

from pathlib import Path

import typer

from stencil.intake import dimensions
from stencil.svg import document

app = typer.Typer()


@app.command()
def convert(input: Path) -> None:
    """Write an SVG beside the input image."""
    width, height = dimensions(input)

    output = input.with_suffix(".svg")
    output.write_text(document(width, height), encoding="utf-8")
