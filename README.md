# AutoOps Agency

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Stripe](https://img.shields.io/badge/Stripe-Test%20Mode-635BFF.svg)](https://stripe.com)
[![Hackathon](https://img.shields.io/badge/Hackathon-Hermes%20Business-green.svg)](https://nousresearch.com)

Autonomous micro-business agent built for the [Hermes Business Hackathon](https://form.typeform.com/to/hpEifIK4).

## Architecture

![AutoOps Agency Architecture](assets/autoops-architecture.png)

## What it does

AutoOps Agency is a fully autonomous business loop:

1. **Receives orders** via Hermes cron / manual triggers
2. **Gets paid** through Stripe Checkout or direct PaymentIntents
3. **Pays its own costs** programmatically (no human in the loop)
4. **Delivers the work** and generates a customer receipt

In short: an agent that earns, spends, and operates — end to end.

## Tech stack

| Layer | Technology |
|-------|------------|
| Brain & orchestration | **Hermes Agent** – cron, memory, messaging |
| Payments | **Stripe MCP** – checkout, invoices, PaymentIntents |
| Sandbox / audit | **NemoClaw** – policy enforcement + traces |
| Inference | **Nemotron 3 Ultra** – agentic reasoning (NVIDIA) |
| API layer | **FastAPI** – webhook receiver + service layer |

## Project structure

```
autoops-agency/
├── scripts/
│   └── create_demo_order.py      # generate a Stripe checkout session
├── src/autoops/
│   ├── services/
│   │   ├── stripe_client.py      # Stripe REST wrapper (test mode)
│   │   ├── order_store.py        # in-memory order ledger
│   │   ├── store.py              # app-wide singleton
│   │   └── infra_provisioner.py  # service execution stubs
│   ├── receipts/
│   │   ├── invoice_renderer.py
│   │   └── report_builder.py
│   └── webhook_receiver.py       # FastAPI Stripe webhook endpoint
├── tests/
│   └── test_stripe_client.py     # smoke test against live Stripe test mode
├── pyproject.toml
└── README.md
```

## Installation

```bash
git clone https://github.com/tmrisdaone/autoops-agency-v2.git
cd autoops-agency-v2

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -e .
cp .env.example .env
```

## Configuration

Edit `.env`:

```bash
STRIPE_API_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=
WEBHOOK_BASE_URL=http://localhost:8787
```

> **Security note:** `.env` is gitignored. Use `.env.example` as a template.

## Usage

### Run tests

```bash
pytest -q
```

Smoke test creates a real Stripe Checkout session in test mode.

### Start the webhook receiver

```bash
uvicorn src.autoops.webhook_receiver:app --reload --port 8787
```

Health check:

```bash
curl http://127.0.0.1:8787/
# {"ok": true, "service": "autoops-agency-webhook"}
```

### Create a demo order

```bash
python scripts/create_demo_order.py http://localhost:8787
# session_id=cs_test_...
# checkout_url=https://checkout.stripe.com/c/pay/cs_test_...
```

### Pay with a test card

Use Stripe test-mode card `4242 4242 4242 4242` at the checkout URL.

## Demo flow (hackathon video)

1. Hermes cron sees a pending order
2. Agent calls `StripeClient.create_checkout_session(...)`
3. Agent sends the checkout link to the customer
4. Customer pays with a Stripe test card
5. Stripe sends `checkout.session.completed` webhook
6. Agent marks order paid, provisions the job, and delivers output

## Contributing

Pull requests welcome. For major changes, open an issue first.

## License

MIT — feel free to fork and remix.

## Links

- **Repository:** https://github.com/tmrisdaone/autoops-agency-v2
- **Hackathon form:** https://form.typeform.com/to/hpEifIK4
- **Deadline:** EOD Tuesday, June 30
