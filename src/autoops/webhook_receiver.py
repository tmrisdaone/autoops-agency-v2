"""
Demo webhook receiver for the hackathon video.

Run:
  uvicorn src.autoops.webhook_receiver:app --reload --port 8787

Callback must be reachable from the internet.
Use ngrok in the video:
  ngrok http 8787
"""
from __future__ import annotations

import os

import stripe
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from autoops.services.store import store

app = FastAPI()


@app.get("/")
async def health() -> JSONResponse:
    return JSONResponse({"ok": True, "service": "autoops-agency-webhook"})


@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request) -> JSONResponse:
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    event = stripe.Webhook.construct_event(
        payload,
        sig,
        os.getenv("STRIPE_WEBHOOK_SECRET", ""),
    )
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order_id = session.get("metadata", {}).get("order_id")
        if order_id:
            order = store.mark_paid(order_id)
            if order:
                print(f"[webhook] order paid: {order_id}")
    return JSONResponse({"ok": True})
