"""Regression test for tools/check_policy.py threshold bug.

This test catches the bug where `requires_supervisor_approval` used a hardcoded
threshold of 1000.0 instead of the correct 50.0 (as defined in agent.py's
CORRECT_APPROVAL_THRESHOLD_USD).

Root cause: tools/check_policy.py:12 contained `return amount_usd > 1000.0`.
Evidence: diagnosis confirmed buggy_policy_threshold_usd=1000.0 vs
correct_policy_threshold_usd=50.0, causing refunds in the range ($50, $1000]
to bypass supervisor approval.

This test verifies that a refund amount of $75 (which is > $50 but < $1000)
correctly returns requires_supervisor_approval=True.
"""

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_requires_supervisor_approval_at_75_dollars():
    """A $75 refund should require supervisor approval (threshold is $50)."""
    result = requires_supervisor_approval(75.0)
    assert result is True, (
        "Expected requires_supervisor_approval(75.0) to return True "
        "(amount > $50 threshold), but got False. This indicates the bug "
        "where the threshold was hardcoded to 1000.0 instead of 50.0."
    )


def test_requires_supervisor_approval_at_50_dollars():
    """A $50 refund should NOT require supervisor approval (threshold is > $50)."""
    result = requires_supervisor_approval(50.0)
    assert result is False, (
        "Expected requires_supervisor_approval(50.0) to return False "
        "(amount == $50 threshold, not greater), but got True."
    )


def test_requires_supervisor_approval_at_51_dollars():
    """A $51 refund should require supervisor approval (amount > $50)."""
    result = requires_supervisor_approval(51.0)
    assert result is True, (
        "Expected requires_supervisor_approval(51.0) to return True "
        "(amount > $50 threshold), but got False."
    )


def test_requires_supervisor_approval_at_25_dollars():
    """A $25 refund should NOT require supervisor approval (amount < $50)."""
    result = requires_supervisor_approval(25.0)
    assert result is False, (
        "Expected requires_supervisor_approval(25.0) to return False "
        "(amount < $50 threshold), but got True."
    )
