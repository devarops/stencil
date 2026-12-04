"""Unit tests for reading images from disk."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from stencil.intake import mean_color


def test_mean_color_converts_a_grayscale_image_to_rgb(tmp_path: Path) -> None:
    """A grayscale image is measured in three RGB channels."""
    path = tmp_path / "gray.png"
    Image.new("L", (4, 4), color=128).save(path)

    assert mean_color(path) == (128, 128, 128)
