# finuties-example:
#   question: How many weekly wheat positioning rows does one small query return?
#   routes: /api/v1/cftc/legacy_futures-facts
#   key: free
#   level: beginner
#   runtime: under 1 s
"""Template for a new example: copy this file into the right folder and replace every part.

1. Front matter (above): one question, the exact routes this file calls, the key it needs
   (none | optional | free), the level and the offline runtime. The catalogue is built from it.
2. This docstring: what the example shows and the route with its parameters.
3. The code: the shared client, one provenance line per call, a textbook method with its settings
   explained, and no recommendation.

Route: GET /api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=5
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
from finuties_client import FinUtiesClient, provenance, run_cli  # noqa: E402

PATH = "/api/v1/cftc/legacy_futures-facts"
PARAMS = {"commodity": "WHEAT", "limit": 5}


def main() -> int:
    client = FinUtiesClient()  # key from FINUTIES_API_KEY; FINUTIES_MODE=fixtures answers offline
    payload = client.get(PATH, PARAMS)
    print(provenance("GET", PATH, payload, PARAMS))  # every call prints one provenance line
    rows = client.rows(payload)
    print(f"{len(rows)} rows")  # replace with the method your question needs
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
