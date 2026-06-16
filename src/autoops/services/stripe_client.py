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
            metadata={"source": "autoops-agency"},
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
