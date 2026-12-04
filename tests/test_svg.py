"""Unit tests for serializing the stencil SVG document."""

from __future__ import annotations

from stencil.svg import document


def test_document_defaults_the_layer_key_to_black() -> None:
    """Without a palette key the layer is named black."""
    svg = document(4, 3)

    assert 'inkscape:label="black"' in svg
    assert 'id="black"' in svg
