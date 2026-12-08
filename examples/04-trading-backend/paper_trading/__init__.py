"""A small, paper-only trading backend for learning.

There is no broker connection in this package and none can be configured: orders only ever
reach the built-in PaperBroker simulator.
"""
from .audit import AuditLog, read_audit
from .broker import Fill, PaperBroker
from .orders import InvalidTransition, Order, OrderStatus, OrderType, Side

__all__ = ["AuditLog", "read_audit", "Fill", "PaperBroker", "InvalidTransition", "Order",
           "OrderStatus", "OrderType", "Side"]
