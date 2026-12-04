"""Serialize the stencil SVG document."""

from __future__ import annotations

SVG_NAMESPACE = "http://www.w3.org/2000/svg"
INKSCAPE_NAMESPACE = "http://www.inkscape.org/namespaces/inkscape"


def rectangle_path(width: int, height: int) -> str:
    """Return the full-canvas rectangle as SVG path data."""
    return f"M0,0 L{width},0 L{width},{height} L0,{height} Z"


def document(width: int, height: int, key: str = "black", fill: str = "#111111") -> str:
    """Return the SVG document for one image size and palette layer."""
    path = rectangle_path(width, height)
    return (
        f'<svg xmlns="{SVG_NAMESPACE}" xmlns:inkscape="{INKSCAPE_NAMESPACE}" '
        f'viewBox="0 0 {width} {height}">'
        f'<g inkscape:groupmode="layer" inkscape:label="{key}" id="{key}" fill="{fill}">'
        f'<path id="shape-1" d="{path}" fill-rule="evenodd"/>'
        f"</g></svg>\n"
    )
