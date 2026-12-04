"""The stencil command line interface."""

from __future__ import annotations

from pathlib import Path

import typer

from stencil.intake import dimensions, mean_color
from stencil.svg import document

app = typer.Typer()


def should_refuse(output: Path, force: bool) -> bool:
    """Return whether the output exists and force is absent."""
    return all((output.exists(), not force))


def refuse(output: Path) -> None:
    """Report that the output exists and stop."""
    typer.echo(f"{output} already exists; use --force to replace it.", err=True)
    raise typer.Exit(code=1)


def require_force(output: Path, force: bool) -> None:
    """Refuse to replace an existing output without force."""
    actions = {True: refuse, False: lambda _: None}
    actions[should_refuse(output, force)](output)


def output_path(input: Path, output: Path | None) -> Path:
    """Return the named output or the input path with an SVG suffix."""
    return {None: input.with_suffix(".svg")}.get(output, output)


def layer(input: Path) -> tuple[str, str]:
    """Return the palette layer key and fill for the image."""
    red, green, blue = mean_color(input)
    dominant = (
        red > 1.5 * max(green, blue),
        blue > 1.5 * max(red, green),
    )
    layers = {
        (True, False): ("red-medium", "#d9483f"),
        (False, True): ("blue-medium", "#4a7fb5"),
    }
    return layers.get(dominant, ("black", "#111111"))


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
    key, fill = layer(input)
    output.write_text(document(width, height, key, fill), encoding="utf-8")
