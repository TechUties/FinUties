#!/usr/bin/env bash
# ruff, errors only (syntax errors, undefined names), on the Python folders.
set -euo pipefail
targets=()
for d in notebooks examples; do [ -d "$d" ] && targets+=("$d"); done
if [ "${#targets[@]}" -eq 0 ]; then echo "No Python folders."; exit 0; fi
ruff check --no-cache --output-format="${RUFF_FORMAT:-full}" --select E9,F63,F7,F82 "${targets[@]}"
