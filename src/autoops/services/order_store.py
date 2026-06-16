from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass
class Order:
    id: str
    service: str
    amount_cents: int
    currency: str
    customer_email: str | None = None
    status: Literal["pending", "paid", "provisioned", "delivered"] = "pending"
    checkout_url: str | None = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class OrderStore:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def add(self, order: Order) -> Order:
        self._orders[order.id] = order
        return order

    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def mark_paid(self, order_id: str) -> Order | None:
        order = self._orders.get(order_id)
        if order:
            order.status = "paid"
        return order

    def mark_provisioned(self, order_id: str) -> Order | None:
        order = self._orders.get(order_id)
        if order:
            order.status = "provisioned"
        return order

    def list_pending(self) -> list[Order]:
        return [o for o in self._orders.values() if o.status == "pending"]
