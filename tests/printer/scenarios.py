"""Approval scenarios shared by the printer scripts."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    """One fixture and the settings that produce its SVG."""

    name: str
    fixture: str
    description: str


SCENARIOS = (
    Scenario(
        name="tiny--default",
        fixture="tiny.jpg",
        description="A 1024 by 768 JPEG at the default settings.",
    ),
)
