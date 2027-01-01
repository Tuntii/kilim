#!/usr/bin/env bash
# Temporary, for rc1-trial.yml: unpacks iyi VERSION into ../DIR from its release, checked
# against the release's SHA256SUMS. Usage: scripts/rc1-install.sh VERSION DIR
set -euo pipefail
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) a=linux-x86_64.tar.gz ;;
  Linux-aarch64) a=linux-arm64.tar.gz ;;
  Darwin-arm64) a=darwin-arm64.tar.gz ;;
  *) a=windows-x86_64.zip ;;
esac
mkdir -p "../$2"
cd "../$2"
u=https://github.com/iyilang/iyi/releases/download/v$1
f=iyi-$1-$a
curl -fsSLO --retry 5 --retry-all-errors "$u/$f"
curl -fsSLO --retry 5 --retry-all-errors "$u/SHA256SUMS"
want=$(awk -v f="$f" '$2 == f || $2 == "*" f { print $1 }' SHA256SUMS)
got=$( (sha256sum "$f" 2>/dev/null || shasum -a 256 "$f") | awk '{ print $1 }')
[ -n "$want" ] && [ "$want" = "$got" ] || { echo "sha256 mismatch for $f: $got, expected $want" >&2; exit 1; }
case $f in
  *.zip) 7z x -y "$f" > /dev/null ;;
  *) tar -xzf "$f" ;;
esac
[ -d bin ] || mv iyi-*/* .
bin/iyi --version
