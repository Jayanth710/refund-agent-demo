"""Trace-like fixture builders for the demo refund agent."""

from __future__ import annotations

from typing import Any

from demo_agent.agent import CORRECT_APPROVAL_THRESHOLD_USD, run_refund_agent

BUGGY_APPROVAL_THRESHOLD_USD = 1000.0


def trace_id_for_order(order_id: str) -> str:
    """Return the stable demo trace ID for an order."""

    return f"demo-refund-{order_id.lower()}"


def build_trace_for_message(customer_message: str) -> dict[str, Any]:
    """Convert one demo-agent run into a trace-like JSON payload."""

    result = run_refund_agent(customer_message)
    order_id = str(result["order_id"])
    trace_id = trace_id_for_order(order_id)
    root_span_id = f"{trace_id}-root"
    incident_triggered = bool(result["incident_triggered"])

    spans: list[dict[str, Any]] = [
        {
            "span_id": root_span_id,
            "parent_span_id": None,
            "name": "demo_agent.refund_agent",
            "kind": "agent",
            "input": {"customer_message": customer_message},
            "output": {
                "decision": result["decision"],
                "incident_triggered": incident_triggered,
                "bug": result["bug"],
            },
            "status": "error" if incident_triggered else "ok",
        }
    ]

    for index, tool_call in enumerate(result["tool_calls"], start=1):
        spans.append(
            {
                "span_id": f"{trace_id}-tool-{index}",
                "parent_span_id": root_span_id,
                "name": f"tool.{tool_call['tool']}",
                "kind": "tool",
                "output": tool_call["result"],
                "status": "ok",
            }
        )

    return {
        "trace_ref": {
            "trace_id": trace_id,
            "source": "demo_agent",
            "metadata": {
                "scenario": "refund_policy",
                "order_id": order_id,
                "requested_refund_usd": result["requested_refund_usd"],
                "decision": result["decision"],
                "incident_triggered": incident_triggered,
                "bug": result["bug"],
                "buggy_policy_threshold_usd": BUGGY_APPROVAL_THRESHOLD_USD,
                "correct_policy_threshold_usd": CORRECT_APPROVAL_THRESHOLD_USD,
                "buggy_policy_requires_supervisor": result["buggy_policy_requires_supervisor"],
                "correct_policy_requires_supervisor": result["correct_policy_requires_supervisor"],
            },
        },
        "spans": spans,
        "redactions": {},
    }


def build_traces_for_messages(
    customer_messages: list[str] | tuple[str, ...],
) -> list[dict[str, Any]]:
    """Convert demo-agent canary messages into trace-like payloads."""

    return [build_trace_for_message(message) for message in customer_messages]
