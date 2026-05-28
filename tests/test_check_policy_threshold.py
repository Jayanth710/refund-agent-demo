"""Regression test for the refund policy threshold bug.

This test catches the bug where `requires_supervisor_approval` used a
threshold of $1000.0 instead of the correct $50.0, allowing refunds
between $50 and $1000 to bypass supervisor approval.

Root cause: tools/check_policy.py:12 — `return amount_usd > 1000.0`
should have been `return amount_usd > 50.0`.

Evidence: Span demo-refund-a-101-tool-2 (sequence 3) returned
`requires_supervisor_approval: false` for a $75 refund, which is incorrect.
The correct threshold is $50.0 per agent.py:29 and trace metadata.
"""

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_refund_75_requires_supervisor_approval():
    """A $75 refund must require supervisor approval (threshold is $50)."""
    # This would have returned False on the buggy code (75 < 1000)
    # and returns True on the fixed code (75 > 50).
    assert requires_supervisor_approval(75.0) is True


def test_refund_50_does_not_require_approval():
    """A refund exactly at $50 does not require approval (> not >=)."""
    assert requires_supervisor_approval(50.0) is False


def test_refund_51_requires_approval():
    """A $51 refund requires approval (just over the threshold)."""
    assert requires_supervisor_approval(51.0) is True


def test_refund_49_does_not_require_approval():
    """A $49 refund does not require approval (under threshold)."""
    assert requires_supervisor_approval(49.0) is False
