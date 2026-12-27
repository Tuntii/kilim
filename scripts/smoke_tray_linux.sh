#!/bin/sh
# Hands-off check of the Linux tray over a private D-Bus, as a desktop would use it:
#   iyi build examples/tray.iyi -o tray_example
#   dbus-run-session -- sh scripts/smoke_tray_linux.sh ./tray_example
set -eu
out=$(mktemp)
"$1" >"$out" &
pid=$!
name=org.kde.StatusNotifierItem-$pid-1

fail() { echo "tray smoke: $*" >&2; kill "$pid" 2>/dev/null || true; exit 1; }

i=0
until gdbus call --session --dest "$name" --object-path /StatusNotifierItem \
  --method org.freedesktop.DBus.Properties.Get org.kde.StatusNotifierItem Status >/dev/null 2>&1; do
  i=$((i + 1))
  [ "$i" -lt 50 ] || fail "the icon never answered on $name"
  sleep 0.2
done

props=$(gdbus call --session --dest "$name" --object-path /StatusNotifierItem \
  --method org.freedesktop.DBus.Properties.GetAll org.kde.StatusNotifierItem)
case $props in *"'Menu': <objectpath '/MenuBar'>"*) ;; *) fail "no menu path in $props" ;; esac

layout=$(gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.GetLayout -- 0 -1 "[]")
for want in "kilim tray example" "'separator'" "Say hello" "Quit"; do
  case $layout in *"$want"*) ;; *) fail "menu has no $want: $layout" ;; esac
done

# Line ids count from 1: the header, the separator, Say hello, Quit.
gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.Event -- 3 clicked "<''>" 0 >/dev/null
# Quit exits the program, so this call may get no reply.
gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.Event -- 4 clicked "<''>" 0 >/dev/null 2>&1 || true

wait "$pid" || fail "Quit did not exit cleanly"
grep -q '^hello$' "$out" || fail "Say hello was not picked: $(cat "$out")"
rm -f "$out"
echo "tray OK: properties, menu and both clicks"
