# finuties-example:
#   question: What do retries, clear errors and paging look like with the shared client?
#   routes: /api/v1/rates/treasury-yield-series
#   key: free
#   level: beginner
#   runtime: under 1 s
"""The same call with the shared example client (retries, clear errors, paging).

    python examples/01-api-clients/python/with_shared_client.py

Route: GET /api/v1/rates/treasury-yield-series?limit=5
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_shared" / "python"))
from finuties_client import FinUtiesClient, FinUtiesError, provenance, run_cli  # noqa: E402

PATH = "/api/v1/rates/treasury-yield-series"


def main() -> int:
    client = FinUtiesClient()
    try:
        payload = client.get(PATH, {"limit": 5})
    except FinUtiesError as err:
        print(err)
        return 1
    print(provenance("GET", PATH, payload, {"limit": 5}))
    for row in client.rows(payload):
        print(row.get("series_id"), row.get("period"), row.get("value"))
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
