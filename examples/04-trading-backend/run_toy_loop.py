# finuties-example:
#   question: How do orders, a state machine, paper fills and an audit log fit together?
#   routes: none
#   key: none
#   level: advanced
#   runtime: under 1 s
"""A minimal paper-trading loop. Toy example, not a strategy.

    python examples/04-trading-backend/run_toy_loop.py              # synthetic prices, no key

The toy rule: when the 20-day average crosses above the 50-day average and the paper account
holds nothing, it opens a paper position of a fixed example quantity; when the average crosses
back below, it closes that position. The point is the plumbing (rule -> order -> state machine
-> simulated fill -> audit log), not the rule. The rule has no edge that we know of, and the
loop prints no performance figures on purpose. It runs on synthetic prices only.

Orders made on day t are filled on day t+1's price by the paper simulator (no look-ahead).

Route: none (synthetic prices, no key, no network).
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_trading import AuditLog, Order, PaperBroker, Side  # noqa: E402

FAST, SLOW = 20, 50          # textbook moving-average lengths, not tuned
EXAMPLE_QUANTITY = 10        # fixed, stated example quantity; no sizing logic
STARTING_CASH = 100_000.0    # paper money


def sma(values: list[float], n: int) -> float | None:
    return None if len(values) < n else sum(values[-n:]) / n


def synthetic_prices(days: int = 400, seed: int = 3) -> list[tuple[str, float]]:
    rng, price, out = random.Random(seed), 100.0, []
    for i in range(days):
        price *= math.exp(rng.gauss(0.0002, 0.01))
        out.append((f"day-{i + 1:03d}", round(price, 4)))
    return out


def run(prices: list[tuple[str, float]], symbol: str, audit: AuditLog) -> PaperBroker:
    broker = PaperBroker(STARTING_CASH, audit=audit)
    history: list[float] = []
    prev_diff: float | None = None
    for day, price in prices:
        broker.on_price(symbol, price, day)        # fill yesterday's orders at today's price
        history.append(price)
        fast, slow = sma(history, FAST), sma(history, SLOW)
        if fast is None or slow is None:
            continue
        diff = fast - slow
        holding = broker.positions.get(symbol, 0.0)
        if prev_diff is not None and not broker.open_orders():
            if prev_diff <= 0 < diff and holding == 0:
                broker.submit(Order(symbol, Side.BUY, EXAMPLE_QUANTITY), day)
            elif prev_diff >= 0 > diff and holding > 0:
                broker.submit(Order(symbol, Side.SELL, holding), day)
        prev_diff = diff
    return broker


def main(argv: list[str]) -> int:
    symbol = "TOY"
    if argv:
        print("This loop runs on synthetic prices only; it takes no arguments.")
        return 2
    prices = synthetic_prices()
    log_path = Path("paper_audit.jsonl")
    log_path.unlink(missing_ok=True)
    broker = run(prices, symbol, AuditLog(log_path))
    print("Toy example, not a strategy. Paper simulator only.")
    print(f"prices: {len(prices)}  orders: {len(broker.orders)}  fills: {len(broker.fills)}  "
          f"fees paid: {sum(f.fee for f in broker.fills):.2f}  open position: {broker.positions.get(symbol, 0.0):g} {symbol}")
    print(f"audit log: {log_path.resolve()} ({len(broker.audit.events)} events)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
