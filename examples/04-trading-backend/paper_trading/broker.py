"""PaperBroker: a simulator that fills orders against prices you feed it. Paper only.

Stated assumptions (change them and see what happens; they are examples, not market facts):

- Orders are accepted when submitted and filled on the NEXT price you pass to `on_price`,
  never on the price that existed when the order was made (no look-ahead).
- Market orders fill at that price plus slippage: buyers pay `slippage_bps` more,
  sellers receive `slippage_bps` less. Default 5 bps (0.05%).
- Limit orders fill only when the price reaches the limit, at the limit price, without slippage.
- Fees: `fee_bps` of the traded value (default 10 bps = 0.10%) plus `fee_per_order`
  (default 0), charged in cash on every fill.
- Whole orders fill at once; there is no order book, no partial fills and no market impact.
- No borrowing and no short selling: a buy needs enough cash, a sell needs the position.
  These are accounting checks of the simulator, not risk advice.
"""
from __future__ import annotations

from dataclasses import dataclass

from .audit import AuditLog
from .orders import Order, OrderStatus, OrderType, Side

LIVE_TRADING = False  # This package never connects to a broker. There is no switch to change that.


@dataclass(frozen=True)
class Fill:
    order_id: str
    symbol: str
    side: Side
    quantity: float
    price: float
    fee: float
    at: str


class PaperBroker:
    def __init__(self, cash: float, *, fee_bps: float = 10.0, fee_per_order: float = 0.0,
                 slippage_bps: float = 5.0, audit: AuditLog | None = None) -> None:
        if cash < 0 or fee_bps < 0 or fee_per_order < 0 or slippage_bps < 0:
            raise ValueError("cash, fees and slippage must not be negative")
        self.cash = float(cash)
        self.fee_bps, self.fee_per_order, self.slippage_bps = fee_bps, fee_per_order, slippage_bps
        self.positions: dict[str, float] = {}
        self.orders: dict[str, Order] = {}
        self.fills: list[Fill] = []
        self.audit = audit or AuditLog(None)

    # -- orders ---------------------------------------------------------------------------
    def submit(self, order: Order, at: str) -> Order:
        self.orders[order.id] = order
        self.audit.write("order_submitted", at, order_id=order.id, symbol=order.symbol, side=order.side.value,
                         quantity=order.quantity, type=order.type.value, limit_price=order.limit_price)
        if order.quantity <= 0:
            return self._reject(order, at, "quantity must be positive")
        if order.side is Side.SELL and self.positions.get(order.symbol, 0.0) < order.quantity:
            return self._reject(order, at, "not enough position to sell (no short selling in the simulator)")
        order.transition(OrderStatus.ACCEPTED, at)
        self.audit.write("order_accepted", at, order_id=order.id)
        return order

    def cancel(self, order_id: str, at: str) -> Order:
        order = self.orders[order_id]
        order.transition(OrderStatus.CANCELLED, at, "cancelled by user")
        self.audit.write("order_cancelled", at, order_id=order_id)
        return order

    def open_orders(self) -> list[Order]:
        return [o for o in self.orders.values() if not o.is_final]

    # -- prices ---------------------------------------------------------------------------
    def on_price(self, symbol: str, price: float, at: str) -> list[Fill]:
        """Feed the next price of `symbol`; open orders for it may fill now."""
        if price <= 0:
            raise ValueError("price must be positive")
        fills = []
        for order in self.open_orders():
            if order.symbol != symbol:
                continue
            fill_price = self._fill_price(order, price)
            if fill_price is None:
                continue
            value = fill_price * order.quantity
            fee = value * self.fee_bps / 10_000 + self.fee_per_order
            if order.side is Side.BUY and value + fee > self.cash:
                self._reject_open(order, at, "not enough cash at fill time")
                continue
            self._apply(order, fill_price, fee, at)
            fills.append(self.fills[-1])
        return fills

    def equity(self, prices: dict[str, float]) -> float:
        """Cash plus positions valued at the given prices."""
        return self.cash + sum(q * prices[s] for s, q in self.positions.items() if q)

    # -- internals ------------------------------------------------------------------------
    def _fill_price(self, order: Order, price: float) -> float | None:
        if order.type is OrderType.MARKET:
            slip = price * self.slippage_bps / 10_000
            return price + slip if order.side is Side.BUY else price - slip
        assert order.limit_price is not None
        if order.side is Side.BUY and price <= order.limit_price:
            return order.limit_price
        if order.side is Side.SELL and price >= order.limit_price:
            return order.limit_price
        return None

    def _apply(self, order: Order, price: float, fee: float, at: str) -> None:
        sign = 1 if order.side is Side.BUY else -1
        self.cash -= sign * price * order.quantity + fee
        self.positions[order.symbol] = self.positions.get(order.symbol, 0.0) + sign * order.quantity
        order.filled_quantity, order.average_fill_price = order.quantity, price
        order.transition(OrderStatus.FILLED, at)
        fill = Fill(order.id, order.symbol, order.side, order.quantity, price, fee, at)
        self.fills.append(fill)
        self.audit.write("order_filled", at, order_id=order.id, price=round(price, 6),
                         quantity=order.quantity, fee=round(fee, 6), cash_after=round(self.cash, 6))

    def _reject(self, order: Order, at: str, reason: str) -> Order:
        order.transition(OrderStatus.REJECTED, at, reason)
        self.audit.write("order_rejected", at, order_id=order.id, reason=reason)
        return order

    def _reject_open(self, order: Order, at: str, reason: str) -> None:
        order.transition(OrderStatus.CANCELLED, at, reason)
        self.audit.write("order_cancelled", at, order_id=order.id, reason=reason)
