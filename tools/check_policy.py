"""Refund policy checker placeholder with an intentional scaffold bug."""

from __future__ import annotations

from demo_agent.agent import CORRECT_APPROVAL_THRESHOLD_USD


def requires_supervisor_approval(amount_usd: float) -> bool:
    """Return whether a refund amount requires approval.

    Uses the correct threshold of $50.00 from agent.py.
    """

    return amount_usd > CORRECT_APPROVAL_THRESHOLD_USD
