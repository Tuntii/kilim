#!/bin/sh
# Runs examples/smoke_ime_x11.iyi against ibus, with its Korean and a Chinese engine:
#   iyi build examples/smoke_ime_x11.iyi -o smoke_ime
#   xvfb-run -a dbus-run-session -- sh scripts/smoke_ime_linux.sh ./smoke_ime
# Settings go to a folder of its own: on a desktop yours stay as they are.
set -eu
dir=$(mktemp -d)
export XDG_CONFIG_HOME="$dir/config" XDG_CACHE_HOME="$dir/cache" GSETTINGS_BACKEND=keyfile
export LC_ALL=C.UTF-8 XMODIFIERS=@im=ibus
mkdir -p "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
log=$dir/ibus.log

gsettings set org.freedesktop.ibus.engine.hangul initial-input-mode hangul
ibus-daemon --xim --panel disable --replace >"$log" 2>&1 &
pid=$!

fail() { echo "ime smoke: $*" >&2; cat "$log" >&2; kill "$pid" 2>/dev/null || true; exit 1; }

i=0
until xprop -root XIM_SERVERS 2>/dev/null | grep -q ibus && ibus engine hangul >/dev/null 2>&1 && [ "$(ibus engine)" = hangul ]; do
  i=$((i + 1))
  [ "$i" -lt 60 ] || fail "ibus never got ready: $(xprop -root XIM_SERVERS 2>&1), engine $(ibus engine 2>&1)"
  sleep 0.3
done

"$1" || fail "failed with $?"
ibus engine libpinyin >/dev/null
"$1" libpinyin || fail "Chinese failed with $?"
kill "$pid" 2>/dev/null || true
