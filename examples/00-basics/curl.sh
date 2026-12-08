#!/usr/bin/env bash
# finuties-example:
#   question: How do I make the basic calls with curl alone?
#   routes: /health, /api/v1/auth/me, /api/v1/cftc/legacy_futures-facts, /api/v1/economics/bls-series
#   key: free
#   level: beginner
#   runtime: live only
# The basics with curl. Needs FINUTIES_API_KEY in the environment.
#   bash examples/00-basics/curl.sh
set -euo pipefail
BASE="${FINUTIES_API_BASE:-https://data.finuties.com}"
: "${FINUTIES_API_KEY:?Set FINUTIES_API_KEY (free account key from finuties.com Settings)}"

echo "1. Health (no key)"
curl -sS "$BASE/health"; echo

echo "2. Key check (prints only the HTTP status)"
curl -sS -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $FINUTIES_API_KEY" "$BASE/api/v1/auth/me"

echo "3. First request: five wheat COT rows"
curl -sS -H "Authorization: Bearer $FINUTIES_API_KEY" \
  "$BASE/api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=5" | head -c 600; echo

echo "4. Paging: second page of 100 CPI rows (offset=100)"
curl -sS -H "Authorization: Bearer $FINUTIES_API_KEY" \
  "$BASE/api/v1/economics/bls-series?series_id=CUUR0000SA0&limit=100&offset=100" | head -c 300; echo

echo "5. Rate-limit headers of a call"
curl -sS -o /dev/null -D - -H "Authorization: Bearer $FINUTIES_API_KEY" \
  "$BASE/api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=1" | grep -i -E '^(x-ratelimit|retry-after)' || echo "(no rate-limit headers sent)"
