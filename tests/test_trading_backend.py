import ast
import math
from pathlib import Path

import pytest

import run_toy_loop
from paper_trading import (AuditLog, InvalidTransition, Order, OrderStatus, OrderType, PaperBroker, Side,
                           read_audit)
from paper_trading import broker as broker_module

BACKEND = Path(__file__).resolve().parents[1] / "examples" / "04-trading-backend"


def test_state_machine_allows_only_valid_transitions():
    o = Order("XYZ", Side.BUY, 1)
    o.transition(OrderStatus.ACCEPTED, "t1")
    o.transition(OrderStatus.FILLED, "t2")
    assert o.is_final and [h[1] for h in o.history] == ["accepted", "filled"]
    with pytest.raises(InvalidTransition):
        o.transition(OrderStatus.CANCELLED, "t3")
    with pytest.raises(InvalidTransition):
        Order("XYZ", Side.BUY, 1).transition(OrderStatus.FILLED, "t1")


def test_order_validation():
    with pytest.raises(ValueError):
        Order("XYZ", Side.BUY, 1, OrderType.LIMIT)
    with pytest.raises(ValueError):
        Order("XYZ", Side.BUY, 1, OrderType.MARKET, limit_price=10)


def test_market_buy_fills_on_next_price_with_slippage_and_fee():
    b = PaperBroker(10_000, fee_bps=10, fee_per_order=1, slippage_bps=5)
    o = b.submit(Order("XYZ", Side.BUY, 10), "d1")
    assert o.status is OrderStatus.ACCEPTED and not b.fills
    fills = b.on_price("XYZ", 100.0, "d2")
    price = 100 * (1 + 5 / 10_000)
    fee = price * 10 * 10 / 10_000 + 1
    assert fills[0].price == pytest.approx(price) and fills[0].fee == pytest.approx(fee)
    assert b.cash == pytest.approx(10_000 - price * 10 - fee)
    assert b.positions["XYZ"] == 10 and o.status is OrderStatus.FILLED


def test_sell_receives_less_and_closes_position():
    b = PaperBroker(10_000, fee_bps=0, slippage_bps=10)
    b.submit(Order("XYZ", Side.BUY, 5), "d1")
    b.on_price("XYZ", 100.0, "d2")
    b.submit(Order("XYZ", Side.SELL, 5), "d2")
    sell = b.on_price("XYZ", 100.0, "d3")[0]
    assert sell.price == pytest.approx(99.9)
    assert b.positions["XYZ"] == 0


def test_limit_orders_wait_for_their_price():
    b = PaperBroker(10_000, slippage_bps=50)
    b.submit(Order("XYZ", Side.BUY, 1, OrderType.LIMIT, limit_price=95), "d1")
    assert b.on_price("XYZ", 100, "d2") == []
    fill = b.on_price("XYZ", 94, "d3")[0]
    assert fill.price == 95


def test_rejections_and_cancel():
    b = PaperBroker(100)
    assert b.submit(Order("XYZ", Side.SELL, 1), "d1").status is OrderStatus.REJECTED
    assert b.submit(Order("XYZ", Side.BUY, 0), "d1").status is OrderStatus.REJECTED
    big = b.submit(Order("XYZ", Side.BUY, 10), "d1")
    b.on_price("XYZ", 50, "d2")
    assert big.status is OrderStatus.CANCELLED and b.cash == 100
    o = b.submit(Order("XYZ", Side.BUY, 1, OrderType.LIMIT, limit_price=1), "d3")
    b.cancel(o.id, "d3")
    assert o.status is OrderStatus.CANCELLED and not b.open_orders()


def test_audit_log_is_jsonl_and_complete(tmp_path):
    path = tmp_path / "audit.jsonl"
    b = PaperBroker(1_000, audit=AuditLog(path))
    b.submit(Order("XYZ", Side.BUY, 1), "d1")
    b.on_price("XYZ", 10, "d2")
    events = read_audit(path)
    assert [e["event"] for e in events] == ["order_submitted", "order_accepted", "order_filled"]
    assert [e["seq"] for e in events] == [1, 2, 3]


def test_toy_loop_is_deterministic_and_uses_fixed_quantity():
    prices = run_toy_loop.synthetic_prices()
    b1 = run_toy_loop.run(prices, "TOY", AuditLog(None))
    b2 = run_toy_loop.run(prices, "TOY", AuditLog(None))
    assert [f.price for f in b1.fills] == [f.price for f in b2.fills]
    assert b1.fills and {f.quantity for f in b1.fills} == {run_toy_loop.EXAMPLE_QUANTITY}
    by_day = dict(prices)
    for fill in b1.fills:  # filled on a later day than the order was made, never the same day
        order = b1.orders[fill.order_id]
        assert order.history[0][0] != fill.at
        assert math.isclose(fill.price / by_day[fill.at], 1 + (5 if fill.side is Side.BUY else -5) / 10_000)


def test_no_live_broker_paths():
    assert broker_module.LIVE_TRADING is False
    banned = {"MetaTrader5", "ib_insync", "ibapi", "alpaca", "alpaca_trade_api", "ccxt", "oandapyV20",
              "requests", "urllib", "http", "socket", "websocket", "websockets"}
    for path in (BACKEND / "paper_trading").glob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [(node.module or "").split(".")[0]]
            else:
                continue
            assert not banned.intersection(names), f"{path.name} imports {names}"
