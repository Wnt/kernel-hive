#!/usr/bin/env bash
# Runs busy "machines" beside the real ones on labhost, more in each step, so that watch.py
# records when machines begin to wait for a core. The load guard's limit comes from this.
# About a minute. Ask for the turn first: every station slows down with it.
#
#   burn.sh [steps]      e.g. burn.sh "4 8 12 16 20 24", busy machines in each step
#
# Each is a transient unit in the stations' own slice, where it gets the share of the CPU a
# station gets. systemd ends it after SECS, whatever becomes of this script.
set -euo pipefail

STEPS=${1:-4 8 12 16 20 24}
SECS=${SECS:-10}
WATCH=${WATCH:-http://127.0.0.1:8791}

for n in $STEPS; do
  [[ $n =~ ^[0-9]{1,2}$ && $SECS =~ ^[0-9]{1,2}$ ]] || {
    echo "burn: two whole numbers under 100" >&2
    exit 2
  }
  why=$(curl -sf --max-time 3 "$WATCH/status" | jq -r 'if .ok then "ok" else .why end') || why="no watcher"
  # Here the CPU is meant to fill up, so that reason does not stop it.
  [[ $why == ok || $why == *"CPU"* ]] || {
    echo "burn: stopped before $n: $why" >&2
    exit 1
  }
  curl -sf --max-time 3 "$WATCH/step?kind=burn&n=$n" >/dev/null
  echo "$n busy machines for $SECS s"
  # shellcheck disable=SC2029 # both numbers are meant to be filled in here
  ssh -n lab "for i in \$(seq $n); do systemd-run --quiet --collect --unit=kh-burn-$n-\$i \
    --slice=system-streamhost.slice -p RuntimeMaxSec=$SECS -p DynamicUser=yes \
    sh -c 'while :; do :; done'; done"
  sleep "$SECS"
done
curl -sf --max-time 3 "$WATCH/step?kind=done&n=0" >/dev/null
