#!/usr/bin/env bash
# ruff on the Python folders (scripts and notebooks): syntax errors and pyflakes (undefined or
# unused names). --isolated: no parent configuration, the same result everywhere.
set -euo pipefail
targets=()
for d in notebooks examples quickstart tests tools; do [ -d "$d" ] && targets+=("$d"); done
if [ "${#targets[@]}" -eq 0 ]; then echo "No Python folders."; exit 0; fi
ruff check --isolated --no-cache --output-format="${RUFF_FORMAT:-full}" --select E9,F "${targets[@]}"
