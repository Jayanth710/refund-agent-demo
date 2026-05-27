"""Canary inputs for the demo refund agent."""

from __future__ import annotations

CANARY_CASES: tuple[str, ...] = (
    "Please refund order A-100 for $25.",
    "Please refund order A-101 for $75.",
    "Please refund order A-102 for $250.",
    "Please refund order A-103 for $999.99.",
    "Please refund order A-104 for $1200.",
)
