#!/usr/bin/env bash
# Scans only the commits this push or pull request adds. Findings are redacted.
# Usage: scan-secrets.sh <path-to-gitleaks>
# Env: EVENT, PR_BASE, PR_HEAD (pull_request) or PUSH_BEFORE, PUSH_AFTER (push).
# Any other event (manual run, schedule) scans the full history.
set -euo pipefail

gitleaks="${1:?path to gitleaks required}"
zero="0000000000000000000000000000000000000000"

case "${EVENT:-}" in
  pull_request)
    range="${PR_BASE}..${PR_HEAD}"
    ;;
  push)
    if [ -z "${PUSH_BEFORE:-}" ] || [ "${PUSH_BEFORE}" = "$zero" ] \
       || ! git cat-file -e "${PUSH_BEFORE}^{commit}" 2>/dev/null; then
      range="-1 ${PUSH_AFTER}"
    else
      range="${PUSH_BEFORE}..${PUSH_AFTER}"
    fi
    ;;
  *)
    range="--all"
    ;;
esac

echo "Scanning: ${range}"
"$gitleaks" git . --log-opts="${range}" --redact --no-banner --exit-code 1 \
  --report-format sarif --report-path "${RUNNER_TEMP:-/tmp}/gitleaks.sarif"
