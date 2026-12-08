# finuties-example:
#   question: Is the API up, and is my key accepted?
#   routes: /health, /api/v1/auth/me
#   key: free
#   level: beginner
#   runtime: under 1 s
"""Step 1: connect and check your key.

    export FINUTIES_API_KEY=...   # free account key from finuties.com Settings
    python examples/00-basics/connect.py

Routes: GET /health (no key), GET /api/v1/auth/me (your key).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
from finuties_client import FinUtiesClient, FinUtiesError, run_cli  # noqa: E402


def main() -> int:
    client = FinUtiesClient()
    print(f"API address: {client.base_url}")

    health = client.get("/health", auth=False)
    print(f"GET /health -> status={health.get('status')!r}")

    try:
        me = client.get("/api/v1/auth/me")
    except FinUtiesError as err:
        print(f"Key check failed: {err}")
        return 1
    # Print only which fields came back, not their values, so the output is safe to share.
    print(f"GET /api/v1/auth/me -> key accepted; fields: {', '.join(sorted(me)) if isinstance(me, dict) else '-'}")
    print(f"Rate limit headers: {client.rate_limit() or 'none sent'}")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main))
