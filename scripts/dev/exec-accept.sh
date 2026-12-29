#!/usr/bin/env bash
# exec-accept.sh — does a station's exec channel keep docs/lab/EXEC-CHANNEL-SPEC.md?
#
# usage (on labhost): exec-accept.sh <station> [--no-reset]
#
# Runs harmless commands only and leaves no file in the guest. It moves the pointer, and
# the reset puts the station back to its checkpoint, so it refuses unless kh-viewers says
# that nobody is using it. An installation is tried in a clone; this is the last look.
# UNIX guests get every check; a Windows or OS/2 shell gets the subset it can
# answer. Exit 0 = every check passed.
set -u

S="${1:?usage: exec-accept.sh <station> [--no-reset]}"
RESET=1
[ "${2:-}" = "--no-reset" ] && RESET=0
BASE="${LABCTL_TILES_JSON:-/data/vms/streamhost/stations.json}"
LABCTL="${LABCTL:-labctl}"
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP:?}"' EXIT
bad=0

field() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["tiles"][sys.argv[2]].get(sys.argv[3]) or "")' "$BASE" "$S" "$1"; }
KIND="$(field exec_kind)"
HOST="$(field exec_host)"
PORT="$(field exec_port)"
[ -n "$KIND" ] && [ "$KIND" != none ] || {
  echo "exec-accept: $S declares no exec_kind" >&2
  exit 2
}

said="$(kh-viewers "$S" 2>/dev/null)"
[ "$said" = "free $S" ] || {
  echo "exec-accept: ${said:-kh-viewers did not answer}; try again when it says free" >&2
  exit 6
}

say() {
  if [ "$1" = 0 ]; then echo "ok    $2"; else
    echo "FAIL  $2"
    bad=1
  fi
}

# want <rc> <expected first line, CR stripped> <name> <command>
want() {
  local out rc
  "$LABCTL" exec "$S" "$4" >"$TMP/out" 2>"$TMP/err"
  rc=$?
  out="$(tr -d '\r' <"$TMP/out" | head -1 | sed 's/ *$//')"
  [ "$rc" = "$1" ] && [ "$out" = "$2" ]
  say $? "$3 (rc $rc, '$out')"
}

unix_checks() {
  want 0 khok "output and exit code 0" 'echo khok'
  want 3 khok "the guest's exit code" 'echo khok; exit 3'
  want 0 "it's \$HOME" "quoting" "echo \"it's\" '\$HOME'"
  want 0 khok "a background child does not hold the call" 'sleep 30 & echo khok'
  local n
  # shellcheck disable=SC2016 # the guest expands it
  n="$("$LABCTL" exec "$S" 'i=0; while [ $i -lt 400 ]; do echo 0123456789012345678901234567890123456789012345678; i=`expr $i + 1`; done' 2>/dev/null | tr -d '\r' | wc -c)"
  [ "$n" -ge 20000 ]
  say $? "20 KB of output ($n bytes)"
}

dos_checks() {
  want 0 khok "output and exit code 0" 'echo khok'
  local n
  # OS/2's EXIT takes no number, so the code comes from a program that is not there.
  if [ "$KIND" != warpd_e ]; then
    "$LABCTL" exec "$S" 'khnosuch' >/dev/null 2>&1
    n=$?
    case "$n" in 0 | 124 | 125) false ;; esac
    say $? "a failure gives the guest's exit code (rc $n)"
  fi
  "$LABCTL" exec "$S" "dir C:\\" >"$TMP/dir" 2>/dev/null
  n="$(wc -c <"$TMP/dir")"
  [ "$n" -gt 0 ]
  say $? "dir of the C drive prints something ($n bytes)"
}

checks() {
  if [ "$KIND" != warpd_e ] && [ "$("$LABCTL" exec "$S" 'expr 1 + 1' 2>/dev/null | tr -d '\r')" = 2 ]; then unix_checks; else dos_checks; fi
}

"$LABCTL" shot "$S" "$TMP/a.png" >/dev/null 2>&1
checks
"$LABCTL" shot "$S" "$TMP/b.png" >/dev/null 2>&1
if [ -s "$TMP/a.png" ] && [ -s "$TMP/b.png" ]; then
  # A clock or a caret may differ; a window or a console line is far more.
  python3 - "$TMP/a.png" "$TMP/b.png" <<'E'
import sys
from PIL import Image, ImageChops
a, b = (Image.open(p).convert("L") for p in sys.argv[1:3])
if a.size != b.size:
    sys.exit(1)
h = ImageChops.difference(a, b).histogram()
sys.exit(0 if sum(h[16:]) <= a.size[0] * a.size[1] * 0.005 else 1)
E
  say $? "the picture did not change"
else
  say 1 "two pictures of the station"
fi

if [ "$RESET" = 1 ]; then
  "$LABCTL" reset "$S" >/dev/null 2>&1
  say $? "labctl reset"
  sleep 3
  want 0 khok "exec after the reset" 'echo khok'
fi

# A channel must not cost the visitor anything: the pointer still follows at once.
"$(dirname "$0")/pointer-delay.py" "$S" >"$TMP/ptr" 2>&1
say $? "the pointer follows ($(tail -1 "$TMP/ptr"))"
[ "$RESET" = 0 ] || "$LABCTL" reset "$S" >/dev/null 2>&1

# S1/S2: the gateway CT stands in for a neighbour on the bridge.
if [ -n "$HOST" ] && [ -n "$PORT" ]; then
  nft list table bridge kh_exec 2>/dev/null | grep -q "[{ ]${PORT}[, ]"
  say $? "port $PORT is in the bridge filter kh_exec"
  if pct exec 951 -- timeout 5 bash -c "exec 3<>/dev/tcp/$HOST/$PORT" 2>/dev/null; then say 1 "a neighbour cannot connect"; else say 0 "a neighbour cannot connect"; fi
fi
[ "$bad" = 0 ] && echo "exec-accept: $S PASSED"
exit "$bad"
