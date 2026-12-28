#!/bin/sh
# Hands-off check of the Linux tray over a private D-Bus, as a desktop would use it:
#   iyi build examples/tray_icon.iyi -o tray_example
#   xvfb-run -a dbus-run-session -- sh scripts/smoke_tray_linux.sh ./tray_example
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
case $props in *"'IconPixmap': <[(48, 48,"*) ;; *) fail "no picture in $props" ;; esac

layout=$(gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.GetLayout -- 0 -1 "[]")
for want in "kilim tray example" "'separator'" "Say hello" "Quit"; do
  case $layout in *"$want"*) ;; *) fail "menu has no $want: $layout" ;; esac
done

# libdbusmenu asks for the lines' properties once more, of all with no id.
all=$(gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.GetGroupProperties -- "@ai []" "@as []")
one=$(gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.GetGroupProperties -- "[4]" "@as []")
case $all in *"Say hello"*"Quit"*) ;; *) fail "the group of all lines is $all" ;; esac
case $one in *"Say hello"*) fail "the group of line 4 is $one" ;; *"Quit"*) ;; *) fail "the group of line 4 is $one" ;; esac

# Line ids count from 1: the header, the separator, Say hello, Quit.
gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.Event -- 3 clicked "<''>" 0 >/dev/null
# Quit closes the window, and the program ends.
gdbus call --session --dest "$name" --object-path /MenuBar \
  --method com.canonical.dbusmenu.Event -- 4 clicked "<''>" 0 >/dev/null

wait "$pid" || fail "Quit did not exit cleanly"
grep -q '^hello$' "$out" || fail "Say hello was not picked: $(cat "$out")"
rm -f "$out"
echo "tray OK: properties, menu and both clicks"
