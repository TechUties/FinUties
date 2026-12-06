#!/usr/bin/env bash
# Runs pip-audit on every tracked requirements file. Exit 1 if any has findings.
set -uo pipefail
status=0
found=0
while IFS= read -r req; do
  found=1
  echo "::group::pip-audit $req"
  pip-audit --progress-spinner off -r "$req" || status=1
  echo "::endgroup::"
done < <(git ls-files '*requirements*.txt')
[ "$found" = 1 ] || echo "No requirements files."
exit "$status"
