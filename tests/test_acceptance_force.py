"""Acceptance tests for the overwrite guard."""

from __future__ import annotations

import shutil
from pathlib import Path

from typer.testing import CliRunner

from stencil.cli import app

FIXTURES = Path(__file__).parent / "data"


def test_existing_output_requires_force(tmp_path: Path) -> None:
    """Given: a valid JPEG at the input path and an existing SVG at the output path
    When: stencil runs with only the input path, without --force
    Then: it exits 1 and leaves the SVG byte-identical"""

    # Given
    image = tmp_path / "in.jpg"
    shutil.copyfile(FIXTURES / "tiny.jpg", image)
    output = tmp_path / "in.svg"
    before = b'<svg xmlns="http://www.w3.org/2000/svg"><!-- keep --></svg>\n'
    output.write_bytes(before)

    # When
    result = CliRunner().invoke(app, [str(image)])

    # Then
    assert result.exit_code == 1
    assert output.read_bytes() == before
