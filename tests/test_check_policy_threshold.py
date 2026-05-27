"""Regression test for the refund policy threshold bug.

This test catches the bug where `requires_supervisor_approval` used a
hardcoded threshold of $1000.0 instead of the correct $50.0, causing
refunds between $50 and $1000 to bypass supervisor approval.

Root cause: tools/check_policy.py:12 — `return amount_usd > 1000.0`
should be `return amount_usd > 50.0`.

Evidence: Span demo-refund-a-101-tool-2 (sequence 3) returned
`requires_supervisor_approval: false` for a $75 refund, which is incorrect.
"""

from demo_agent.tools.check_policy import requires_supervisor_approval


def test_requires_supervisor_approval_at_correct_threshold():
    """Verify that refunds over $50 require supervisor approval."""
    # $75 is above the correct $50 threshold → should require approval
    assert requires_supervisor_approval(75.0) is True, (
        "A $75 refund should require supervisor approval (threshold is $50)"
    )

    # $25 is below the $50 threshold → should NOT require approval
    assert requires_supervisor_approval(25.0) is False, (
        "A $25 refund should not require supervisor approval"
    )

    # Edge case: exactly $50 should NOT require approval (> not >=)
    assert requires_supervisor_approval(50.0) is False, (
        "A $50 refund should not require approval (threshold is strictly greater than $50)"
    )

    # Edge case: $50.01 should require approval
    assert requires_supervisor_approval(50.01) is True, (
        "A $50.01 refund should require supervisor approval"
    )
