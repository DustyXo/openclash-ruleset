#!/usr/bin/env bash
# Merge custom inputs and rebuild every MRS artifact with the pinned CI binary.
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$repo_root"
export LC_ALL=C

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

merge_suffix() {
  local target="$1" source="$2" merged="$tmp_dir/custom.list"
  if [[ ! -f "$source" || ! -f "$target" ]]; then
    return 0
  fi
  grep -v '/' "$source" | grep -v '^[[:space:]]*$' | sort -u > "$merged" || true
  if [[ -s "$merged" ]]; then
    cat "$merged" >> "$target"
    sort -u "$target" -o "$target"
    sed -i '/^[[:space:]]*$/d' "$target"
  fi
}

echo "Merging custom inputs into generated domain sets..."
merge_suffix rules/github-all.domain.list rules/dev.domain.list
merge_suffix rules/direct-all.domain.list rules/custom_direct.domain.list

echo "Converting domain lists to MRS..."
for f in rules/*.domain.list; do
  name="$(basename "$f" .domain.list)"
  ./.github/bin/mihomo convert-ruleset domain text "$f" "rules/${name}.mrs"
done

echo "Converting IP lists to MRS..."
for f in rules/*.ip.list; do
  name="$(basename "$f" .ip.list)"
  ./.github/bin/mihomo convert-ruleset ipcidr text "$f" "rules/${name}-ip.mrs"
done

echo "Build complete."
