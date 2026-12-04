"""Read images from disk."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


def dimensions(path: Path) -> tuple[int, int]:
    """Return the pixel dimensions of the image at the path."""
    with Image.open(path) as image:
        return image.size
