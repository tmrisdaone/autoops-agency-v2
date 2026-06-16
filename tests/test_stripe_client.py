"""Minimal smoke test for the payment flow skeleton."""

from __future__ import annotations

import os

import stripe
import pytest

from autoops.services.stripe_client import StripeClient, CheckoutSessionIn


@pytest.fixture()
def client() -> StripeClient:
    key = os.getenv("STRIPE_API_KEY", "")
    if not key:
        pytest.skip("STRIPE_API_KEY not set")
    return StripeClient()


def test_create_checkout_session(client: StripeClient) -> None:
    payload = CheckoutSessionIn(
        amount_cents=500,
        currency="usd",
        description="hackathon smoke test",
        success_url="http://localhost:8787/?status=success",
        cancel_url="http://localhost:8787/?status=cancel",
    )
    result = client.create_checkout_session(payload)
    assert result.url.startswith("https://")
    assert result.status in {"open", "complete"}
