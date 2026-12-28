#!/usr/bin/env bash
# guide-try.sh — follow a paper guide on the station it lies beside, one step at a time.
#
#   guide-try.sh <station> <name> [station-drive verbs ...]   do it, wait until the picture rests, take <name>.png
#   guide-try.sh <station> --reset                            put the machine back as it was
#
# Several steps in one call, with a / between them, give a picture each and one sheet of all of
# them beside each other, which is the last path printed:
#
#   guide-try.sh star 1 click 900 600 / 2 key f7 / 3 type "HELLO" key enter      WAIT=40 guide-try.sh c64 load dblclick 200 120
#
# The records go the way a visitor's do (station-drive.py), and the picture is the
# machine's own. Prints the picture's path, readable on CT950 as well. A station with a
# visitor on it is refused. The box serves the public, so calls take turns: one machine is
# awake for this at a time (it sleeps a minute after its last call), none while the load is 16
# or more, none beside a build or the tests (kh-raskas.lock), and none at all while
# /run/guide-try/stop.all exists. Who has had a machine for four minutes lets others go first;
# a station in /run/guide-try/first.list need not wait. Exit 4: no turn came in 100 seconds; do something else and
# ask again. WAIT is the most seconds to wait (default 20), REST how long the picture must stand still (default 2).
set -euo pipefail

if [ -z "${GUIDE_TRY_ON_BOX:-}" ]; then
  [ $# -ge 2 ] || {
    sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
  }
  words=""
  for word in "$@"; do words+=" $(printf '%q' "$word")"; done
  exec ssh lab "GUIDE_TRY_ON_BOX=1 WAIT=${WAIT:-20} REST=${REST:-2} KH_SESSION=$(printf '%q' "${KH_SESSION:-paper-guides}") nice -n 19 bash -s --$words" <"$0"
fi

station=$1 name=$2
shift 2
out=/data/vms/sandbox/paper-guides/$station
mkdir -p "$out"
# A newer station-drive.py laid beside the pictures is used before the deployed one.
drive=/data/vms/sandbox/paper-guides/station-drive.py
[ -e "$drive" ] || drive=/data/kernel-hive/scripts/dev/station-drive.py
awake=/run/guide-try
mkdir -p "$awake"
# Lock 8 is this station's own, held to the end of the call; 9 is only held while a turn is given.
exec 7>>/data/vms/sandbox/kh-raskas.lock 8>"$awake/.$station.lock" 9>/run/lock/guide-try.lock
flock -w 100 8 || {
  echo "guide-try: another call is still working on $station" >&2
  exit 4
}
# <station> was touched by its last call, <station>.came when its turn began, and
# <station>.asked holds when it began to wait. Who has had a machine for four minutes lets
# those who wait go first, and of them the one that has waited longest.
fresh() { [ -n "$(find "$awake" -maxdepth 1 -name "$1" -newermt "-$2 seconds")" ]; }
turn() {
  local load others mine other now
  now=$(date +%s)
  if ! fresh "$station" 75; then rm -f "$awake/$station.came"; fi
  fresh "$station.asked" 600 || echo "$now" >"$awake/$station.asked"
  touch "$awake/$station.asked"
  load=$(cut -d. -f1 /proc/loadavg)
  others=$(find "$awake" -type f ! -name '*.*' -newermt '-75 seconds' ! -name "$station" | wc -l)
  if [ "$load" -ge 16 ] || [ "$others" -gt 0 ] || [ -e "$awake/stop.all" ]; then return 1; fi
  # No trial beside a build or the tests, and none of those beside a trial.
  flock -n 7 || return 1
  if grep -qsx "$station" "$awake/first.list"; then return 0; fi
  if [ -e "$awake/$station.came" ] && [ $((now - $(stat -c %Y "$awake/$station.came"))) -lt 240 ]; then return 0; fi
  mine=$(<"$awake/$station.asked")
  [ ! -e "$awake/$station.came" ] || mine=$now
  while read -r other; do
    if [ "$(<"$other")" -lt "$mine" ]; then return 1; fi
  done < <(find "$awake" -name '*.asked' ! -name "$station.asked" -newermt '-60 seconds')
}
until flock -w 100 9 && turn; do
  flock -u 9
  flock -u 7
  [ $SECONDS -lt 100 ] || {
    echo "guide-try: no turn (load $(cut -d' ' -f1 /proc/loadavg); awake: $(find "$awake" -type f ! -name '*.*' -newermt '-75 seconds' -printf '%f '))" >&2
    exit 4
  }
  sleep 3
done
rm -f "$awake/$station.asked"
[ -e "$awake/$station.came" ] || touch "$awake/$station.came"
touch "$awake/$station"
flock -u 9
# The machine counts as awake as long as this call goes on, however long it takes.
while kill -0 $$ 2>/dev/null; do
  touch "$awake/$station"
  sleep 20
done 7>&- 8>&- 9>&- </dev/null >/dev/null 2>&1 &
beat=$!
trap 'kill $beat 2>/dev/null; touch "$awake/$station"' EXIT

sessions=$(labctl health --json "$station" | python3 -c 'import json, sys; print(json.load(sys.stdin)["sessions"])')
[ "$sessions" = 0 ] || {
  echo "guide-try: VISITOR on $station ($sessions): leave it alone, try another machine" >&2
  exit 3
}

if [ "$name" = --reset ]; then
  labctl reset "$station" 7>&- 8>&- 9>&-
  exit
fi

# One step: its records, and the picture once it rests.
step() {
  local name=$1 shot=$out/$1.png said
  shift
  if [ $# -gt 0 ]; then
    # The lease of the step before is given back only when its last key has gone.
    for turn in 1 2 3 4 5 6 7 8 9 last; do
      said=$(python3 "$drive" "$station" --reason 'trying its paper guide' -- "$@" 2>&1 7>&- 8>&- 9>&-) && break
      if [ "$turn" = last ] || [[ $said != *REFUSED* ]]; then
        echo "$said" >&2
        return 1
      fi
      sleep 1
    done
  fi
  WAIT=$WAIT REST=$REST python3 - "$station" "$shot" 7>&- 8>&- 9>&- <<'PY'
import os
import subprocess
import sys
import time

from PIL import Image, ImageChops

station, path = sys.argv[1:]
wait, rest = float(os.environ["WAIT"]), float(os.environ["REST"])
start = still = time.monotonic()
last = None
while True:
    subprocess.run(["labctl", "shot", station, path], check=True, stdout=subprocess.DEVNULL)
    now, shot = time.monotonic(), Image.open(path).convert("L")
    # A caret or a clock that goes on is no movement.
    if last is None or last.size != shot.size or sum(ImageChops.difference(last, shot).point(lambda v: v > 24, "1").histogram()[1:]) > 400:
        last, still = shot, now
    if now - still >= rest:
        break
    if now - start >= wait:
        print(f"guide-try: still moving after {wait:.0f} s")
        break
    time.sleep(0.4)
PY
  shots+=("$shot")
  echo "$shot"
}

shots=()
one=("$name")
for word in "$@" /; do
  if [ "$word" != / ]; then
    one+=("$word")
    continue
  fi
  step "${one[@]}"
  one=()
done
[ ${#shots[@]} = 1 ] || python3 - "$out/sheet.png" "${shots[@]}" <<'PY'
import sys
from PIL import Image

out, *paths = sys.argv[1:]
shots = [Image.open(path).convert("RGB") for path in paths]
for shot in shots:
    shot.thumbnail((900, 900))
across = 2 if len(shots) < 5 else 3
wide, high = max(s.width for s in shots) + 8, max(s.height for s in shots) + 8
sheet = Image.new("RGB", (across * wide, -(-len(shots) // across) * high), "#c33")
for i, shot in enumerate(shots):
    sheet.paste(shot, (i % across * wide, i // across * high))
sheet.save(out)
print(out)
PY
