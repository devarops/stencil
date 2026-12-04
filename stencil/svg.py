"""Serialize the stencil SVG document."""

from __future__ import annotations

SVG_NAMESPACE = "http://www.w3.org/2000/svg"


def document(width: int, height: int) -> str:
    """Return the SVG document for one image size."""
    return f'<svg xmlns="{SVG_NAMESPACE}" viewBox="0 0 {width} {height}"></svg>\n'
