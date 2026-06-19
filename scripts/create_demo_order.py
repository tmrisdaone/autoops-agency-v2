"""Demo script: create a Stripe checkout session from a stored order.

Usage::

    python scripts/create_demo_order.py [base_url] [order_id=ORD-...]

* ``base_url``  — optional, defaults to ``http://localhost:8787``.
* ``order_id=`` — optional. If omitted, a fresh per-run ID is generated
  (``make_demo_order_id``) so back-to-back runs don't collide on the
  in-memory order store.

The order's id is stamped onto the Stripe Checkout session's metadata so
the webhook receiver can look it up when ``checkout.session.completed``
arrives.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

from autoops.services.stripe_client import CheckoutSessionIn, StripeClient
from autoops.services.order_store import Order


def make_demo_order_id() -> str:
    """Return a stable, unique-per-run demo order ID.

    Format: ``ORD-YYYYMMDD-HHMMSS-<6-hex>``. The second-resolution timestamp
    already makes collisions vanishingly unlikely for a human-driven demo;
    the random suffix is belt-and-suspenders for accidental back-to-back
    invocations in the same second.
    """
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    suffix = os.urandom(3).hex()
    return f"ORD-{ts}-{suffix}"


def _parse_arg(argv: list[str], prefix: str) -> str | None:
    """Return the value following ``prefix=`` in argv, or None."""
    for a in argv:
        if a.startswith(prefix):
            return a.split("=", 1)[1] or None
    return None


def run(base_url: str, order_id: str | None = None) -> None:
    client = StripeClient()
    order = Order(
        id=order_id or make_demo_order_id(),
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
            # THIS is what the webhook receiver reads to find the order.
            # Without it the payment lands in Stripe but nothing in the
            # in-memory store ever flips to ``paid``.
            metadata={"order_id": order.id},
        )
    )
    order.checkout_url = session.url
    print(f"order_id={order.id}")
    print(f"session_id={session.id}")
    print(f"checkout_url={session.url}")


if __name__ == "__main__":
    positional = [a for a in sys.argv[1:] if "=" not in a]
    base_url = positional[0] if positional else "http://localhost:8787"
    explicit_id = _parse_arg(sys.argv[1:], "order_id=")
    run(base_url, order_id=explicit_id)