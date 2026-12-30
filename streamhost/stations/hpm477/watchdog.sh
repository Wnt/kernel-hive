# shellcheck shell=bash
# hpm477 firmware-halt watchdog — sourced by qemu-streamhost.sh (it uses that
# file's variables: ID, SVC, UI_PORT, BINDS_TO, LAUNCHING, DOWN_LOG, DOWN_MAX,
# DOWN_WINDOW_S, SELF, CKPT, COLD_NEXT). docs/guests/hpm477.md "Reset".
#
# WHY. When the firmware stops on one of its own checks (an assert) it draws
# "49 Service Error / Turn off then on" and waits for the power switch. It asks
# for no reset, so QEMU keeps running: phase stays `ready`, --exit-on-down never
# fires, and the panel never answers again. Since emulator delivery station-7 the
# front end says so: /api/state -> firmware.error, and `halted: true` once no
# reset request followed within 5 s. A halted unit needs a power cycle.
#
# WHAT. `qemu-streamhost.sh start` runs `watch` as a transient unit
# kh-<id>-watch (root, BindsTo the emulator unit, so it ends with it). Every
# WATCH_S it reads /api/state; on a halted firmware error it
#   1. keeps the evidence box-local: the error record (its `before`, the
#      firmware's last debug strings, is what the emulator project asks for) and
#      the panel, in /var/lib/kh-<id>-evidence/ (never the repo: the record names
#      firmware source files);
#   2. counts it as a CRASH against DOWN_MAX in DOWN_WINDOW_S (the down-hook's
#      counter): past the limit it logs START LIMIT and leaves the unit as it is;
#   3. power-cycles: restarts the station ($BINDS_TO; its ExecStartPre resumes
#      the checkpoint), or on a rig (no station unit) relaunches the emulator.

WATCH_S="${HPM477_WATCH_S:-5}"
EVIDENCE="${HPM477_EVIDENCE_DIR:-/var/lib/kh-$ID-evidence}"
WATCH_SVC="kh-$ID-watch"

# The front end's firmware error as one JSON line when it is HALTED; nothing otherwise.
halted_error() {
  curl -s -m 4 "http://127.0.0.1:$UI_PORT/api/state" 2>/dev/null | python3 -c '
import json, sys
try:
    e = (json.load(sys.stdin).get("firmware") or {}).get("error")
except ValueError:
    sys.exit(0)
if isinstance(e, dict) and e.get("halted") is True:
    print(json.dumps(e, sort_keys=True))'
}

# Keep the record and the panel; prints the record's path.
keep_evidence() { # $1 = the error record (JSON)
  local f
  install -d -m 0700 "$EVIDENCE"
  f="$EVIDENCE/firmware-error-$(date -u +%Y%m%dT%H%M%SZ)"
  printf '%s\n' "$1" >"$f.json"
  curl -s -m 10 -o "$f.png" "http://127.0.0.1:$UI_PORT/api/screen.png" 2>/dev/null || rm -f "$f.png"
  # Old evidence goes: the newest 50 records (a .json and a .png each) stay.
  find "$EVIDENCE" -maxdepth 1 -name 'firmware-error-*' -printf '%T@ %p\n' | sort -rn | awk 'NR > 100 {print $2}' |
    xargs -r rm -f
  echo "$f.json"
}

# After every resume (station-9): what the checkpoint carried over. A checkpoint
# made by station-9 or later holds the power cycle's wifi_started (the 49's one
# moment behind it) and the unit shows it as firmware.wifi_started with
# `resumed: true`; one without it goes through the Wi-Fi start again at EVERY
# resume (a warning: it still runs). A firmware.error with `resumed: true` is a
# checkpoint saved past an assert (only `live.py checkpoint --keep-firmware-error`
# can make one, which checkpoint.sh never passes): the resumed firmware does
# nothing. Prints the warnings (the station's journal); returns 1 on the latter.
resume_check() {
  local r
  for _ in $(seq 1 20); do
    r="$(curl -s -m 4 "http://127.0.0.1:$UI_PORT/api/state" 2>/dev/null | python3 -c '
import json, sys
try:
    fw = json.load(sys.stdin).get("firmware") or {}
except ValueError:
    sys.exit(0)
err, wifi = fw.get("error"), fw.get("wifi_started")
if isinstance(err, dict) and err.get("resumed") is True:
    print("ERR " + json.dumps(err, sort_keys=True))
elif not (isinstance(wifi, dict) and wifi.get("resumed") is True):
    print("NOWIFI " + json.dumps(wifi, sort_keys=True))
else:
    print("OK " + json.dumps(wifi, sort_keys=True))' 2>/dev/null || true)"
    [ -n "$r" ] && break
    sleep 0.5
  done
  case "$r" in
    OK\ *) echo "hpm477: resumed past the Wi-Fi start (firmware.wifi_started ${r#OK })" >&2 ;;
    NOWIFI\ *) echo "hpm477: WARNING: the resumed unit shows no firmware.wifi_started with resumed: true (${r#NOWIFI }): checkpoint $CKPT was made before the Wi-Fi start or by a harness before station-9, so every resume goes through that start (the 49's moment) again; remake it: $SELF checkpoint" >&2 ;;
    ERR\ *)
      echo "hpm477: WARNING: the resumed unit shows firmware.error with resumed: true (${r#ERR }): checkpoint $CKPT was saved past a firmware assert and resumes a firmware that does nothing; power-cycling to a cold boot. Remake it: $SELF checkpoint" >&2
      return 1
      ;;
    *) echo "hpm477: WARNING: /api/state did not answer after the resume; firmware.wifi_started and firmware.error not checked" >&2 ;;
  esac
  return 0
}

# The power cycle, counted like a crash. 0 = done, 1 = refused by the limit.
# A halt that a checkpoint carried (`resumed: true`) comes back at every resume
# of it: that power cycle is a cold boot ($COLD_NEXT).
halt_cycle() { # $1 = the error record (JSON)
  local now n ev cls
  ev="$(keep_evidence "$1")"
  cls="$(printf '%s' "$1" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("class") or "?")')"
  if printf '%s' "$1" | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("resumed") is True else 1)'; then
    echo "hpm477 watchdog: WARNING: the halt came with the checkpoint (resumed: true): the power cycle cold-boots; remake it: $SELF checkpoint" >&2
    touch "$COLD_NEXT"
  fi
  now="$(date +%s)"
  touch "$DOWN_LOG"
  n="$(awk -v t=$((now - DOWN_WINDOW_S)) '$1 >= t' "$DOWN_LOG" | wc -l)"
  if [ "$n" -ge "$DOWN_MAX" ]; then
    echo "hpm477 watchdog: START LIMIT: the firmware halted ($cls; $ev) and the unit went down $n times in ${DOWN_WINDOW_S}s; leaving it" >&2
    return 1
  fi
  echo "$now" >>"$DOWN_LOG"
  if [ -n "$BINDS_TO" ]; then
    echo "hpm477 watchdog: the firmware halted ($cls; evidence $ev): power-cycling, restarting $BINDS_TO ($((n + 1)) of $DOWN_MAX in ${DOWN_WINDOW_S}s, $(basename "$DOWN_LOG"))" >&2
    systemctl restart --no-block "$BINDS_TO"
  else
    echo "hpm477 watchdog: the firmware halted ($cls; evidence $ev): power-cycling, relaunching the emulator (rig; $((n + 1)) of $DOWN_MAX)" >&2
    # Not from this unit: the relaunch stops the emulator unit, which ends this one (BindsTo).
    # shellcheck disable=SC2046 # one --setenv per line
    systemd-run --quiet --collect --no-block --unit "kh-$ID-relaunch-$now" $(env_args) /bin/bash "$SELF" start
  fi
  return 0
}

# Every HPM477_* setting of this run, for a unit started from here.
env_args() {
  local v
  while IFS= read -r v; do printf -- '--setenv=%s\n' "$v"; done < <(env | grep '^HPM477_' || true)
}

watch_loop() {
  local err
  while sleep "$WATCH_S"; do
    systemctl is-active --quiet "$SVC.service" || exit 0
    [ -e "$LAUNCHING" ] && continue
    # A front end that does not answer in time (curl 28, right after a start) is asked
    # again: under `set -e` that one answer used to end the watch for the whole run.
    err="$(halted_error)" || continue
    [ -n "$err" ] || continue
    halt_cycle "$err" || true
    exit 0
  done
}

# Started by the launcher once the unit is up.
start_watch() {
  systemctl stop "$WATCH_SVC.service" 2>/dev/null || true
  systemctl reset-failed "$WATCH_SVC.service" 2>/dev/null || true
  # shellcheck disable=SC2046 # one --setenv per line
  systemd-run --quiet --collect --unit "$WATCH_SVC" -p "BindsTo=$SVC.service" -p "After=$SVC.service" \
    -p Nice=10 -p MemoryMax=64M $(env_args) /bin/bash "$SELF" watch
}
