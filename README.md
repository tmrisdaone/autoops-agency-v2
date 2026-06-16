# AutoOps Agency

Autonomous micro-business agent built for the Hermes Business Hackathon.

## Stack
- Hermes Agent = brain + cron + memory
- Stripe MCP = payments, checkout, invoices
- NemoClaw = sandbox + audit trail + policy enforcement
- Nemotron 3 Ultra = inference/agentic reasoning (NVIDIA)
- FastAPI demo webhook receiver + service layer

## Project layout
```
autoops-agency/
  src/autoops/
    services/
      stripe_client.py   # thin test-mode checkout tooling
      order_store.py      # local order + revenue ledger
      infra_provisioner.py
    receipts/
      invoice_renderer.py
      report_builder.py
  scripts/
    webhook_receiver.py
    seed_demo_order.py
    test_payment_flow.py
  tests/
```

## Demo flow
1. Hermes cron checks pending orders.
2. Agent calls `stripe_service.create_checkout_session(...)` to build a Stripe Checkout/Link URL.
3. Agent issues an invoice for the service and sends the link to the "customer".
4. Customer pays in Stripe test mode (`4242 4242 4242 4242`).
5. Stripe sends `checkout.session.completed` to the webhook receiver.
6. Agent provisions the work, logs the transaction, and renders a customer receipt.

## Setup
```bash
pip install -e .
cp .env.example .env
uvicorn src.autoops.webhook_receiver:app --reload
```

## Run tests
```bash
pytest -q
```
