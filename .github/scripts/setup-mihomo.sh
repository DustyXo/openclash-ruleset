#!/usr/bin/env bash
# Install the pinned Mihomo CLI used only for CI-side ruleset conversion.
set -euo pipefail

version="${1:?usage: setup-mihomo.sh <version> <sha256>}"
expected_sha256="${2:?usage: setup-mihomo.sh <version> <sha256>}"
asset="mihomo-linux-amd64-${version}.gz"
url="https://github.com/MetaCubeX/mihomo/releases/download/${version}/${asset}"
archive="$(mktemp)"
trap 'rm -f "$archive"' EXIT

curl --fail --location --silent --show-error \
  --retry 5 --retry-delay 2 --retry-all-errors \
  "$url" --output "$archive"

printf '%s  %s\n' "$expected_sha256" "$archive" | sha256sum --check --status || {
  echo "::error::Checksum mismatch for ${asset}" >&2
  exit 1
}

mkdir -p .github/bin
gzip --decompress --stdout "$archive" > .github/bin/mihomo
chmod +x .github/bin/mihomo
./.github/bin/mihomo -v | head -n 1
grep -Fq "$version" <(./.github/bin/mihomo -v)
