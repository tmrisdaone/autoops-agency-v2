"""
In-memory store singleton for the demo.
In production this would be Postgres/SQLite with proper isolation.
"""
from autoops.services.order_store import OrderStore

store = OrderStore()
