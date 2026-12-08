# finuties-example:
#   question: What do the latest weekly wheat positioning rows look like?
#   routes: /api/v1/cftc/legacy_futures-facts
#   key: free
#   level: beginner
#   runtime: under 1 s
"""Step 2: your first data request.

Weekly CFTC Commitments of Traders (legacy futures report) for wheat, five rows.

Route: GET /api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=5
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
from finuties_client import FinUtiesClient, provenance, run_cli  # noqa: E402

PATH = "/api/v1/cftc/legacy_futures-facts"
PARAMS = {"commodity": "WHEAT", "limit": 5}
COLUMNS = ["report_date_as_yyyy_mm_dd", "contract_market_name",
           "noncomm_positions_long_all", "noncomm_positions_short_all"]


def main() -> int:
    client = FinUtiesClient()
    payload = client.get(PATH, PARAMS)
    print(provenance("GET", PATH, payload, PARAMS))
    for row in client.rows(payload):
        print(" | ".join(str(row.get(c, "")) for c in COLUMNS))
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
