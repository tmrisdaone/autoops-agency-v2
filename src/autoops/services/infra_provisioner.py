"""
Minimal pipeline stubs representing service work.

These would normally touch SDLC, infrastructure, or content generation.

NOTE: as of this revision, ``webhook_receiver`` marks an order ``paid`` and
returns — it does NOT call into these classes. The provisioning step is the
"next thing" in the README's demo flow, but it is intentionally left as a
separate, manual (or cron-driven) step in this skeleton. Wire it into the
webhook (or a cron poll on ``store.list_pending()`` followed by
``mark_paid`` -> ``provision()``) when you're ready to close the loop.
"""
from __future__ import annotations


class SocialPostPackService:
    def run(self, order_id: str) -> dict:
        return {
            "order_id": order_id,
            "service": "social_post_pack",
            "delivered": [
                {
                    "platform": "instagram",
                    "captions": 5,
                    "hashtags": 25,
                },
                {
                    "platform": "x",
                    "threads": 3,
                },
            ],
        }


class DataReportService:
    def run(self, order_id: str) -> dict:
        return {
            "order_id": order_id,
            "service": "data_report",
            "delivered": [
                {"format": "pdf", "pages": 14},
                {"format": "csv", "rows": 4200},
            ],
        }