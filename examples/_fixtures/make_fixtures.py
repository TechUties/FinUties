"""Write the SYNTHETIC fixtures in this folder (deterministic, standard library only).

    python examples/_fixtures/make_fixtures.py

FINUTIES_MODE=fixtures makes the shared clients answer from these files instead of the API,
so every notebook and script runs offline (CI does exactly that). The files copy the field
names and nesting of real responses; every number, date and name in them is generated here.
They are not real data, and every file says so with "synthetic": true. No FINUTIES_API_KEY is
needed to write or to replay them.
"""
from __future__ import annotations

import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
END = date(2026, 11, 27)            # last generated day; fixed so the files do not change on rerun
NOTE = "Synthetic fixture for offline runs (FINUTIES_MODE=fixtures). Generated numbers, not real data."


def write(name: str, responses: list[dict]) -> None:
    """One file per API path. Rows of long lists go one per line to keep diffs readable."""
    doc = {"synthetic": True, "about": NOTE, "responses": responses}
    rows: dict[str, str] = {}

    def mark(obj):
        if isinstance(obj, dict):
            return {k: mark(v) for k, v in obj.items()}
        if isinstance(obj, list):
            if len(obj) > 6 and all(isinstance(x, dict) for x in obj):
                out = []
                for x in obj:
                    token = f"@@row{len(rows)}@@"
                    rows[token] = json.dumps(x, ensure_ascii=False, separators=(", ", ": "))
                    out.append(token)
                return out
            return [mark(x) for x in obj]
        return obj

    text = json.dumps(mark(doc), indent=1, ensure_ascii=False)
    for token, row in rows.items():
        text = text.replace(f'"{token}"', row)
    (HERE / name).write_text(text + "\n", encoding="utf-8")


def ok(body, match=None, headers=None) -> dict:
    out = {"status": 200, "body": body}
    if match:
        out["match"] = match
    if headers:
        out["headers"] = headers
    return out


def listing(domain: str, resource: str, items: list[dict]) -> dict:
    """The list envelope of the raw data routes; total/limit/offset are set at replay time."""
    return {"domain": domain, "resource": resource, "total": len(items), "limit": len(items), "offset": 0,
            "items": items, "cached": False, "synthetic": True}


RATE = {"X-RateLimit-Limit": "180", "X-RateLimit-Remaining": "179"}


def business_days(n: int) -> list[date]:
    out, d = [], END
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d -= timedelta(days=1)
    return out[::-1]


def months(start: date, end: date) -> list[date]:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append(date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


# -- raw data routes (need a key live) -------------------------------------------------------

def cftc() -> None:
    # Contract counts stay below 100,000 (five digits): synthetic numbers, kept small on purpose.
    rng = random.Random(11)
    items = []
    for contract, weeks, base in (("WHEAT-SRW - CHICAGO BOARD OF TRADE", 160, 2_000),
                                  ("WHEAT-HRW - CHICAGO BOARD OF TRADE", 90, 500)):
        net, day = base, END - timedelta(days=(END.weekday() - 1) % 7)   # last Tuesday
        rows = []
        for _ in range(weeks):
            net = base + 0.9 * (net - base) + rng.gauss(0, 900)
            long_ = int(11_000 + rng.gauss(0, 600) + max(net, 0))
            short = int(long_ - net)
            rows.append({"commodity_name": "WHEAT", "contract_market_name": contract,
                         "report_date_as_yyyy_mm_dd": day.isoformat(),
                         "open_interest_all": long_ + short + int(rng.uniform(15_000, 20_000)),
                         "noncomm_positions_long_all": long_, "noncomm_positions_short_all": short})
            day -= timedelta(days=7)
        items += rows
    items.sort(key=lambda r: r["report_date_as_yyyy_mm_dd"], reverse=True)
    write("api_v1_cftc_legacy_futures_facts.json",
          [ok(listing("cftc", "legacy_futures-facts", items), headers=RATE)])


def series_rows(series_id: str, points: list[tuple[date, float]], unit, frequency: str, title: str) -> list[dict]:
    return [{"series_id": series_id, "period": d.isoformat(), "value": round(v, 3), "unit": unit,
             "frequency": frequency, "title": title} for d, v in reversed(points)]


def bls() -> None:
    rng = random.Random(12)
    responses = []
    for series_id, title in (("CUSR0000SA0", "Consumer price index, all items (synthetic)"),
                             ("CUUR0000SA0", "Consumer price index, all items, not seasonally adjusted (synthetic)")):
        level, pts = 240.0, []
        for d in months(date(2016, 1, 1), date(2026, 10, 1)):
            level *= 1 + 0.0022 + rng.gauss(0, 0.0018)
            pts.append((d, level))
        responses.append(ok(listing("economics", "bls-series", series_rows(series_id, pts, None, "monthly", title)),
                            match={"series_id": series_id}, headers=RATE))
    write("api_v1_economics_bls_series.json", responses)


def eia() -> None:
    rng = random.Random(13)
    days = business_days(520)
    a, b, pa, pb = 82.0, 78.0, [], []
    for d in days:
        common = rng.gauss(0, 0.018)
        a *= math.exp(common + rng.gauss(0, 0.006))
        b *= math.exp(common + rng.gauss(0, 0.007))
        pa.append((d, a))
        pb.append((d, b))
    responses = [
        ok(listing("economics", "eia-series", series_rows("PET.RBRTE.D", pa, "USD per barrel", "daily",
                                                          "Brent spot price (synthetic)")),
           match={"series_id": "PET.RBRTE.D"}, headers=RATE),
        ok(listing("economics", "eia-series", series_rows("PET.RWTC.D", pb, "USD per barrel", "daily",
                                                          "WTI spot price (synthetic)")),
           match={"series_id": "PET.RWTC.D"}, headers=RATE),
    ]
    write("api_v1_economics_eia_series.json", responses)


def treasury() -> None:
    rng = random.Random(14)
    items = []
    for series_id, level in (("treasury_avg_interest_rates_Treasury_Notes", 2.9),
                             ("treasury_avg_interest_rates_Treasury_Bills", 4.1)):
        pts = []
        for d in months(date(2024, 11, 1), date(2026, 10, 1)):
            level = max(0.1, level + rng.gauss(0, 0.06))
            pts.append((d, level))
        items += series_rows(series_id, pts, "percent", "monthly", "Average interest rate (synthetic)")
    items.sort(key=lambda r: r["period"], reverse=True)
    write("api_v1_rates_treasury_yield_series.json", [ok(listing("rates", "treasury-yield-series", items), headers=RATE)])


def holdings() -> None:
    rng = random.Random(15)
    sectors = ["Technology", "Health Care", "Financials", "Industrials", "Energy", "Consumer Staples"]
    rows = []
    for i in range(30):
        letter = chr(ord("A") + i % 26) + ("" if i < 26 else str(i // 26))
        rows.append({"stock_symbol": f"SYN{letter}", "company_name": f"Synthetic Company {letter}",
                     "sector": sectors[i % len(sectors)],
                     "total_value": round(4e11 * math.exp(-i / 9) * rng.uniform(0.85, 1.15), -6),
                     "investor_count": int(3_500 * math.exp(-i / 14) * rng.uniform(0.8, 1.2))})
    rows.sort(key=lambda r: r["total_value"], reverse=True)
    write("api_v1_holdings_top_companies.json", [ok(rows, headers=RATE)])


def auth_me() -> None:
    write("api_v1_auth_me.json", [ok({"id": "synthetic-user", "username": "example", "role": "user",
                                      "synthetic": True}, headers=RATE)])


def typo_404() -> None:
    write("api_v1_cftc_no_such_resource.json", [{"status": 404, "body": {"detail": "Not Found"}}])


# -- routes without a key ----------------------------------------------------------------------

def keyless() -> None:
    write("root.json", [ok({
        "service": "FinUties data API", "base_url": "https://data.finuties.com", "status": "online",
        "auth": {"header": "Authorization: Bearer <key>", "alternative_header": "X-API-Key: <key>",
                 "signup": "waitlist", "who_am_i": "GET /api/v1/auth/me"},
        "datasets": [{"name": n, "example": "/api/v1/economics/bls-series?series_id=CUSR0000SA0",
                      "freshness_target": t} for n, t in (("economics", "daily"), ("positioning", "weekly"),
                                                           ("rates", "daily"))],
        "links": {"resources": "/api/v1/resources", "recipes": "/api/v1/recipes", "openapi": "/openapi.json"},
        "not_investment_advice": True, "synthetic": True})])
    write("health.json", [ok({"status": "online"})])

    domains = []
    for i, (name, budget) in enumerate((("filings", 48), ("ownership", 168), ("equities", 48), ("positioning", 192),
                                        ("rates", 72), ("economics", 72), ("calendar", 48))):
        age = round(budget * (0.2 + 0.1 * i), 1)
        domains.append({"domain": name, "budget_hours": budget, "status": "green", "has_rows": True,
                        "freshness_ok": True, "latest_data_date": (END - timedelta(days=i % 3)).isoformat(),
                        "data_age_hours": age, "coverage_through": (END - timedelta(days=i % 3)).isoformat()})
    write("api_v1_status_p0.json", [ok({
        "generated_at": f"{END.isoformat()}T06:00:00Z", "overall": "green",
        "summary": {"total": 7, "green": 7, "yellow": 0, "red": 0, "unknown": 0, "stale_domains": []},
        "domains": domains, "cached": False, "synthetic": True})])

    recipes = [
        ("cot-wheat", "Weekly wheat positioning", "/api/v1/cftc/legacy_futures-facts?commodity=WHEAT"),
        ("cpi-level", "US consumer prices", "/api/v1/economics/bls-series?series_id=CUSR0000SA0"),
        ("brent-daily", "Brent spot price", "/api/v1/economics/eia-series?series_id=PET.RBRTE.D"),
        ("top-holdings", "Most held companies in 13F filings", "/api/v1/holdings/top-companies?limit=20"),
        ("avg-rates", "Average interest rates on Treasury debt", "/api/v1/rates/treasury-yield-series?limit=24"),
    ]
    write("api_v1_recipes.json", [ok({"base": "/api/v1", "count": len(recipes), "synthetic": True, "recipes": [
        {"id": rid, "source": "builtin", "title": title, "job": f"Show the {title.lower()}.", "path": path}
        for rid, title, path in recipes]})])

    write("api_v1_resources.json", [ok({"synthetic": True, "domains": {
        "economics": {"description": "Official statistics: prices, labour, energy", "resources":
                      ["bls-series", "eia-series", "bea-series"], "coverage": "US", "commercial_slo": True},
        "positioning": {"description": "Futures positioning reports", "resources":
                        ["legacy_futures-facts", "legacy_combined-facts"], "coverage": "US futures", "commercial_slo": True},
        "rates": {"description": "Interest rates and Treasury data", "resources":
                  ["treasury-yield-series", "fed-h15-series"], "coverage": "US", "commercial_slo": True},
        "ownership": {"description": "Institutional holdings from 13F filings", "resources":
                      ["top-companies", "holdings"], "coverage": "US", "commercial_slo": True},
    }})])

    terms = [("annualised-volatility", "Annualised volatility", "Standard deviation of returns scaled to one year."),
             ("bootstrap", "Bootstrap", "Resampling the data many times to see how much an estimate could vary."),
             ("cagr", "CAGR", "The constant yearly growth rate that leads from a start value to an end value."),
             ("drawdown", "Drawdown", "How far a value is below its running peak."),
             ("ewma", "EWMA", "An average that gives recent observations more weight."),
             ("log-return", "Log return", "The natural log of the price ratio; log returns add up over time."),
             ("open-interest", "Open interest", "The number of futures contracts that are still open."),
             ("z-score", "Z-score", "How many standard deviations a value is from its mean.")]
    write("api_v1_knowledge_glossary.json", [ok({
        "notice": "Educational content. Not investment advice.", "knowledge_version": "synthetic", "lang": "en",
        "count": len(terms), "synthetic": True,
        "entries": [{"slug": s, "title": t, "collection": "glossary", "summary": d, "tags": ["basics"],
                     "lang": "en", "reviewed_at": "2026-11-01"} for s, t, d in terms]})])

    def envelope(schema: str, data, *, freshness="fresh", why=(), ttl=900):
        return {"schema": schema, "generated_at": f"{END.isoformat()}T07:00:00Z",
                "as_of": f"{END.isoformat()}T06:00:00Z" if schema == "brief.v1" else None,
                "freshness": freshness, "lang": "en", "refusal": None, "why": list(why), "data": data,
                "meta": {"cache_ttl_s": ttl, "computed_with": "synthetic"}, "synthetic": True}

    markets = [("US500", "US 500", "sideways", "normal", 0.9), ("GER40", "Germany 40", "rising", "calm", 0.8),
               ("EURUSD", "Euro / US dollar", "sideways", "calm", 0.4), ("XAUUSD", "Gold", "rising", "normal", 1.1)]
    trend_words = {"rising": "has been rising", "falling": "has been falling", "sideways": "is moving sideways"}
    vol_words = {"calm": "price moves are smaller than usual", "normal": "price moves are about as large as usual"}
    write("api_v2_brief.json", [ok(envelope("brief.v1", {
        "headline": "A quiet start across your markets.",
        "markets": [{"instrument": i, "name": n, "trend": t, "volatility": v, "freshness": "fresh",
                     "typical_day_move_pct": m, "sentence": f"{n} {trend_words[t]}; {vol_words[v]}."}
                    for i, n, t, v, m in markets],
        "watch": ["Scheduled releases are not yet in this brief."]},
        why=[{"code": "quiet_session", "kind": "info", "text": "A quiet session so far."}]))])

    instruments = [("US500", "US 500", "index", ["SPX", "S&P 500"]), ("GER40", "Germany 40", "index", ["DAX"]),
                   ("EURUSD", "Euro / US dollar", "fx", ["EUR/USD"]), ("GBPUSD", "British pound / US dollar", "fx",
                                                                       ["GBP/USD"]),
                   ("XAUUSD", "Gold", "metal", ["GOLD", "XAU"]), ("XAGUSD", "Silver", "metal", ["SILVER", "XAG"])]
    write("api_v2_instruments.json", [ok(envelope("instruments.v1", {
        "instruments": [{"id": i, "name": n, "asset_class": c, "quote_ccy": "USD" if c != "index" or i == "US500"
                         else "EUR", "session": "24h_weekdays", "aliases": a} for i, n, c, a in instruments],
        "count": len(instruments), "stocks": "any US ticker resolves by symbol"}, ttl=86400))])

    write("api_v2_explain_data_aging.json", [ok(envelope("explain.v1", {
        "code": "data_aging", "kind": "caution",
        "text": "The newest data is a few hours old; the picture may have moved on."}, ttl=86400))])


if __name__ == "__main__":
    cftc()
    bls()
    eia()
    treasury()
    holdings()
    auth_me()
    typo_404()
    keyless()
    print("fixtures written:", ", ".join(sorted(p.name for p in HERE.glob("*.json"))))
