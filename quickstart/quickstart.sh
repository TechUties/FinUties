#!/usr/bin/env bash
# FinUties quickstart with curl: one call without a key, one with a free key.
set -euo pipefail
BASE="${FINUTIES_API_BASE:-https://data.finuties.com}"

echo "1. No key: the market brief"
curl -fsS "$BASE/api/v2/brief"; echo

echo "2. Free key: three rows of weekly wheat positioning (CFTC)"
if [ -n "${FINUTIES_API_KEY:-}" ]; then
  curl -fsS -H "Authorization: Bearer $FINUTIES_API_KEY" "$BASE/api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=3"; echo
else
  echo "Set FINUTIES_API_KEY (a free account key from finuties.com) for the second call."
fi
