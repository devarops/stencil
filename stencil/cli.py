"""The stencil command line interface."""

from __future__ import annotations

from pathlib import Path

import typer
from PIL import Image

app = typer.Typer()

SVG_NAMESPACE = "http://www.w3.org/2000/svg"


@app.command()
def convert(input: Path) -> None:
    """Write an SVG beside the input image."""
    with Image.open(input) as image:
        width, height = image.size

    output = input.with_suffix(".svg")
    output.write_text(
        f'<svg xmlns="{SVG_NAMESPACE}" viewBox="0 0 {width} {height}"></svg>\n',
        encoding="utf-8",
    )
