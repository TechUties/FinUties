#!/usr/bin/env bash
# Run the example scripts on the synthetic fixtures (FINUTIES_MODE=fixtures): no key, no network.
# Each must exit 0. curl.sh, the TypeScript client and the MCP check always call the API, so they
# are not run here.
set -uo pipefail
export FINUTIES_MODE=fixtures FINUTIES_API_KEY=
PY="${PYTHON:-python}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fail=0; n=0
run() {
  n=$((n + 1))
  if (cd "$T" && "$@") >"$T/out.txt" 2>&1; then echo "ok   $*"; else fail=$((fail + 1)); echo "FAIL $*"; sed 's/^/     /' "$T/out.txt" | tail -5; fi
}
E="$PWD/examples"
run "$PY" "$E/00-basics/connect.py"
run "$PY" "$E/00-basics/first_request.py"
run "$PY" "$E/00-basics/paging.py"
run "$PY" "$E/00-basics/errors_and_rate_limits.py"
run node "$E/00-basics/basics.mjs"
run "$PY" "$E/01-api-clients/python/with_shared_client.py"
run "$PY" "$E/02-statistics/volatility.py"
run "$PY" "$E/02-statistics/rolling_correlation.py"
run "$PY" "$E/02-statistics/bootstrap_ci.py" PET.RWTC.D
run "$PY" "$E/03-mathematics/returns.py" --live
run "$PY" "$E/03-mathematics/drawdown.py" --live
run "$PY" "$E/03-mathematics/ratios.py"
run "$PY" "$E/03-mathematics/monte_carlo.py"
run "$PY" "$E/03-mathematics/timezones_dst.py"
run "$PY" "$E/04-trading-backend/run_toy_loop.py"
run "$PY" "$E/_template/example.py"
echo "scripts: $((n - fail)) passed, $fail failed"
[ "$fail" = 0 ]
