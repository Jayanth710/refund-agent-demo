"""Regression test for check_policy threshold bug.

This test catches the bug where requires_supervisor_approval used a threshold
of 1000.0 instead of 50.0, causing refunds between $50 and $1000 to bypass
supervisor approval.

Root cause: tools/check_policy.py:12 returned amount_usd > 1000.0 instead of
amount_usd > 50.0, causing requires_supervisor_approval to return False for
a $250 refund (evidence: span demo-refund-a-102-tool-2 output).
"""

from __future__ import annotations

import pytest

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_refund_250_requires_supervisor_approval():
    """A $250 refund should require supervisor approval (threshold is $50)."""
    assert requires_supervisor_approval(250.0) is True


def test_refund_at_threshold_does_not_require_approval():
    """A refund exactly at $50 should not require approval."""
    assert requires_supervisor_approval(50.0) is False


def test_refund_below_threshold_does_not_require_approval():
    """A refund below $50 should not require approval."""
    assert requires_supervisor_approval(25.0) is False


def test_refund_above_threshold_requires_approval():
    """A refund above $50 should require approval."""
    assert requires_supervisor_approval(51.0) is True
    assert requires_supervisor_approval(100.0) is True
    assert requires_supervisor_approval(1000.0) is True
