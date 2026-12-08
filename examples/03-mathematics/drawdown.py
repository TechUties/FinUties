# finuties-example:
#   question: How far did a value fall from its running peak, and for how long?
#   routes: /api/v1/economics/eia-series
#   key: optional
#   level: intermediate
#   runtime: under 1 s
"""Drawdown: how far a value fell from its running peak.

    python examples/03-mathematics/drawdown.py            # synthetic path
    python examples/03-mathematics/drawdown.py --live     # daily Brent spot prices (EIA)

Route (only with --live): GET /api/v1/economics/eia-series?series_id=PET.RBRTE.D
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


def drawdowns(values: Sequence[float]) -> list[float]:
    """DD_t = V_t / max(V_0..V_t) - 1 (0 at a new high, negative below it)."""
    out, peak = [], float("-inf")
    for v in values:
        peak = max(peak, v)
        out.append(v / peak - 1)
    return out


@dataclass
class MaxDrawdown:
    depth: float           # most negative drawdown, e.g. -0.25 for -25%
    peak_index: int        # where the fall started
    trough_index: int      # lowest point
    recovery_index: int | None  # first index back at the old peak, None if not yet recovered


def max_drawdown(values: Sequence[float]) -> MaxDrawdown:
    if not values:
        raise ValueError("empty series")
    dd = drawdowns(values)
    trough = min(range(len(dd)), key=dd.__getitem__)
    peak = max(range(trough + 1), key=lambda i: values[i])
    recovery = next((i for i in range(trough, len(values)) if values[i] >= values[peak]), None)
    return MaxDrawdown(dd[trough], peak, trough, recovery)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--live"]:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
        from finuties_client import FinUtiesClient
        from series_data import BRENT, series_values
        rows = series_values(FinUtiesClient(), argv[1] if len(argv) > 1 else BRENT)
        labels, values = [d for d, _ in rows], [p for _, p in rows]
    else:
        values = [100, 110, 105, 120, 90, 95, 100, 125, 118]
        labels = [f"t{i}" for i in range(len(values))]
    m = max_drawdown(values)
    rec = labels[m.recovery_index] if m.recovery_index is not None else "not yet"
    print(f"max drawdown {m.depth:.2%}: peak {labels[m.peak_index]}, trough {labels[m.trough_index]}, recovered {rec}")
    print("A loss of x needs a gain of x / (1 - x) to recover:",
          ", ".join(f"-{x:.0%} -> +{x / (1 - x):.0%}" for x in (0.1, 0.25, 0.5)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except RuntimeError as err:  # FinUtiesError from the --live mode
        print(f"error: {err}")
        sys.exit(1)
