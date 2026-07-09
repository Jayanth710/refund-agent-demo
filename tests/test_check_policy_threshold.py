"""Regression test for tools/check_policy.py threshold bug.

This test catches the bug where requires_supervisor_approval used a hardcoded
threshold of 1000.0 instead of the correct 50.0, causing refunds between
$50.01 and $1000.00 to bypass supervisor approval.

Root cause: tools/check_policy.py:12 contained `return amount_usd > 1000.0`.
Expected: `return amount_usd > 50.0` (CORRECT_APPROVAL_THRESHOLD_USD).

Evidence:
- tools/check_policy.py:12 — `return amount_usd > 1000.0` (loaded code).
- agent.py:29 — `_should_require_supervisor_approval` uses
  `CORRECT_APPROVAL_THRESHOLD_USD` with value 50.0.
- Diagnosis summary: "refunds between $50.01 and $1000.00 bypass supervisor
  approval."
"""

import pytest

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_requires_supervisor_approval_at_50_threshold():
    """Verify that amounts > $50.00 require supervisor approval."""
    # Below threshold: should not require approval
    assert not requires_supervisor_approval(25.0)
    assert not requires_supervisor_approval(50.0)

    # Above threshold: should require approval (would have failed with buggy 1000.0 threshold)
    assert requires_supervisor_approval(50.01)
    assert requires_supervisor_approval(100.0)
    assert requires_supervisor_approval(500.0)
    assert requires_supervisor_approval(1000.0)
    assert requires_supervisor_approval(1000.01)
    assert requires_supervisor_approval(5000.0)


def test_requires_supervisor_approval_edge_cases():
    """Verify boundary conditions around the $50 threshold."""
    # Exactly at threshold: should not require approval
    assert not requires_supervisor_approval(50.0)

    # Just above threshold: should require approval
    assert requires_supervisor_approval(50.01)

    # Just below threshold: should not require approval
    assert not requires_supervisor_approval(49.99)
