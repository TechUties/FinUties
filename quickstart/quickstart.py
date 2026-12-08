"""FinUties quickstart in Python (standard library only): one call without a key, one with a free key."""
import json
import os
import urllib.request

BASE = os.environ.get("FINUTIES_API_BASE", "https://data.finuties.com").rstrip("/")
KEY = os.environ.get("FINUTIES_API_KEY", "").strip()


def get(path: str, key: str = "") -> dict:
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    with urllib.request.urlopen(urllib.request.Request(BASE + path, headers=headers), timeout=30) as resp:  # noqa: S310
        return json.load(resp)


brief = get("/api/v2/brief")  # 1. no key: the market brief
print(f"Brief ({brief['as_of']}): {brief['data']['headline']}")

if KEY:  # 2. free key: three rows of weekly wheat positioning (CFTC Commitments of Traders)
    for row in get("/api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=3", KEY)["items"]:
        print(row["report_date_as_yyyy_mm_dd"], row["contract_market_name"], "open interest", row["open_interest_all"])
else:
    print("Set FINUTIES_API_KEY (a free account key from finuties.com) for the second call.")
