# finuties-example:
#   question: How do I read a long series page by page?
#   routes: /api/v1/economics/bls-series
#   key: free
#   level: beginner
#   runtime: under 1 s
"""Step 3: paging through a longer result with limit and offset.

US CPI (BLS series CUUR0000SA0, not seasonally adjusted), 100 rows per page, at most 3 pages.
List routes return at most `limit` rows (up to 500); ask for the next page with `offset`.
Stop when a page comes back shorter than `limit`.

Route: GET /api/v1/economics/bls-series?series_id=CUUR0000SA0&limit=100&offset=0
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
from finuties_client import FinUtiesClient, run_cli  # noqa: E402

PATH = "/api/v1/economics/bls-series"
PARAMS = {"series_id": "CUUR0000SA0", "order_by": "period", "order_dir": "desc"}


def main() -> int:
    client = FinUtiesClient()
    total = 0
    for number, rows in enumerate(client.iter_pages(PATH, PARAMS, page_size=100, max_pages=3), start=1):
        total += len(rows)
        periods = [str(r.get("period", "")) for r in rows]
        span = f"{min(periods)} .. {max(periods)}" if periods else "empty"
        print(f"page {number}: {len(rows)} rows ({span})")
    print(f"total rows: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
