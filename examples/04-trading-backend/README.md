# 04 · Trading backend (paper only)

**Goal:** see the moving parts of a trading backend in small, readable Python: how an order is modelled, which states it can go through, how a simulator fills it with fees and slippage, how a loop turns a rule into orders, and how every step is logged.

**This is paper trading only.** There is no broker connection in this code and no setting that adds one. Orders only reach the built-in `PaperBroker` simulator with paper money.

**What you learn**

- an order model (`Order`: symbol, side, quantity, market or limit) and an order state machine (`new → accepted → filled`, `cancelled`, `rejected`) that refuses impossible transitions;
- a paper broker simulator with stated assumptions: fills on the next price (no look-ahead), slippage of 5 bps on market orders, fees of 10 bps of traded value, no partial fills, no borrowing, no short positions;
- a minimal loop that turns a **toy example, not a strategy** (20/50-day moving-average crossover) into paper orders of a **fixed example quantity of 10**;
- an append-only audit log in JSON Lines: one line per order event.

| File | What it is |
| --- | --- |
| `paper_trading/orders.py` | Order model and state machine |
| `paper_trading/broker.py` | `PaperBroker` simulator and its assumptions |
| `paper_trading/audit.py` | JSON Lines audit log |
| `run_toy_loop.py` | The loop with the toy rule |

This example is paper only. Every order uses one fixed example quantity; the loop never works out how much to trade. There are no risk limits or stop rules, no backtest statistics and no connection to a real or demo broker account.

**Route:** none. The loop runs on synthetic prices only. **Key:** none.

**Run**

```bash
python examples/04-trading-backend/run_toy_loop.py
head paper_audit.jsonl
```

Offline tests: `python -m pytest tests/test_trading_backend.py`.

Educational example. FinUties is not a broker and does not give investment advice.
