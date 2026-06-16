"""
Minimal pipeline stubs representing service work.
These would normally touch SDLC, infrastructure, or content generation.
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
