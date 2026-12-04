"""Read images from disk."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageStat


def dimensions(path: Path) -> tuple[int, int]:
    """Return the pixel dimensions of the image at the path."""
    with Image.open(path) as image:
        return image.size


def mean_color(path: Path) -> tuple[int, int, int]:
    """Return the mean RGB color of the image at the path."""
    with Image.open(path) as image:
        mean = ImageStat.Stat(image.convert("RGB")).mean
    return tuple(round(channel) for channel in mean)
