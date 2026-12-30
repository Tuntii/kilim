#!/usr/bin/env bash
# Cross-compiles iyi programs for a target iyi ships no compiler for (Linux arm64,
# Intel macOS) into DIR, and writes DIR/link.sh, which links them on the target.
# Usage: scripts/cross-build.sh TARGET DIR PROGRAM...
set -euo pipefail

target=$1
dir=$2
shift 2
mkdir -p "$dir"
build() {
  n=$(basename "$3" .iyi)
  out=$(iyi build --cross-compile --target "$1" "$3" -o "$2/$n" 2>&1) || { echo "$out"; exit 1; }
  # The printed link line names this machine's iyi lib directory, which the target
  # lacks and the objects do not need: iyi's runtime is inside each object.
  echo "$out" | grep '^cc ' | sed -E 's# -L[^ ]*/lib/iyi##' > "$2/$n.link"
}
export -f build
# As many at once as there are cores.
printf '%s\n' "$@" | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -eo pipefail -c 'build "$@"' _ "$target" "$dir" {}
cat "$dir"/*.link > "$dir/link.sh"
rm "$dir"/*.link
echo "$# programs for $target in $dir"
