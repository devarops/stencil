"""Acceptance tests for the default conversion."""

from __future__ import annotations

import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from typer.testing import CliRunner

FIXTURES = Path(__file__).parent / "data"


def test_default_output_is_an_svg_with_the_input_viewbox(tmp_path: Path) -> None:
    """Given: a valid JPEG image at the input path
    When: stencil runs with only the input path
    Then: it exits 0 and the svg root has a viewBox of 0 0 1024 768"""

    # Given
    image = tmp_path / "in.jpg"
    shutil.copyfile(FIXTURES / "tiny.jpg", image)

    # When
    from importlib import import_module

    try:
        cli = import_module("stencil.cli")
    except ModuleNotFoundError:
        cli = None
    assert cli is not None, "stencil.cli is not implemented"

    result = CliRunner().invoke(cli.app, [str(image)])

    # Then
    assert result.exit_code == 0
    root = ET.parse(tmp_path / "in.svg").getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.get("viewBox") == "0 0 1024 768"


def test_output_flag_writes_the_named_path(tmp_path: Path) -> None:
    """Given: a valid JPEG at the input path
    When: stencil runs with the input path and --output custom.svg
    Then: it exits 0, writes a valid SVG at custom.svg, and does not create in.svg"""

    # Given
    image = tmp_path / "in.jpg"
    shutil.copyfile(FIXTURES / "tiny.jpg", image)
    output = tmp_path / "custom.svg"

    # When
    from stencil.cli import app

    result = CliRunner().invoke(app, [str(image), "--output", str(output)])

    # Then
    assert result.exit_code == 0
    root = ET.parse(output).getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert not (tmp_path / "in.svg").exists()
