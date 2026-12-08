#!/usr/bin/env bash
# finuties-example:
#   question: How do I filter rows, pick fields and sort with curl?
#   routes: /api/v1/rates/treasury-yield-series, /api/v1/calendar/economic/events
#   key: free
#   level: beginner
#   runtime: live only
# Calling the API with curl. Needs FINUTIES_API_KEY in the environment.
#   bash examples/01-api-clients/curl/requests.sh
set -euo pipefail
BASE="${FINUTIES_API_BASE:-https://data.finuties.com}"
: "${FINUTIES_API_KEY:?Set FINUTIES_API_KEY (free account key from finuties.com Settings)}"
AUTH=(-H "Authorization: Bearer $FINUTIES_API_KEY" -H "Accept: application/json")

# Treasury yields, five rows
curl -sS "${AUTH[@]}" "$BASE/api/v1/rates/treasury-yield-series?limit=5"; echo

# Only some fields, oldest first
curl -sS "${AUTH[@]}" "$BASE/api/v1/rates/treasury-yield-series?limit=5&fields=series_id,period,value&order_dir=asc"; echo

# The same key also works as an X-API-Key header
curl -sS -H "X-API-Key: $FINUTIES_API_KEY" "$BASE/api/v1/calendar/economic/events?limit=3"; echo

# With jq, if you have it: one line per row
# curl -sS "${AUTH[@]}" "$BASE/api/v1/rates/treasury-yield-series?limit=5" | jq -r '.items[] | [.series_id, .period, .value] | @tsv'
