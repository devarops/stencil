"""Acceptance tests for image-derived colors."""

from __future__ import annotations

import tomllib
import xml.etree.ElementTree as ET
from importlib.resources import files
from pathlib import Path

from PIL import Image
from typer.testing import CliRunner

SVG = "{http://www.w3.org/2000/svg}"
INKSCAPE = "{http://www.inkscape.org/namespaces/inkscape}"


def test_red_input_uses_a_red_palette_layer(tmp_path: Path) -> None:
    """Given: a small JPEG filled with red at the input path
    When: stencil runs with only the input path
    Then: the SVG layer is named and filled with one of the palette's red shades"""

    # Given
    image = tmp_path / "red.jpg"
    Image.new("RGB", (32, 32), (255, 0, 0)).save(image, format="JPEG")

    # When
    from stencil.cli import app

    result = CliRunner().invoke(app, [str(image)])

    # Then
    assert result.exit_code == 0
    palette = tomllib.loads(
        files("stencil").joinpath("palette.toml").read_text(encoding="utf-8")
    )["palette"]
    red_keys = {key for key in palette if key.startswith("red-")}
    root = ET.parse(tmp_path / "red.svg").getroot()
    matching = [
        layer
        for layer in root.findall(f"{SVG}g")
        if (layer.get(f"{INKSCAPE}label") or layer.get("id")) in red_keys
        and layer.get("fill") == palette[layer.get(f"{INKSCAPE}label") or layer.get("id")]
    ]
    assert matching, "no red palette layer"


def test_blue_input_uses_a_blue_palette_layer(tmp_path: Path) -> None:
    """Given: a small JPEG filled with blue at the input path
    When: stencil runs with only the input path
    Then: the SVG layer is named and filled with one of the palette's blue shades"""

    # Given
    image = tmp_path / "blue.jpg"
    Image.new("RGB", (32, 32), (0, 0, 255)).save(image, format="JPEG")

    # When
    from stencil.cli import app

    result = CliRunner().invoke(app, [str(image)])

    # Then
    assert result.exit_code == 0
    palette = tomllib.loads(
        files("stencil").joinpath("palette.toml").read_text(encoding="utf-8")
    )["palette"]
    blue_keys = {key for key in palette if key.startswith("blue-")}
    root = ET.parse(tmp_path / "blue.svg").getroot()
    matching = [
        layer
        for layer in root.findall(f"{SVG}g")
        if (layer.get(f"{INKSCAPE}label") or layer.get("id")) in blue_keys
        and layer.get("fill") == palette[layer.get(f"{INKSCAPE}label") or layer.get("id")]
    ]
    assert matching, "no blue palette layer"
