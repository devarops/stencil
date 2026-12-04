"""Unit tests for serializing the stencil SVG document."""

from __future__ import annotations

from stencil.svg import document


def test_document_defaults_the_layer_key_to_black() -> None:
    """Without a palette key the layer is named black."""
    svg = document(4, 3)

    assert 'inkscape:label="black"' in svg
    assert 'id="black"' in svg


def test_document_defaults_the_layer_fill_to_111111() -> None:
    """Without a palette fill the layer uses the black shade."""
    svg = document(4, 3)

    assert 'fill="#111111"' in svg


def test_document_draws_the_path_at_the_image_dimensions() -> None:
    """The path spans the given width and height."""
    svg = document(4, 3)

    assert 'd="M0,0 L4,0 L4,3 L0,3 Z"' in svg
