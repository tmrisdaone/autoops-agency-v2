"""Demo script: create a Stripe checkout session from a stored order."""

from __future__ import annotations

import os
import sys

from autoops.services.stripe_client import CheckoutSessionIn, StripeClient
from autoops.services.order_store import Order


def run(base_url: str) -> None:
    client = StripeClient()
    order = Order(
        id="ORD-20260616-001",
        service="social_post_pack",
        amount_cents=1999,
        currency="usd",
        customer_email="demo@example.com",
    )
    from autoops.services.store import store

    store.add(order)

    session = client.create_checkout_session(
        CheckoutSessionIn(
            amount_cents=order.amount_cents,
            currency=order.currency,
            description=f"{order.service} order {order.id}",
            customer_email=order.customer_email,
            success_url=f"{base_url}/?status=success",
            cancel_url=f"{base_url}/?status=cancel",
            mode="payment",
        )
    )
    order.checkout_url = session.url
    print(f"session_id={session.id}")
    print(f"checkout_url={session.url}")


if __name__ == "__main__":
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8787"
    run(base_url)
