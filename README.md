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
autoops-agency-v2/
├── scripts/
│   └── create_demo_order.py      # generate a Stripe checkout session
├── src/autoops/
│   ├── services/
│   │   ├── stripe_client.py      # Stripe REST wrapper (test mode)
│   │   ├── order_store.py        # in-memory order ledger
│   │   ├── store.py              # app-wide singleton
│   │   └── infra_provisioner.py  # service-execution stubs (not wired to webhook yet)
│   └── webhook_receiver.py       # FastAPI Stripe webhook endpoint
├── tests/
│   └── test_stripe_client.py     # smoke test against live Stripe test mode
├── pyproject.toml
└── README.md
```

> **Package vs repo name:** the package on disk is `autoops-agency` (see
> `pyproject.toml`) and the GitHub repo is `autoops-agency-v2`. The mismatch
> is intentional — the `autoops-agency` name on PyPI is reserved by the v1
> release; v2 uses the `-v2` suffix at the repo level but keeps the original
> distribution name so existing tooling that imports `autoops.*` still works.

## Installation

```bash
git clone https://github.com/tmrisdaone/autoops-agency-v2.git
cd autoops-agency-v2

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
cp .env.example .env
```

## Configuration

Edit `.env`:

```bash
STRIPE_API_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_replace_me
WEBHOOK_BASE_URL=http://localhost:8787
```

> **Security note:** `.env` is gitignored. Use `.env.example` as a template
> and replace every placeholder (especially `STRIPE_WEBHOOK_SECRET`) before
> pointing Stripe at your endpoint.

## Usage

### Run tests

```bash
pytest -q
```

The smoke test creates a real Stripe Checkout session in test mode; it
skips automatically when `STRIPE_API_KEY` is unset.

### Start the webhook receiver

The project uses a `src/` layout, but once installed (`pip install -e .`),
the importable package name is `autoops` — **not** `src.autoops`:

```bash
uvicorn autoops.webhook_receiver:app --reload --port 8787
```

Health check:

```bash
curl http://127.0.0.1:8787/
# {"ok": true, "service": "autoops-agency-webhook"}
```

### Create a demo order

```bash
python scripts/create_demo_order.py http://localhost:8787
# order_id=ORD-20260619-012345-a1b2c3
# session_id=cs_test_...
# checkout_url=https://checkout.stripe.com/c/pay/cs_test_...
```

To pin a specific order id (useful for re-running the demo):

```bash
python scripts/create_demo_order.py http://localhost:8787 order_id=ORD-DEMO-1
```

The order id is stamped onto the Stripe Checkout session's metadata, which
is how the webhook correlates the incoming `checkout.session.completed`
event back to the right order in the in-memory store.

### Pay with a test card

Use Stripe test-mode card `4242 4242 4242 4242` at the checkout URL.

## Demo flow (hackathon video)

1. Hermes cron sees a pending order (or you run `create_demo_order.py`)
2. Agent calls `StripeClient.create_checkout_session(...)` with
   `metadata={"order_id": order.id}`
3. Agent sends the checkout link to the customer
4. Customer pays with a Stripe test card
5. Stripe sends `checkout.session.completed` to `/webhooks/stripe`
6. Webhook verifies the signature, looks up the order by `order_id` from
   metadata, checks `amount_total == order.amount_cents`, and marks the
   order paid
7. *(separate step, not wired up in this skeleton)* Provisioning via
   `infra_provisioner` would be triggered here — see its docstring

## Contributing

Pull requests welcome. For major changes, open an issue first.

## License

MIT — feel free to fork and remix.