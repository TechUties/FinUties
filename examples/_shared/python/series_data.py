"""One daily or monthly series as a sorted list of (date, value).

Default route: GET /api/v1/economics/eia-series?series_id=<ID>&limit=<N>
(EIA daily spot prices, for example PET.RBRTE.D for Brent and PET.RWTC.D for WTI, in USD per barrel).
Any `*-series` route of the free data set has the same row shape (series_id, period, value).
"""
from __future__ import annotations

from finuties_client import FinUtiesClient

EIA_PATH = "/api/v1/economics/eia-series"
BRENT = "PET.RBRTE.D"
WTI = "PET.RWTC.D"


def series_values(client: FinUtiesClient, series_id: str, *, path: str = EIA_PATH,
                  limit: int = 500) -> list[tuple[str, float]]:
    """Return [(YYYY-MM-DD, value), ...] oldest first, one row per period, positive values only."""
    payload = client.get(path, {"series_id": series_id, "limit": limit})
    by_day: dict[str, float] = {}
    for row in client.rows(payload):
        if str(row.get("series_id", series_id)) != series_id:
            continue
        day = str(row.get("period") or row.get("date") or "")[:10]
        try:
            value = float(row.get("value"))
        except (TypeError, ValueError):
            continue
        if day and value > 0:
            by_day[day] = value
    return sorted(by_day.items())
