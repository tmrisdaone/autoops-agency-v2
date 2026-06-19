from __future__ import annotations

import os
import stripe as _stripe_lib
from pydantic import BaseModel


class CheckoutSessionIn(BaseModel):
    amount_cents: int
    currency: str
    description: str
    customer_email: str | None = None
    success_url: str
    cancel_url: str
    mode: str = "payment"
    # Free-form key/value pairs attached to the Stripe Checkout session.
    # The webhook receiver relies on this for order correlation — in
    # particular ``order_id`` must be set by the caller so the webhook can
    # look up the right Order in the store. Anything we add here is sent
    # to Stripe verbatim, so do not put secrets in it.
    metadata: dict[str, str] = {}


class CheckoutSessionOut(BaseModel):
    id: str
    url: str
    status: str
    amount_total: int | None = None
    customer_email: str | None = None


class StripeClient:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.getenv("STRIPE_API_KEY", "")
        if not self.api_key:
            raise ValueError("STRIPE_API_KEY is missing")
        _stripe_lib.api_key = self.api_key

    def create_checkout_session(self, payload: CheckoutSessionIn) -> CheckoutSessionOut:
        # Always tag the session with the source so we can tell our own
        # sessions apart from anything else landing on the webhook. Caller
        # metadata wins on key conflict so callers can override ``source``
        # in tests if they ever need to.
        merged_metadata = {"source": "autoops-agency", **payload.metadata}
        session = _stripe_lib.checkout.Session.create(
            payment_method_types=["card"],
            mode=payload.mode,
            line_items=[
                {
                    "price_data": {
                        "currency": payload.currency,
                        "product_data": {"name": payload.description},
                        "unit_amount": payload.amount_cents,
                    },
                    "quantity": 1,
                }
            ],
            customer_email=payload.customer_email,
            success_url=payload.success_url,
            cancel_url=payload.cancel_url,
            metadata=merged_metadata,
        )
        return CheckoutSessionOut(
            id=session.id,
            url=session.url or "",
            status=session.status,
            amount_total=session.amount_total,
            customer_email=getattr(getattr(session, "customer_details", None), "email", None),
        )

    def retrieve_session(self, session_id: str) -> CheckoutSessionOut:
        session = _stripe_lib.checkout.Session.retrieve(session_id)
        return CheckoutSessionOut(
            id=session.id,
            url=session.url or "",
            status=session.status,
            amount_total=session.amount_total,
            customer_email=getattr(getattr(session, "customer_details", None), "email", None),
        )