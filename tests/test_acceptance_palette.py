"""Acceptance tests for the palette layer."""

from __future__ import annotations

import shutil
import tomllib
import xml.etree.ElementTree as ET
from importlib.resources import files
from pathlib import Path

from typer.testing import CliRunner

SVG = "{http://www.w3.org/2000/svg}"
INKSCAPE = "{http://www.inkscape.org/namespaces/inkscape}"
FIXTURES = Path(__file__).parent / "data"


def test_default_output_has_a_palette_layer_and_a_closed_path(tmp_path: Path) -> None:
    """Given: a valid JPEG at the input path
    When: stencil runs with only the input path
    Then: the SVG has an Inkscape layer named and filled from the palette, and a closed path"""

    # Given
    image = tmp_path / "in.jpg"
    shutil.copyfile(FIXTURES / "tiny.jpg", image)

    # When
    from stencil.cli import app

    result = CliRunner().invoke(app, [str(image)])

    # Then
    assert result.exit_code == 0
    palette_file = files("stencil").joinpath("palette.toml")
    assert palette_file.is_file(), "stencil/palette.toml is missing"
    palette = tomllib.loads(palette_file.read_text(encoding="utf-8"))["palette"]
    root = ET.parse(tmp_path / "in.svg").getroot()
    layers = [
        layer
        for layer in root.findall(f"{SVG}g")
        if layer.get(f"{INKSCAPE}groupmode") == "layer"
    ]
    assert layers, "no Inkscape layer"
    matching = [
        layer
        for layer in layers
        if (layer.get(f"{INKSCAPE}label") or layer.get("id")) in palette
        and layer.get("fill") == palette[layer.get(f"{INKSCAPE}label") or layer.get("id")]
    ]
    assert matching, "no layer named and filled from the palette"
    layer = matching[0]
    paths = layer.findall(f"{SVG}path")
    assert any(path.get("d", "").strip().endswith(("Z", "z")) for path in paths)
