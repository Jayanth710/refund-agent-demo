"""Refund policy checker placeholder with an intentional scaffold bug."""

from __future__ import annotations


def requires_supervisor_approval(amount_usd: float) -> bool:
    """Return whether a refund amount requires approval.

    Intentional Phase 0 bug: this should eventually be 50.0.
    """

    return amount_usd > 1000.0
