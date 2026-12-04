"""The stencil command line interface."""

from __future__ import annotations

from pathlib import Path

import typer

from stencil.intake import dimensions
from stencil.svg import document

app = typer.Typer()


def should_refuse(output: Path, force: bool) -> bool:
    """Return whether the output exists and force is absent."""
    return output.exists() and not force


def refuse(output: Path) -> None:
    """Report that the output exists and stop."""
    typer.echo(f"{output} already exists; use --force to replace it.", err=True)
    raise typer.Exit(code=1)


def require_force(output: Path, force: bool) -> None:
    """Refuse to replace an existing output without force."""
    if should_refuse(output, force):
        refuse(output)


def output_path(input: Path, output: Path | None) -> Path:
    """Return the named output or the input path with an SVG suffix."""
    return output or input.with_suffix(".svg")


@app.command()
def convert(
    input: Path,
    output: Path | None = typer.Option(None, "--output", help="Write the SVG at this path."),
    force: bool = typer.Option(False, "--force", help="Replace an existing output."),
) -> None:
    """Write an SVG beside the input image, or at the named output."""
    output = output_path(input, output)
    require_force(output, force)

    width, height = dimensions(input)
    output.write_text(document(width, height), encoding="utf-8")
