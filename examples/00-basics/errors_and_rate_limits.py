# finuties-example:
#   question: What happens when a path is wrong or I reach the rate limit?
#   routes: /api/v1/cftc/legacy_futures-facts, /api/v1/auth/me
#   key: free
#   level: beginner
#   runtime: under 1 s
"""Step 4: errors and rate limits.

What the shared client does for you, and what you see when something is wrong:

  401  key missing, wrong or expired      -> FinUtiesError with a hint, no retry
  402  route not in your plan             -> FinUtiesError, no retry
  404  unknown route or item              -> FinUtiesError, no retry
  429  rate limit                         -> waits Retry-After, retries up to 3 times
  502/503/504 temporary server problem    -> exponential backoff, retries up to 3 times

This script makes two calls: one with a typo in the path (404) and one normal call,
then prints the X-RateLimit-* headers the API sent.

Routes: GET /api/v1/cftc/no-such-resource (404 on purpose), GET /api/v1/cftc/legacy_futures-facts
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
from finuties_client import FinUtiesClient, FinUtiesError, run_cli  # noqa: E402


def main() -> int:
    # 1. No key: the client refuses before it sends anything.
    try:
        FinUtiesClient(api_key="", base_url="https://data.finuties.com", mode="live").get("/api/v1/auth/me")
    except FinUtiesError as err:
        print(f"without a key: {err}")

    client = FinUtiesClient()
    # 2. A typo in the path: 404, raised at once (no retry).
    try:
        client.get("/api/v1/cftc/no-such-resource", {"limit": 1})
    except FinUtiesError as err:
        print(f"typo in path: status={err.status} -> {err}")

    # 3. A normal call, then the rate-limit headers of that response.
    client.get("/api/v1/cftc/legacy_futures-facts", {"commodity": "WHEAT", "limit": 1})
    print(f"rate limit after a normal call: {client.rate_limit() or 'no rate-limit headers sent'}")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
