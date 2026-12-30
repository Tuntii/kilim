#!/usr/bin/env bash
# Three programs against the last release: a window with a line of text, one with a text
# field, and the to-do sample. Red when one got more than its limit (per mille) bigger.
# Growth that is meant raises a limit in its pull request, where it is seen. Both sides
# build the last release's sample, so that only kilim itself counts. Run in CI on each system.
set -e
LIMITS="one_window:30 one_field:30 todo:30"
last=$(git ls-remote --tags --refs --sort=-v:refname origin 'v*' | head -1 | sed 's,.*/,,')
git fetch -q --depth=1 origin tag "$last"
git worktree add -q --force ../last_release "$last"
for p in 'one_window:Kilim.label("Hello")' 'one_field:Kilim.textbox("Hello")'; do
  cat > "../last_release/examples/${p%%:*}.iyi" <<P
module examples/${p%%:*}

import kilim

Kilim.window("One window", 240, 120, ${p#*:}).run
P
done
cp -R ../last_release ../this_kilim
rm -rf ../this_kilim/kilim ../this_kilim/assets
cp -R kilim kilim.iyi assets ../this_kilim/

# A cache of their own: iyi keeps the last 10 builds, and on Windows two builds that clear the
# same old one at the same time stop with "Access is denied". These are six.
export IYI_CACHE_DIR="$(cd .. && pwd)/size_cache"
for l in $LIMITS; do echo "last_release ${l%:*}"; echo "this_kilim ${l%:*}"; done |
  xargs -P 4 -L 1 bash -c 'cd "../$0" && iyi build --release "examples/$1.iyi" -o "$1"'

size() { wc -c < "$(ls "../$1/$2" "../$1/$2.exe" 2>/dev/null | head -1)" | tr -d ' '; }
red=0
for l in $LIMITS; do
  p=${l%:*}; limit=${l#*:}
  was=$(size last_release "$p"); now=$(size this_kilim "$p")
  echo "$p: $was bytes in $last, $now bytes here ($(((now - was) * 1000 / was)) per mille, $limit at most)" | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
  [ $(((now - was) * 1000)) -le $((was * limit)) ] || { echo "$p is more than $limit per mille bigger."; red=1; }
done
exit $red
