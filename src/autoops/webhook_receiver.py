"""
Demo webhook receiver for the hackathon video.

Run (after ``pip install -e .``):

    uvicorn autoops.webhook_receiver:app --reload --port 8787

The ``src/`` prefix you see in the repo tree is the *src-layout install
convention* — once the package is installed, the importable name is
``autoops``, not ``src.autoops``.

The callback URL must be reachable from the public internet so Stripe can
deliver events to it. For local development, expose the port with ngrok:

    ngrok http 8787
"""
from __future__ import annotations

import logging
import os

import stripe
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from autoops.services.store import store

logger = logging.getLogger("autoops.webhook")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI()


@app.get("/")
async def health() -> JSONResponse:
    return JSONResponse({"ok": True, "service": "autoops-agency-webhook"})


@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request) -> JSONResponse:
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")

    # Signature verification: a bad signature is the caller's fault (or
    # someone probing us), so 400 is the right response. A bad payload
    # shape from Stripe also gets a 400. Anything else is on us: 500 so
    # Stripe retries.
    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig,
            os.getenv("STRIPE_WEBHOOK_SECRET", ""),
        )
    except stripe.SignatureVerificationError as exc:
        logger.warning("stripe webhook: bad signature: %s", exc)
        return JSONResponse({"error": "invalid signature"}, status_code=400)
    except (ValueError, stripe.StripeError) as exc:
        logger.exception("stripe webhook: invalid payload: %s", exc)
        return JSONResponse({"error": "invalid payload"}, status_code=400)
    except Exception as exc:  # noqa: BLE001
        logger.exception("stripe webhook: unexpected error: %s", exc)
        return JSONResponse({"error": "internal error"}, status_code=500)

    if event["type"] != "checkout.session.completed":
        # We only act on session.completed; ack everything else so Stripe
        # doesn't retry indefinitely.
        return JSONResponse({"ok": True, "ignored": event["type"]})

    session = event["data"]["object"]
    session_id = session.get("id", "<unknown>")
    order_id = session.get("metadata", {}).get("order_id")

    if not order_id:
        # Without an order_id we cannot correlate this payment to anything.
        # Ack so Stripe stops retrying, but log loudly — this usually means
        # the checkout session was created without ``metadata={"order_id": ...}``.
        logger.warning(
            "stripe webhook: completed session %s has no order_id in metadata; ignoring",
            session_id,
        )
        return JSONResponse({"ok": True, "ignored": "missing order_id"})

    order = store.get(order_id)
    if order is None:
        # Unknown order id: idempotent 200 — we'd rather not be an order-id
        # enumeration oracle, and Stripe shouldn't retry.
        logger.warning(
            "stripe webhook: session %s references unknown order %s; ignoring",
            session_id, order_id,
        )
        return JSONResponse({"ok": True, "ignored": "unknown order"})

    # Anti-spoofing: never trust a session's ``amount_total`` without
    # cross-checking against what we expected the customer to pay. If they
    # don't match, log and ignore — do NOT mark paid.
    amount_total = session.get("amount_total")
    if amount_total is None or amount_total != order.amount_cents:
        logger.warning(
            "stripe webhook: amount mismatch for order %s (session=%s): "
            "expected %s, got %s",
            order_id, session_id, order.amount_cents, amount_total,
        )
        return JSONResponse({"ok": True, "ignored": "amount mismatch"})

    paid = store.mark_paid(order_id)
    if paid is not None:
        logger.info(
            "order paid: %s (session=%s, amount=%s %s)",
            order_id, session_id, order.amount_cents, order.currency,
        )
    return JSONResponse({"ok": True})