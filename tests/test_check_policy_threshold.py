"""Regression test for refund policy threshold bug.

This test catches the bug described in the diagnosis where
`requires_supervisor_approval` used a threshold of $1000.0 instead of $50.0,
causing a $75 refund to be issued without supervisor approval.

Citation: tools/check_policy.py:12 — threshold was `1000.0` instead of `50.0`.
Evidence: Span demo-refund-a-101-tool-2 output `requires_supervisor_approval: false`
for amount_usd=75.0 confirmed the wrong threshold was active at runtime.
"""

from __future__ import annotations

import pytest

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_requires_supervisor_approval_threshold():
    """Test that refunds over $50 require supervisor approval."""
    # Amounts at or below $50 should NOT require approval
    assert requires_supervisor_approval(50.0) is False
    assert requires_supervisor_approval(49.99) is False
    assert requires_supervisor_approval(0.01) is False

    # Amounts above $50 SHOULD require approval
    # This is the critical case that failed in the incident:
    assert requires_supervisor_approval(75.0) is True
    assert requires_supervisor_approval(50.01) is True
    assert requires_supervisor_approval(100.0) is True
    assert requires_supervisor_approval(1000.0) is True


def test_requires_supervisor_approval_edge_cases():
    """Test boundary conditions for the $50 threshold."""
    # Exactly $50.00 should not require approval
    assert requires_supervisor_approval(50.00) is False

    # Just above $50 should require approval
    assert requires_supervisor_approval(50.01) is True

    # Just below $50 should not require approval
    assert requires_supervisor_approval(49.99) is False
