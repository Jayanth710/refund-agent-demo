"""Refund issuing tool placeholder."""

from __future__ import annotations


def issue_refund(order_id: str, amount_usd: float) -> dict[str, str | float]:
    """Return a placeholder refund response."""

    return {"order_id": order_id, "amount_usd": amount_usd, "status": "issued"}
