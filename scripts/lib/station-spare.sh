#!/bin/bash
# station-spare.sh — a second machine, already booted, waiting to be the next one.
#
# For a station whose emulator has no checkpoint and boots for a minute or more. The
# launcher boots a spare in its own systemd unit, at the lowest CPU share, while the
# visitor uses the station. The spare is frozen at the rest scene: it costs its memory and
# no CPU. A reset throws the used machine away, thaws the spare and puts it in its place.
# mvs38 is the first user (docs/guests/mvs38.md, "Reset and standby").
#
# SOURCE it from the station's launcher, after nspawn-unix-export.sh (installed at
# /usr/local/lib/station-spare.sh by the box-sync pair). The launcher sets
#   SPARE_TILE    the station
#   SPARE_BASE    its station dir; the spare lives in $SPARE_BASE/spare
#   SPARE_OWNER   the unit the spare is for: the spare ends when that unit is stopped
#   SPARE_ENV     the env file the spare starts with
#   SPARE_STAMP   what the machine was built from; a spare with another stamp is thrown away
# and calls
#   spare_take <check>   0: a spare that passed <check> is thawed, belongs to the caller's
#                        own scope, and its files are to be moved out of $SPARE_BASE/spare.
#                        1: there is none; boot one. Waits for a spare that is still booting.
#   spare_taken          after the move: lets the spare's unit end
#   spare_start <launcher>   begins the next spare; returns at once
# and, when it is run as `<launcher> --spare` in the spare's unit:
#   spare_ready          the rest scene is up and the pidfiles are written: it can be taken
#   spare_waiting        0 while it has not been taken
#   spare_keep           freezes it, and returns when it has been taken
#
# $SPARE_BASE/spare holds unit, stamp, state (building | ready), and the launcher's own
# files with mame.pid (the emulator) and nspawn.pid (the container's supervisor).

SPARE_DIR="${SPARE_BASE:?}/spare"

spare_say() { echo "spare[${SPARE_TILE:?}]: $*"; }

# spare_cgroup <pid> — the unit cgroup a process is in, without nspawn's own subgroups.
spare_cgroup() {
  sed -n 's/^0:://p' "/proc/$1/cgroup" 2>/dev/null | sed 's#/\(payload\|supervisor\)\(/.*\)\{0,1\}$##'
}

# spare_owns <pid> — is this process part of a spare of this station?
spare_owns() { case "$(spare_cgroup "$1")" in */"kh-spare-$SPARE_TILE-"*.service) return 0 ;; *) return 1 ;; esac }

spare_active() { # $1 unit
  case "$(systemctl is-active "$1" 2>/dev/null)" in
    active | activating | reloading | deactivating) return 0 ;;
    *) return 1 ;;
  esac
}

# spare_drop — end the spare, whatever state it is in.
spare_drop() {
  local unit
  unit="$(cat "$SPARE_DIR/unit" 2>/dev/null || true)"
  # The container first: a supervisor killed with its unit leaves its mount behind.
  nspawn_stop_container "$(cat "$SPARE_DIR/nspawn.pid" 2>/dev/null || true)" || true
  case "$unit" in "kh-spare-$SPARE_TILE-"*) systemctl stop "$unit" 2>/dev/null || true ;; esac
  rm -rf "$SPARE_DIR"
}

spare_start() { # $1 launcher
  local unit
  unit="kh-spare-$SPARE_TILE-$(date +%s).service"
  spare_drop
  mkdir -m 0700 "$SPARE_DIR" || return 1
  printf '%s\n' "$unit" >"$SPARE_DIR/unit"
  printf '%s\n' "$SPARE_STAMP" >"$SPARE_DIR/stamp"
  echo building >"$SPARE_DIR/state"
  # KillSignal: a frozen emulator does not answer TERM.
  # MemoryPressureWatch: nspawn would watch this unit's cgroup, which goes away when the spare
  # is taken, and then spin on the dead file with a whole core (2026-12-28).
  systemd-run --quiet --collect --unit "$unit" --description "the next $SPARE_TILE, waiting" \
    -p EnvironmentFile="${SPARE_ENV:?}" -p CPUWeight=20 -p MemoryMax=1536M \
    -p KillSignal=SIGKILL -p OOMPolicy=stop -p MemoryPressureWatch=off \
    bash "$1" --spare || {
    rm -rf "$SPARE_DIR"
    return 1
  }
}

spare_take() { # $1 check
  local unit pid sup cg mine pids p end
  [ -f "$SPARE_DIR/unit" ] || return 1
  unit="$(cat "$SPARE_DIR/unit")"
  if [ "$(cat "$SPARE_DIR/stamp" 2>/dev/null)" != "$SPARE_STAMP" ]; then
    spare_say "the station has changed since the spare was made"
    spare_drop
    return 1
  fi
  if [ "$(cat "$SPARE_DIR/state" 2>/dev/null)" = building ] && spare_active "$unit"; then
    spare_say "the spare is still booting; waiting for it"
    systemctl set-property --runtime "$unit" CPUWeight=100 2>/dev/null || true
    end=$((SECONDS + 480))
    while [ "$(cat "$SPARE_DIR/state" 2>/dev/null)" = building ] && spare_active "$unit" &&
      [ "$SECONDS" -lt "$end" ]; do sleep 0.5; done
  fi
  pid="$(cat "$SPARE_DIR/mame.pid" 2>/dev/null || true)"
  sup="$(cat "$SPARE_DIR/nspawn.pid" 2>/dev/null || true)"
  if [ "$(cat "$SPARE_DIR/state" 2>/dev/null)" != ready ] || ! spare_active "$unit" ||
    [ -z "$pid" ] || [ -z "$sup" ] || ! spare_owns "$pid" || ! spare_owns "$sup"; then
    spare_say "no usable spare"
    spare_drop
    return 1
  fi
  kill -CONT "$pid"
  if ! "$1"; then
    spare_say "the spare is not at its rest scene"
    spare_drop
    return 1
  fi
  # Into the caller's scope, so that stopping the station stops this machine too.
  cg="$(spare_cgroup "$pid")"
  mine="$(spare_cgroup "$$")"
  pids="$(cat "/sys/fs/cgroup$cg/payload/cgroup.procs" "/sys/fs/cgroup$cg/supervisor/cgroup.procs" 2>/dev/null)"
  # Through the cgroup files: systemd's AttachProcessesToUnit wants Delegate= on the scope.
  for p in $pids; do
    echo "$p" >"/sys/fs/cgroup$mine/cgroup.procs" || true
    [ "$(spare_cgroup "$p")" = "$mine" ] || {
      spare_say "process $p of the spare did not move to $(basename "$mine")"
      spare_drop
      return 1
    }
  done
  return 0
}

spare_taken() { rm -rf "$SPARE_DIR"; }

spare_ready() { echo ready >"$SPARE_DIR/state"; }
spare_waiting() { [ "$(cat "$SPARE_DIR/unit" 2>/dev/null)" = "$SPARE_UNIT" ]; }

# The unit lives as long as the spare waits. It ends when the spare has been taken, and
# when the station has been stopped for a minute (a restart passes through `inactive`).
spare_keep() {
  local pid gone=0
  pid="$(cat "$SPARE_DIR/mame.pid" 2>/dev/null || true)"
  if [ -n "$pid" ] && spare_waiting && spare_owns "$pid"; then
    kill -STOP "$pid"
    spare_say "at rest and frozen (pid $pid)"
  fi
  while spare_waiting; do
    if spare_active "${SPARE_OWNER:?}"; then gone=0; else gone=$((gone + 1)); fi
    if [ "$gone" -ge 6 ]; then
      spare_say "$SPARE_OWNER is stopped; so is its spare"
      nspawn_stop_container "$(cat "$SPARE_DIR/nspawn.pid")" || true
      rm -rf "$SPARE_DIR"
      break
    fi
    sleep 10
  done
}
