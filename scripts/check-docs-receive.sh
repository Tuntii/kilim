#!/bin/sh
# Gives scripts/kilim-docs-receive a site and what is not one, into a folder of its own.
# CI's docs job runs it; needs rsync.
set -eu
receive=$(dirname "$0")/kilim-docs-receive
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
mkdir "$dir/www" "$dir/in"

send() { tar -czf - -C "$dir/in" . | sh "$receive" "$dir/www" 2>/dev/null; }
fail() { echo "docs receive: $*" >&2; exit 1; }

send && fail "a tarball without index.html was taken"
mkdir "$dir/in/api"
echo one > "$dir/in/index.html"
echo one > "$dir/in/api/index.html"
send > /dev/null || fail "a site was refused"
[ "$(cat "$dir/www/api/index.html")" = one ] || fail "the site did not arrive"

echo two > "$dir/in/index.html"
ln "$dir/in/index.html" "$dir/in/hardlink"
send && fail "a hardlink was taken"
rm "$dir/in/hardlink"
ln -s "$dir" "$dir/in/link"
send && fail "a link was taken"
rm "$dir/in/link"
mkfifo "$dir/in/pipe"
send && fail "a pipe was taken"
[ "$(cat "$dir/www/index.html")" = one ] || fail "a refused tarball changed the site"
echo "docs receive OK"
