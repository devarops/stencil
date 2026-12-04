"""Unit tests for the command line helpers."""

from __future__ import annotations

from pathlib import Path

import pytest
import typer

from stencil.cli import require_force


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
