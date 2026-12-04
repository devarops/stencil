"""Unit tests for the command line helpers."""

from __future__ import annotations

from pathlib import Path

import pytest
import typer
from PIL import Image

from stencil.cli import layer, require_force


def test_require_force_reports_the_output_on_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Refusing names the output and the flag on stderr."""
    output = tmp_path / "in.svg"
    output.write_text("<svg/>", encoding="utf-8")

    with pytest.raises(typer.Exit) as exit_info:
        require_force(output, False)

    captured = capsys.readouterr()
    assert exit_info.value.exit_code == 1
    assert str(output) in captured.err
    assert "--force" in captured.err


def test_require_force_allows_an_existing_output_with_force(tmp_path: Path) -> None:
    """Force permits replacing an existing output."""
    output = tmp_path / "in.svg"
    output.write_text("<svg/>", encoding="utf-8")

    require_force(output, True)


def test_layer_treats_the_red_ratio_boundary_as_black(tmp_path: Path) -> None:
    """Red exactly one and a half times the other channels is not red-dominant."""
    path = tmp_path / "boundary.png"
    Image.new("RGB", (4, 4), color=(150, 100, 100)).save(path)

    assert layer(path) == ("black", "#111111")


def test_layer_selects_red_above_the_ratio_threshold(tmp_path: Path) -> None:
    """Mean red twice the other channels is red-dominant."""
    path = tmp_path / "red.png"
    Image.new("RGB", (4, 4), color=(200, 100, 100)).save(path)

    assert layer(path) == ("red-medium", "#d9483f")


def test_layer_treats_the_blue_ratio_boundary_as_black(tmp_path: Path) -> None:
    """Blue exactly one and a half times the other channels is not blue-dominant."""
    path = tmp_path / "blue-boundary.png"
    Image.new("RGB", (4, 4), color=(100, 100, 150)).save(path)

    assert layer(path) == ("black", "#111111")


def test_layer_selects_blue_above_the_ratio_threshold(tmp_path: Path) -> None:
    """Mean blue twice the other channels is blue-dominant."""
    path = tmp_path / "blue.png"
    Image.new("RGB", (4, 4), color=(100, 100, 200)).save(path)

    assert layer(path) == ("blue-medium", "#4a7fb5")
