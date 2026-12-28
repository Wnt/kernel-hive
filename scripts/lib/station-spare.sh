#!/bin/bash
# station-spare.sh — a second machine, already booted, waiting to be the next one.
#
# For a station whose emulator has no checkpoint and boots for a minute or more. The
# launcher boots a spare in its own systemd unit, at the lowest CPU share, while the
# visitor uses the station. The spare is frozen at the rest scene: it costs its memory and
# no CPU. A reset throws the used machine away, thaws the spare and puts it in its place.
# mvs38, vax43bsd, multics and its use it (docs/guests/mvs38.md, "Reset and standby").
#
# SOURCE it from the station's launcher, after nspawn-unix-export.sh (installed at
# /usr/local/lib/station-spare.sh by the box-sync pair). The launcher sets
#   SPARE_TILE    the station
#   SPARE_BASE    its station dir; the spare lives in $SPARE_BASE/spare
#   SPARE_OWNER   the unit the spare is for: the spare ends when that unit is stopped
#   SPARE_ENV     the env file the spare starts with
#   SPARE_LOG     the name of the container's log
#   DISP SOCKDIR UIDBASE   its display, the host directory of its X socket, its uid base
# and calls, in this order
#   spare_mode "$1"          before the pidfile names are made: SPARE_MODE is `spare` when
#                            the launcher runs as `x11-runtime.sh --spare`, and M is the
#                            directory where the machine being booted keeps its files
#   spare_stamp <file>...    what the machine is made from; a changed one is not used
#   spare_swap <check>       in the station's own run, when the old machine is gone. 0: the
#                            spare is in its place and the launcher is done. 1: boot one.
#   spare_slot               a container name (MACHINE) and socket dir (SOCKDIR) of its own
#   spare_onx <command>      an X client on the machine being booted
#   spare_rest               when the rest scene is up and the pidfiles are written. In the
#                            station's run it starts the spare. In the spare's it lets a
#                            reset take the machine; spare_keep then freezes it and waits.
# <check> is a function: is the thawed spare at its rest scene? spare_same_screen compares
# the picture with the one spare_rest saw. After a long freeze it is asked 3 s after the thaw.
#
# $SPARE_BASE/spare holds unit, stamp, state (building | ready), lit, and the launcher's own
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
  local unit pid sup cg mine pids p end frozen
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
  # A guest acts on the time it lost only once it runs: MVS cancelled its session a second
  # after the check had seen the menu (2026-12-28).
  frozen="$(stat -c %Y "$SPARE_DIR/frozen" 2>/dev/null || date +%s)"
  if [ $(($(date +%s) - frozen)) -ge "${SPARE_SETTLE_AFTER_S:-600}" ]; then
    spare_say "frozen for $(($(date +%s) - frozen)) s; letting it settle"
    sleep 3
  fi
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
    : >"$SPARE_DIR/frozen"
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

spare_mode() {
  SPARE_MODE=''
  M="$SPARE_BASE"
  [ "${1:-}" = --spare ] || return 0
  SPARE_MODE=spare
  # shellcheck disable=SC2034 # the launcher's
  M="$SPARE_DIR"
  SPARE_UNIT="$(basename "$(spare_cgroup "$$")")"
}

# The files by content, the directories and the disks by size and time.
spare_stamp() {
  local f
  SPARE_STAMP="$(for f in "$SPARE_ENV" "$@"; do
    if [ -f "$f" ] && [ "$(stat -c %s "$f")" -lt 1000000 ]; then
      sha256sum "$f"
    else
      stat -c '%n %s %Y' "$f" 2>/dev/null || true
    fi
  done | sha256sum | cut -d' ' -f1)"
}

# spare_mine — of the emulator pids on stdin, those of the machine this run is about: both
# machines run the same file, and neither run may touch the other's.
spare_mine() {
  local p w
  while read -r p; do
    if spare_owns "$p"; then w=spare; else w=''; fi
    [ "$w" != "$SPARE_MODE" ] || echo "$p"
  done
}

# Every machine has the same display number inside its container, so a command for one
# machine sees that machine's socket dir as /tmp/.X11-unix, in a mount namespace of its own.
spare_onx() {
  # shellcheck disable=SC2016 # expanded by the inner shell
  unshare -m --propagation private sh -c 'mount --bind "$1" /tmp/.X11-unix && shift && exec "$@"' sh "$SOCKDIR" "$@"
}

# What the station publishes: a symlink to the X socket of the machine in use.
spare_show() { # $1 its socket dir
  local sock="/tmp/.X11-unix/X${DISP#:}"
  if [ -e "$sock" ] && [ ! -L "$sock" ]; then
    echo "$SPARE_TILE: $sock exists and is not our symlink — display $DISP is someone else's" >&2
    return 1
  fi
  mkdir -p /tmp/.X11-unix
  ln -sfn "$1/X${DISP#:}" "$sock"
}

# Lit pixels of the machine's screen.
spare_lit() {
  spare_onx xwd -display "$DISP" -root -silent 2>/dev/null |
    convert xwd:- -colorspace Gray -threshold 25% -format '%[fx:int(mean*w*h)]' info: 2>/dev/null || echo 0
}

# A cursor is on or off; a banner, a line or a blank screen is more than that.
spare_same_screen() {
  local want got
  want="$(cat "$SPARE_DIR/lit" 2>/dev/null || echo 0)"
  # shellcheck disable=SC2034 # a counter
  for i in 1 2 3 4 5 6; do
    got="$(spare_lit)"
    [ "$want" -gt 0 ] && [ "$got" -ge $((want - 300)) ] && [ "$got" -le $((want + 300)) ] && return 0
    sleep 0.25
  done
  spare_say "its screen has $got lit pixels, and had $want"
  return 1
}

spare_next() {
  spare_start "$(readlink -f "$0")" ||
    echo "$SPARE_TILE: WARNING — no spare was started; the next reset is a cold boot" >&2
}

spare_swap() { # $1 check
  local f sockdir="$SOCKDIR"
  rm -rf "$SPARE_BASE"/work.old.*
  [ ! -e "$SPARE_BASE/work" ] || mv "$SPARE_BASE/work" "$SPARE_BASE/work.old.$$"
  SOCKDIR="$(cat "$SPARE_DIR/sockdir" 2>/dev/null || echo "$sockdir")"
  if ! spare_take "$1"; then
    SOCKDIR="$sockdir"
    rm -rf "$SPARE_BASE"/work.old.*
    return 1
  fi
  # Renames: the container's binds and the log stay with their inodes, and kh-prints
  # reads work/ by its path and follows no symlink.
  for f in work "$SPARE_LOG" nspawn.pid xvfb.pid sockdir mame.pid; do
    mv "$SPARE_DIR/$f" "$SPARE_BASE/$f"
  done
  spare_show "$SOCKDIR" || exit 1
  spare_taken
  spare_say "emulator $(cat "$SPARE_BASE/mame.pid") on $DISP is the spare, at its rest scene"
  spare_next
  rm -rf "$SPARE_BASE"/work.old.* &
}

# Two machines can be up at once: the second takes the other name and socket dir.
spare_slot() {
  # Let the visitor who has just come have the box first.
  [ "$SPARE_MODE" != spare ] || sleep "${SPARE_DELAY_S:-10}"
  MACHINE="kh-$SPARE_TILE"
  if [ -n "$(nspawn_live_pids "$MACHINE")" ]; then
    MACHINE="$MACHINE-b"
    SOCKDIR="$SOCKDIR-b"
  fi
  mkdir -p "$SOCKDIR"
  chown "$UIDBASE:$UIDBASE" "$SOCKDIR"
  chmod 1777 "$SOCKDIR"
  rm -f "$SOCKDIR/X${DISP#:}"
  echo "$SOCKDIR" >"$M/sockdir"
  [ "$SPARE_MODE" = spare ] || spare_show "$SOCKDIR"
}

# The daemon freezes the emulator when nobody is here (SH_IDLE_PAUSE_*). The launcher does
# not: after a quick reset the visitor is back long before a delayed freeze would land.
spare_rest() {
  if [ "$SPARE_MODE" != spare ]; then
    spare_next
    exit 0
  fi
  spare_lit >"$SPARE_DIR/lit"
  spare_ready
}
