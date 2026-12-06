#!/usr/bin/env bash
# Installs a pinned gitleaks release (MIT licence) and verifies its checksum.
# Usage: install-gitleaks.sh <target-dir>
set -euo pipefail

VERSION="8.30.1"
SHA256_LINUX_X64="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"

target="${1:?target directory required}"
mkdir -p "$target"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

archive="gitleaks_${VERSION}_linux_x64.tar.gz"
curl -sSfL --retry 3 -o "$tmp/$archive" \
  "https://github.com/gitleaks/gitleaks/releases/download/v${VERSION}/${archive}"
echo "${SHA256_LINUX_X64}  $tmp/$archive" | sha256sum -c --quiet -
tar -xzf "$tmp/$archive" -C "$tmp" gitleaks
install -m 0755 "$tmp/gitleaks" "$target/gitleaks"
"$target/gitleaks" version
