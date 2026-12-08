"""Order model and order state machine.

    NEW ──accept──> ACCEPTED ──fill──> FILLED
     │                 │  └─partial─> PARTIALLY_FILLED ──fill──> FILLED
     │                 │                     └──cancel──> CANCELLED
     │                 └──cancel──> CANCELLED
     └──reject──> REJECTED

FILLED, CANCELLED and REJECTED are final. Every change is recorded in `order.history`.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum


class Side(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"


class OrderStatus(str, Enum):
    NEW = "new"
    ACCEPTED = "accepted"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


TRANSITIONS: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.NEW: frozenset({OrderStatus.ACCEPTED, OrderStatus.REJECTED}),
    OrderStatus.ACCEPTED: frozenset({OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED, OrderStatus.CANCELLED}),
    OrderStatus.PARTIALLY_FILLED: frozenset({OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED, OrderStatus.CANCELLED}),
    OrderStatus.FILLED: frozenset(),
    OrderStatus.CANCELLED: frozenset(),
    OrderStatus.REJECTED: frozenset(),
}
FINAL = frozenset(s for s, nxt in TRANSITIONS.items() if not nxt)


class InvalidTransition(ValueError):
    pass


_ids = itertools.count(1)


@dataclass
class Order:
    symbol: str
    side: Side
    quantity: float
    type: OrderType = OrderType.MARKET
    limit_price: float | None = None
    id: str = field(default_factory=lambda: f"ord-{next(_ids):06d}")
    status: OrderStatus = OrderStatus.NEW
    filled_quantity: float = 0.0
    average_fill_price: float | None = None
    history: list[tuple[str, str, str]] = field(default_factory=list)  # (time, status, reason)

    def __post_init__(self) -> None:
        if self.type is OrderType.LIMIT and (self.limit_price is None or self.limit_price <= 0):
            raise ValueError("a limit order needs a positive limit_price")
        if self.type is OrderType.MARKET and self.limit_price is not None:
            raise ValueError("a market order has no limit_price")

    @property
    def is_final(self) -> bool:
        return self.status in FINAL

    def transition(self, new: OrderStatus, at: str, reason: str = "") -> None:
        if new not in TRANSITIONS[self.status]:
            raise InvalidTransition(f"{self.id}: {self.status.value} -> {new.value} is not allowed")
        self.status = new
        self.history.append((at, new.value, reason))
