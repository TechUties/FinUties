# finuties-example:
#   question: How do I line up markets across time zones and daylight saving time?
#   routes: none
#   key: none
#   level: intermediate
#   runtime: under 1 s
"""Time zones and daylight saving time (DST) when aligning series from different markets.

    python examples/03-mathematics/timezones_dst.py

Rule: store timestamps in UTC, convert with a real time-zone database (zoneinfo), and align
by trading DATE in each market's own zone. A fixed offset ("New York is UTC-5") is wrong for
most of the year, and the US and Europe change clocks on different Sundays. No key needed.
"""
from __future__ import annotations

import sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
FRANKFURT = ZoneInfo("Europe/Berlin")
UTC = timezone.utc


def local_to_utc(day: date, at: time, tz: ZoneInfo) -> datetime:
    """A local wall-clock time on `day` in `tz`, as an aware UTC datetime."""
    return datetime.combine(day, at, tzinfo=tz).astimezone(UTC)


def utc_to_local_date(ts: datetime, tz: ZoneInfo) -> date:
    """Which local calendar date a UTC timestamp falls on in `tz`."""
    if ts.tzinfo is None:
        raise ValueError("naive timestamp: attach UTC first")
    return ts.astimezone(tz).date()


def close_gap_hours(day: date) -> float:
    """Hours between the Frankfurt close (17:30) and the New York close (16:00) on `day`."""
    ny = local_to_utc(day, time(16, 0), NEW_YORK)
    fra = local_to_utc(day, time(17, 30), FRANKFURT)
    return (ny - fra).total_seconds() / 3600


def dst_mismatch_days(year: int) -> list[date]:
    """Days of `year` on which the New York - Frankfurt offset differs from its usual 6 hours."""
    out, d = [], date(year, 1, 1)
    while d.year == year:
        off = (datetime.combine(d, time(12), FRANKFURT).utcoffset() - datetime.combine(d, time(12), NEW_YORK).utcoffset())
        if off != timedelta(hours=6):
            out.append(d)
        d += timedelta(days=1)
    return out


def main() -> int:
    year = 2026
    for d in (date(year, 1, 15), date(year, 3, 16), date(year, 7, 15)):
        print(f"{d}: Frankfurt close {local_to_utc(d, time(17, 30), FRANKFURT):%H:%M} UTC, "
              f"New York close {local_to_utc(d, time(16, 0), NEW_YORK):%H:%M} UTC, gap {close_gap_hours(d):.1f} h")
    gaps = dst_mismatch_days(year)
    spans = []
    for d in gaps:
        if spans and (d - spans[-1][1]).days == 1:
            spans[-1][1] = d
        else:
            spans.append([d, d])
    print("Days in", year, "when the offset is 5 h instead of 6 h:",
          "; ".join(f"{a} .. {b}" for a, b in spans))
    late = datetime(year, 3, 16, 23, 30, tzinfo=UTC)
    print(f"A UTC timestamp {late:%Y-%m-%d %H:%M} is {utc_to_local_date(late, FRANKFURT)} in Frankfurt "
          f"but {utc_to_local_date(late, NEW_YORK)} in New York: align by each market's own date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
