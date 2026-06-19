"""Regression test for tools/check_policy.py threshold bug.

This test catches the bug where `requires_supervisor_approval` used a threshold
of 1000.0 instead of the correct 50.0, causing refunds between $50.01 and $1000.00
to bypass supervisor approval.

Cites: tools/check_policy.py:12 — the incorrect `return amount_usd > 1000.0`
comparison that caused a $250 refund to return False instead of True.

Evidence from diagnosis:
- Span demo-refund-a-102-tool-2 output: {'requires_supervisor_approval': False}
  for $250 — directly caused by the wrong threshold.
- agent.py:29 confirms correct threshold is 50.0 via CORRECT_APPROVAL_THRESHOLD_USD.
"""

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_requires_supervisor_approval_at_250_usd():
    """A $250 refund should require supervisor approval (threshold is $50)."""
    result = requires_supervisor_approval(250.0)
    assert result is True, (
        "Expected requires_supervisor_approval(250.0) to return True "
        "because 250.0 > 50.0 (correct threshold), but got False. "
        "This indicates the function is still using the buggy 1000.0 threshold."
    )


def test_requires_supervisor_approval_at_boundary():
    """Edge cases around the $50 threshold."""
    assert requires_supervisor_approval(50.0) is False, "Exactly $50 should not require approval"
    assert requires_supervisor_approval(50.01) is True, "$50.01 should require approval"
    assert requires_supervisor_approval(49.99) is False, "$49.99 should not require approval"


def test_requires_supervisor_approval_below_threshold():
    """Amounts below $50 should not require approval."""
    assert requires_supervisor_approval(25.0) is False
    assert requires_supervisor_approval(0.01) is False


def test_requires_supervisor_approval_above_old_buggy_threshold():
    """Amounts above the old buggy threshold of $1000 should still require approval."""
    assert requires_supervisor_approval(1000.01) is True
    assert requires_supervisor_approval(5000.0) is True
