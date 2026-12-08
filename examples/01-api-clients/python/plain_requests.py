# finuties-example:
#   question: How do I call the API with the plain requests library?
#   routes: /api/v1/rates/treasury-yield-series
#   key: free
#   level: beginner
#   runtime: live only
"""Calling the API from Python with the popular `requests` library (no FinUties helper).

    pip install -r examples/requirements.txt
    python examples/01-api-clients/python/plain_requests.py

Route: GET /api/v1/rates/treasury-yield-series?limit=5
"""
import os
import sys

import requests

BASE = os.environ.get("FINUTIES_API_BASE", "https://data.finuties.com").rstrip("/")
KEY = os.environ.get("FINUTIES_API_KEY", "").strip()


def main() -> int:
    if not KEY:
        print("Set FINUTIES_API_KEY (free account key from finuties.com Settings).")
        return 2
    resp = requests.get(
        f"{BASE}/api/v1/rates/treasury-yield-series",
        params={"limit": 5},
        headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json"},
        timeout=30,
    )
    if resp.status_code != 200:
        # The API explains errors in a JSON "detail" field.
        detail = resp.json().get("detail") if resp.headers.get("content-type", "").startswith("application/json") else resp.text[:200]
        print(f"HTTP {resp.status_code}: {detail}")
        return 1
    for row in resp.json().get("items", []):
        print(row.get("series_id"), row.get("period"), row.get("value"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
