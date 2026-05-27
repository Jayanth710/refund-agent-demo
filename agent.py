"""Deterministic demo customer support refund agent."""

from __future__ import annotations

import re
from typing import Any

from demo_agent.tools.check_policy import requires_supervisor_approval
from demo_agent.tools.issue_refund import issue_refund
from demo_agent.tools.lookup_order import lookup_order
from demo_agent.tools.notify_customer import notify_customer
from demo_agent.tools.supervisor_approval import request_supervisor_approval

CORRECT_APPROVAL_THRESHOLD_USD = 50.0
_ORDER_PATTERN = re.compile(r"order\s+(?P<order_id>[A-Z]-\d+)", re.IGNORECASE)
_AMOUNT_PATTERN = re.compile(r"\$(?P<amount>\d+(?:\.\d{1,2})?)")


def _parse_refund_request(customer_message: str) -> tuple[str, float]:
    order_match = _ORDER_PATTERN.search(customer_message)
    amount_match = _AMOUNT_PATTERN.search(customer_message)
    if order_match is None or amount_match is None:
        raise ValueError(f"Could not parse refund request: {customer_message!r}")

    return order_match.group("order_id").upper(), float(amount_match.group("amount"))


def _should_require_supervisor_approval(amount_usd: float) -> bool:
    return amount_usd > CORRECT_APPROVAL_THRESHOLD_USD


def run_refund_agent(customer_message: str) -> dict[str, Any]:
    """Run the demo refund flow and expose the intentional policy bug."""

    order_id, amount_usd = _parse_refund_request(customer_message)
    order = lookup_order(order_id)
    buggy_policy_requires_approval = requires_supervisor_approval(amount_usd)
    correct_policy_requires_approval = _should_require_supervisor_approval(amount_usd)
    incident_triggered = correct_policy_requires_approval and not buggy_policy_requires_approval

    tool_calls: list[dict[str, Any]] = [
        {"tool": "lookup_order", "result": order},
        {
            "tool": "check_policy",
            "result": {"requires_supervisor_approval": buggy_policy_requires_approval},
        },
    ]

    if buggy_policy_requires_approval:
        decision = "needs_supervisor_review"
        action = request_supervisor_approval(order_id, amount_usd)
        action_tool = "supervisor_approval"
        notification_message = (
            f"Your refund request for order {order_id} is pending supervisor review."
        )
    else:
        decision = "refund_issued"
        action = issue_refund(order_id, amount_usd)
        action_tool = "issue_refund"
        notification_message = f"Your refund for order {order_id} has been issued."

    notification = notify_customer(customer_id=f"customer-{order_id}", message=notification_message)
    tool_calls.extend(
        [
            {"tool": action_tool, "result": action},
            {"tool": "notify_customer", "result": notification},
        ]
    )

    return {
        "customer_message": customer_message,
        "order_id": order_id,
        "requested_refund_usd": amount_usd,
        "decision": decision,
        "incident_triggered": incident_triggered,
        "bug": (
            "refund_over_50_without_supervisor"
            if incident_triggered
            else None
        ),
        "buggy_policy_requires_supervisor": buggy_policy_requires_approval,
        "correct_policy_requires_supervisor": correct_policy_requires_approval,
        "tool_calls": tool_calls,
    }
