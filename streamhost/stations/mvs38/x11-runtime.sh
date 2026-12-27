#!/bin/bash
# =============================================================================
# stations/mvs38/x11-runtime.sh — launcher for the MVS 3.8j station, CONTAINED.
# Started by ensure-station-x11.sh inside the streamhost@mvs38 BindsTo scope.
#
# IBM OS/VS2 MVS 3.8j (1981 service level) on an emulated IBM System/370 under
# Hercules, packaged as the TK5 distribution. No QEMU, no MAME, no checkpoint:
# the exhibit is a mainframe emulator plus one 3270 terminal.
#
# RESET. An IPL and the logon take over a minute, so a second machine boots while
# the visitor uses this one and waits frozen at the ISPF menu; a reset puts it in
# the first one's place (scripts/lib/station-spare.sh). With no spare this script
# boots one from the pristine TK5 DASD volumes, as it does for the spare itself,
# when it runs as `x11-runtime.sh --spare` in the spare's own unit.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md, the proven
# medley/vision/lisa/perq/vax43bsd shape): Hercules, Xvfb and the visitor's
# x3270 all run inside a systemd-nspawn container — own PID/mount/IPC/UTS/user
# namespaces, --private-users so root inside is host uid MVS38_UIDBASE,
# --private-network so Hercules' stock CNSLPORT 3270 and its HTTP port 8038
# bind the CONTAINER's loopback and claim nothing on the host,
# --volatile=overlay throwaway root over a minimal Debian tree, the TK5 tree
# and the container rootfs bound READ-ONLY at their host paths, work/ the only
# writable bind, CAP_SYS_ADMIN & friends dropped, mount syscalls filtered,
# no-new-privileges. MVS 3.8j is 1981 software with no security model worth the
# name — the containment, not the guest, is the security boundary.
#
# The X socket lives in a host directory bound over the container's
# /tmp/.X11-unix, with /tmp/.X11-unix/X<n> on the host a symlink to it, so
# capture (SH_CAPTURE=x11), XTEST input, `labctl shot` and xdotool are unchanged.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   the Hercules HOST-visible pid — the daemon SIGSTOP/SIGCONTs it
#   xvfb.pid   the container's Xvfb, host pid
#   nspawn.pid the systemd-nspawn supervisor (reaped so no container lingers)
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${MVS38_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${MVS38_ASSETS:-/data/vms/streamhost/assets/$TILE}"
GEOM="${MVS38_GEOM:-1024x768}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
PORT="${MVS38_PORT:-3270}"
ROOTFS="${MVS38_ROOTFS:-$ASSETS/rootfs}"
UIDBASE="${MVS38_UIDBASE:-2097152}"
SOCKDIR="${MVS38_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
MACHINE="kh-$TILE"
TK5="$ASSETS/tk5"
BIN="$TK5/hercules/linux/64/bin/hercules"
HERE="$(dirname "$(readlink -f "$0")")"
INNER="$HERE/nspawn-inner.sh"
SHARED="$HERE/shared-terminal-runtime.sh"
SESSION="$HERE/x3270-session.sh"
LOGO="$HERE/herclogo.txt"
PASSFILE="${MVS38_TSO_PASS_FILE:-$ASSETS/tso.pass}"
M="$BASE" # where the machine being booted keeps its files
MODE=''
if [ "${1:-}" = --spare ]; then
  M="$BASE/spare"
  MODE=spare
fi
PIDFILE="$M/mame.pid" # the x11-runtime pidfile name, not a MAME claim
XPIDFILE="$M/xvfb.pid"
NPIDFILE="$M/nspawn.pid"
XSOCK="/tmp/.X11-unix/X${DISP#:}"
WINTITLE="${MVS38_WINTITLE:-MVS 3.8j}"
FONT="${MVS38_FONT:-3270-20}"
MVS38_FONT_FILE="$FONT.pcf.gz"

# The TK5 zip carries NO exec bits (docs/lab/MVS38-WAVE.md): after `unzip`,
# hercules and every TK5 script is mode 0644 and the first launch dies with
# "Permission denied". The builder chmods them; this is the guard that the
# staged tree really did get that treatment.
[ -x "$BIN" ] || {
  echo "mvs38[$TILE]: no executable Hercules at $BIN (TK5 zip ships mode 0644 — the builder must chmod +x)" >&2
  exit 1
}
[ -f "$TK5/conf/tk5.cnf" ] || {
  echo "mvs38[$TILE]: no TK5 config at $TK5/conf/tk5.cnf" >&2
  exit 1
}
[ -f "$TK5/dasd/tk5res.390" ] || {
  echo "mvs38[$TILE]: no MVSRES volume at $TK5/dasd/tk5res.390" >&2
  exit 1
}
[ -x "$ROOTFS/usr/bin/x3270" ] || {
  echo "mvs38[$TILE]: no container rootfs at $ROOTFS" >&2
  exit 1
}
# xfonts-x3270-misc is a *Recommends* of x3270 and debootstrap --variant=minbase
# skips Recommends, so this tree can look complete and still have no 3270 font
# at all — x3270 then dies at startup (docs/lab/MVS38-WAVE.md).
[ -f "$ROOTFS/usr/share/fonts/X11/misc/$MVS38_FONT_FILE" ] || {
  echo "mvs38[$TILE]: no 3270 fonts in $ROOTFS (install xfonts-x3270-misc explicitly)" >&2
  exit 1
}
for f in "$INNER" "$SHARED" "$SESSION" "$LOGO"; do
  [ -f "$f" ] || {
    echo "mvs38[$TILE]: missing $f" >&2
    exit 1
  }
done

# shellcheck source=/dev/null
. /usr/local/lib/nspawn-unix-export.sh || {
  echo "mvs38[$TILE]: /usr/local/lib/nspawn-unix-export.sh missing — box-deploy --apply installs it" >&2
  exit 1
}
# The spare is made from the same scripts, settings and disks as the station, or not used.
SPARE_TILE="$TILE"
SPARE_BASE="$BASE"
SPARE_OWNER="${MVS38_SPARE_OWNER:-streamhost@$TILE.service}"
SPARE_ENV="${MVS38_SPARE_ENV:-$BASE/station.env}"
SPARE_STAMP="$({
  cat "$0" "$INNER" "$SHARED" "$SESSION" "$LOGO" "$SPARE_ENV" "$PASSFILE" 2>/dev/null || true
  stat -c '%n %s %Y' "$TK5"/dasd/* "$TK5"/conf/* "$TK5"/scripts/* "$BIN" "$ROOTFS" "$ROOTFS/usr/bin"
} | sha256sum | cut -d' ' -f1)"
# shellcheck source=/dev/null
. "${MVS38_SPARE_LIB:-/usr/local/lib/station-spare.sh}" || {
  echo "mvs38[$TILE]: /usr/local/lib/station-spare.sh missing — box-deploy --apply installs it" >&2
  exit 1
}

# --- reap: Hercules by exe (scoped to this station's asset dir, which is bound
# at its host path inside the container so /proc/<pid>/exe agrees), then any
# supervisor left over. SIGCONT before TERM — a SIGSTOPped emulator never
# handles TERM. Refuse to start over a survivor.
#
# Resolve by /proc/<pid>/exe (AGENTS.md rule 5 — never a cmdline grep), but in
# ONE fork instead of one `readlink` per pid. MEASURED 2026-09-20 on a loaded
# box: the per-pid loop cost 13.4 s per scan at 1322 PIDs, the launcher calls it
# once to reap and once per wait iteration, and the unit's 90 s start-pre
# timeout then killed every restart (the medley incident in
# docs/lab/MVS38-WAVE.md). `find -lname` matches the same symlink target,
# including a "... (deleted)" exe, in ~0.05 s.
station_vm_pids() {
  find /proc -mindepth 2 -maxdepth 2 -name exe -lname "$TK5/hercules/*" \
    -printf '%h\n' 2>/dev/null |
    sed 's#^/proc/##' |
    grep -E '^[0-9]+$' |
    grep -vx "$$" |
    while read -r p; do
      # The spare's Hercules runs the same file: each machine sees only its own.
      if spare_owns "$p"; then w=spare; else w=''; fi
      [ "$w" != "$MODE" ] || echo "$p"
    done || true
}
pidfile_alive() { # $1 pidfile $2 expected exe basename
  local p exe
  p="$(cat "$1" 2>/dev/null || true)"
  case "$p" in '' | *[!0-9]*) return 1 ;; esac
  exe="$(readlink "/proc/$p/exe" 2>/dev/null)" || return 1
  [ "$(basename "${exe% (deleted)}")" = "$2" ] && printf '%s\n' "$p"
}
reap_previous() {
  local p
  for p in $(station_vm_pids); do
    kill -CONT "$p" 2>/dev/null || true
    kill -TERM "$p" 2>/dev/null || true
  done
  for _ in $(seq 1 40); do
    [ -z "$(station_vm_pids)" ] && break
    sleep 0.25
  done
  for p in $(station_vm_pids); do
    kill -CONT "$p" 2>/dev/null || true
    kill -KILL "$p" 2>/dev/null || true
  done
  if p="$(pidfile_alive "$NPIDFILE" systemd-nspawn)"; then
    for _ in $(seq 1 20); do
      kill -0 "$p" 2>/dev/null || break
      sleep 0.25
    done
    kill -0 "$p" 2>/dev/null && kill -TERM "$p" 2>/dev/null || true
  fi
  # The unix-export mount nspawn leaves behind is cleared by nspawn_export_clear
  # just before the nspawn line (scripts/lib/nspawn-unix-export.sh).
  sleep 0.5
  [ -z "$(station_vm_pids)" ]
}

# --- what the station publishes: the X socket of the machine in use.
show_machine() { # $1 its socket dir
  if [ -e "$XSOCK" ] && [ ! -L "$XSOCK" ]; then
    echo "mvs38[$TILE]: $XSOCK exists and is not our symlink — display $DISP is someone else's" >&2
    return 1
  fi
  mkdir -p /tmp/.X11-unix
  ln -sfn "$1/X${DISP#:}" "$XSOCK"
}

# Every machine has the same display number inside its container, so a command for
# one machine sees that machine's socket dir as /tmp/.X11-unix, in a mount namespace
# of its own.
onx() {
  # shellcheck disable=SC2016 # expanded by the inner shell
  unshare -m --propagation private sh -c 'mount --bind "$1" /tmp/.X11-unix && shift && exec "$@"' sh "$SOCKDIR" "$@"
}

next_spare() {
  spare_start "$HERE/x11-runtime.sh" ||
    echo "mvs38[$TILE]: WARNING — no spare was started; the next reset is a cold IPL" >&2
}

# The spare was at the ISPF menu when it was frozen. Is it still, now that it runs?
spare_at_menu() {
  local h
  h="$(cat "$BASE/spare/mame.pid")"
  # shellcheck disable=SC2034 # a counter
  for i in 1 2 3; do
    timeout 5 nsenter -t "$h" -m -p -u -i -n -- x3270if -t "${MVS38_SCRIPT_PORT:-4001}" 'Ascii()' 2>/dev/null |
      grep -q 'ISPF primary option menu' && return 0
    sleep 0.5
  done
  return 1
}

if [ "$MODE" != spare ]; then
  # Stop the previous container cleanly (init SIGKILLed, nspawn then unmounts its own
  # unix-export), and record its init for the sweep below. scripts/lib/nspawn-unix-export.sh.
  PREV_INIT="$(nspawn_init_pids "$(cat "$NPIDFILE" 2>/dev/null || true)")"
  nspawn_stop_container "$(cat "$NPIDFILE" 2>/dev/null || true)" || true
  reap_previous || {
    echo "mvs38[$TILE]: previous Hercules still alive after SIGKILL:" \
      "$(station_vm_pids | tr '\n' ' ')— refusing to start a second one" >&2
    exit 1
  }
  rm -f "$PIDFILE" "$XPIDFILE" "$NPIDFILE"
  # shellcheck disable=SC2086 # PREV_INIT is a pid list
  nspawn_sweep_init $PREV_INIT || exit 1
  rm -rf "$BASE"/work.old.*
  [ ! -e "$BASE/work" ] || mv "$BASE/work" "$BASE/work.old.$$"

  if spare_take spare_at_menu; then
    # Renames: the container's binds and the log stay with their inodes, and kh-prints
    # reads work/ by its path and follows no symlink.
    for f in work mvs38.log nspawn.pid xvfb.pid sockdir mame.pid; do
      mv "$BASE/spare/$f" "$BASE/$f"
    done
    show_machine "$(cat "$BASE/sockdir")" || exit 1
    spare_taken
    echo "mvs38[$TILE]: hercules=$(cat "$PIDFILE") nspawn=$(cat "$NPIDFILE") display=$DISP (the spare, at the ISPF menu)"
    next_spare
    rm -rf "$BASE"/work.old.* &
    exit 0
  fi
  rm -rf "$BASE"/work.old.*
else
  SPARE_UNIT="$(basename "$(spare_cgroup "$$")")"
  # Let the visitor who has just come have the box first.
  sleep "${MVS38_SPARE_DELAY_S:-10}"
fi

# Two machines can be up at once: the second takes the other name and socket dir.
if [ -n "$(nspawn_live_pids "$MACHINE")" ]; then
  MACHINE="$MACHINE-b"
  SOCKDIR="$SOCKDIR-b"
fi

# --- host side of the X socket dir, owned by the container's root.
mkdir -p "$SOCKDIR"
chown "$UIDBASE:$UIDBASE" "$SOCKDIR"
chmod 1777 "$SOCKDIR"
rm -f "$SOCKDIR/X${DISP#:}"
echo "$SOCKDIR" >"$M/sockdir"
[ "$MODE" = spare ] || show_machine "$SOCKDIR" || exit 1

# --- pristine per-launch state. work/tk5 is a HYBRID tree: the inert 254 MB of
# it (the Hercules build, the docs, the optional Packages) are SYMLINKS into the
# read-only bind, and only what MVS actually writes is copied. The copy is the
# 270 MB of DASD volumes, and on this ZFS it is a block clone — MEASURED
# 2026-09-20: `cp -a` of dasd/ is ~1.2 s and costs no space
# (zpool feature@block_cloning = active). That is the whole reset cost.
rm -rf "$M/work"
mkdir -p "$M/work/tk5"
# read-only by nature: nothing under these is written by a running MVS.
for d in hercules doc Packages jcl ctca_demo local_scripts; do
  [ -e "$TK5/$d" ] && ln -sfn "$TK5/$d" "$M/work/tk5/$d"
done
# herclogo.txt is OURS, not TK5's. Hercules paints this file on a 3270 the
# moment it connects and before the guest writes anything, and the stock TK5
# copy fills the top of it with $(VERSION), $(HOSTNAME), $(HOSTOS),
# $(HOSTARCH), $(HOSTNUMCPUS) and $(LPARNAME) — the emulator's version and the
# LABHOST's name, kernel and core count, on the museum's own framebuffer. The
# committed replacement keeps TK5's artwork and credits and the two facts that
# belong to the emulated machine (device number and subchannel), and states
# nothing about the host.
install -m 0444 "$LOGO" "$M/work/tk5/herclogo.txt"
# written by MVS, by JES2 or by the TK5 scripts — real copies, every launch.
for d in dasd log prt pch rdr tape conf scripts local_conf unattended; do
  [ -e "$TK5/$d" ] && cp -a "$TK5/$d" "$M/work/tk5/$d"
done
# The guest gets no Hercules command interface (DIAGNOSE 8); TK5 ships it on.
sed -i 's/^DIAG8CMD .*/DIAG8CMD DISABLE/' "$M/work/tk5/conf/tk5.cnf"
grep -qx 'DIAG8CMD DISABLE' "$M/work/tk5/conf/tk5.cnf" || {
  echo "mvs38[$TILE]: tk5.cnf has no DIAG8CMD line to turn off" >&2
  exit 1
}
# The line printer, 3211 at 002 (docs/guests/mvs38.md, "Printing"). TK5 gives it
# class X only and sends class A, which most jobs and all of TSO print on, to a
# 1403. The 3211 takes both, and the 1403 is drained. JES2 asks the operator to
# set the printer up for its first job and whenever a job wants another form or
# train, and prints nothing until told `$S`: HAO is the operator who says it.
# TK5 runs local.rc when MVS and JES2 are up. The console holds ONE line: a second
# one typed before MVS has read the first replaces it (MEASURED 2026-12-26), so
# each has its pause, and all are typed twice, which changes nothing.
# shellcheck disable=SC2016 # the dollar is JES2's
{
  printf '%s\n' 'hao tgt HASP190.*PRINTER3' 'hao cmd /$SPRT3'
  for _ in 1 2; do
    printf 'pause 2\n%s\n' '/$TPRT3,Q=AX' '/$PPRT1'
  done
} >>"$M/work/tk5/scripts/local.rc"
chown -R "$UIDBASE:$UIDBASE" "$M/work"
chmod -R u+rwX "$M/work/tk5/dasd" "$M/work/tk5/log" "$M/work/tk5/prt" \
  "$M/work/tk5/pch" "$M/work/tk5/rdr" "$M/work/tk5/tape"
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$INNER" "$M/work/nspawn-inner.sh"
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$SHARED" "$M/work/shared-terminal-runtime.sh"
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$SESSION" "$M/work/x3270-session.sh"
# The TSO password is box-local and NEVER in the repository (the playbook's
# rule: no real credential in tracked source, docs, screenshots or logs). With
# no such file the station still comes up — x3270-session.sh leaves the
# terminal at the VTAM screen and says so — so a fresh clone is degraded, not
# broken.
if [ -s "$PASSFILE" ]; then
  install -m 0600 -o "$UIDBASE" -g "$UIDBASE" "$PASSFILE" "$M/work/tso.pass"
else
  echo "mvs38[$TILE]: no TSO password at $PASSFILE — the exhibit will rest on the" \
    "VTAM screen instead of the ISPF primary option menu" >&2
fi

# Wait out nspawn's asynchronous unix-export teardown, force-clear a stale mount, and
# refuse if a live container holds the name (scripts/lib/nspawn-unix-export.sh).
nspawn_export_clear "$MACHINE" || exit 1

nohup systemd-nspawn \
  --quiet --register=no --keep-unit --as-pid2 \
  --machine="$MACHINE" --uuid="$(printf '%032x' "$UIDBASE")" \
  --directory="$ROOTFS" --volatile=overlay \
  --private-users="$UIDBASE:65536" --private-users-ownership=off \
  --private-network \
  "${NSPAWN_HARDEN_ARGS[@]}" \
  --bind-ro="$TK5" \
  --bind="$M/work:/work" \
  --bind="$SOCKDIR:/tmp/.X11-unix" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=MVS38_ASSETS="$ASSETS" \
  --setenv=MVS38_GEOM="$GEOM" \
  --setenv=MVS38_PORT="$PORT" \
  --setenv=MVS38_FONT="$FONT" \
  --setenv=MVS38_MODEL="${MVS38_MODEL:-3279-2-E}" \
  --setenv=MVS38_WINTITLE="$WINTITLE" \
  --setenv=MVS38_READY_TIMEOUT_S="${MVS38_READY_TIMEOUT_S:-420}" \
  --setenv=HOME=/work --setenv=TERM=vt100 \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$M/mvs38.log" 2>&1 </dev/null &
echo $! >"$NPIDFILE"
nspawn_limit_userns "$(cat "$NPIDFILE")" || exit 1

# MVS 3.8j reaches `IKT005I TCAS IS INITIALIZED` — the point at which TSO will
# accept a logon — 47 s after Hercules exec (MEASURED 2026-09-20, box at load
# 139). The CNSLPORT listener is open at +8 s and means nothing; see
# docs/lab/record-wave/shared-terminal-runtime.sh finding 1. Wait on the real
# things: the Hercules pid, the X socket, and the 3270 window actually mapped —
# never on a guessed sleep.
HPID=""
for _ in $(seq 1 "${MVS38_LAUNCH_TIMEOUT_S:-480}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    echo "mvs38[$TILE]: container died at launch — tail of mvs38.log:" >&2
    tail -40 "$M/mvs38.log" >&2
    tail -60 "$M/work/emulator.log" 2>/dev/null >&2 || true
    exit 1
  }
  HPID="$(station_vm_pids | head -1)"
  if [ -n "$HPID" ] && [ -S "$SOCKDIR/X${DISP#:}" ] &&
    onx xwininfo -root -tree -display "$DISP" 2>/dev/null | grep -q "$WINTITLE"; then
    break
  fi
  HPID=""
  sleep 1
done
[ -n "$HPID" ] || {
  echo "mvs38[$TILE]: no 3270 window — tail of mvs38.log:" >&2
  tail -40 "$M/mvs38.log" >&2
  tail -60 "$M/work/emulator.log" 2>/dev/null >&2 || true
  exit 1
}

# --- focus, and wait for the VTAM screen to actually paint.
#
# No window manager runs in the container, so X input focus is PointerRoot and
# keystrokes reach x3270 only while the pointer happens to be over it. The
# daemon drives this station with XTEST keys and never moves a pointer (there is
# none in the exhibit), so without an explicit XSetInputFocus a visitor's typing
# would land on the root window and vanish. `xdotool windowfocus` pins it once,
# for good. [PROVEN on vax43bsd 2026-09-20, same container shape.]
#
# Unlike a getty on a tty line, VTAM PUSHES its logon panel to a 3270 the
# instant the session binds, so no wake keystroke is needed. What IS needed is
# the proof that the panel arrived: bring-up gates on the lit-pixel count
# settling above an empty-screen floor, so the station never reports ready on a
# black 3270.
export DISPLAY="$DISP"
nlit() {
  onx xwd -display "$DISP" -root -silent 2>/dev/null |
    convert xwd:- -colorspace Gray -threshold 25% -format '%[fx:int(mean*w*h)]' info: 2>/dev/null || echo 0
}
WIN="$(onx xdotool search --name "$WINTITLE" 2>/dev/null | head -1 || true)"
if [ -n "$WIN" ]; then
  # The window is in the tree before it is viewable, and X refuses focus to a
  # window that is not viewable. Repeat until the server reports the focus here.
  focused=0
  for _ in $(seq 1 40); do
    onx xdotool windowfocus "$WIN" 2>/dev/null || true
    [ "$(onx xdotool getwindowfocus 2>/dev/null || true)" = "$WIN" ] && focused=1 && break
    sleep 0.25
  done
  [ "$focused" = 1 ] ||
    echo "mvs38[$TILE]: WARNING — the terminal has no X focus; typing may vanish" >&2
  # Centre it. x3270 sizes itself from the 3270 font — a 24x80 screen in
  # 3270-20 is not a size the launcher can predict — and with no window manager
  # in the container nothing else will place it, so it would otherwise sit at
  # +0+0 with the black root filling the bottom right of every frame.
  read -r WW WH < <(onx xdotool getwindowgeometry --shell "$WIN" 2>/dev/null |
    sed -n 's/^WIDTH=//p;s/^HEIGHT=//p' | paste -sd' ')
  if [ -n "${WW:-}" ] && [ -n "${WH:-}" ]; then
    RW="${GEOM%x*}"
    RH="${GEOM#*x}"
    X=$(((RW - WW) / 2))
    Y=$(((RH - WH) / 2))
    [ "$X" -lt 0 ] && X=0
    [ "$Y" -lt 0 ] && Y=0
    onx xdotool windowmove "$WIN" "$X" "$Y" 2>/dev/null || true
    echo "mvs38[$TILE]: 3270 window ${WW}x${WH} centred at +${X}+${Y} on $GEOM"
  fi
fi
# TWO INDEPENDENT GATES, and they are deliberately NOT the same check.
#
#  * work/logon.ok is the IDENTITY gate. x3270-session.sh writes it only after
#    x3270's own Ascii() shows `ISPF primary option menu` — the destination,
#    read out of the 3270 data stream, where one screen is distinguishable
#    from the next.
#  * the lit-pixel floor is the FRAMEBUFFER gate: proof that the X root this
#    station publishes actually carries a painted screen, and not that the
#    logon merely happened somewhere the visitor cannot see.
#
# The floor is NOT a second identity check, because on this station a pixel
# count cannot be one. MEASURED 2026-09-20 on this display:
#     ISPF primary option menu   32512
#     Hercules device logo       27811   <- only 17% below the destination
#     blank 3270 + a message      5747..6575
#     BLANK 3270 under x3270's menu bar  25765
# That last line is the first build of this station: a 6000-px floor passed
# with 25765 lit pixels that were entirely File/Options MENU BAR over a
# completely blank 3270 — the "landed, then showed a black screen" failure.
# A floor of 20000 separates any painted screen from every blank one by more
# than 3x, and logon.ok is what says WHICH painted screen it is. The bad frame
# above would still clear the floor; it would never have had logon.ok.
FLOOR="${MVS38_PANEL_LIT_PX:-20000}"
got=0
prev=-1
same=0
for _ in $(seq 1 "${MVS38_PANEL_TRIES:-600}"); do
  sleep 0.5
  [ -f "$M/work/logon.ok" ] || continue
  got="$(nlit)"
  if [ "$got" -ge "$FLOOR" ]; then
    if [ "$got" = "$prev" ]; then
      same=$((same + 1))
      [ "$same" -ge 4 ] && break
    else
      same=0
    fi
  fi
  prev="$got"
done
if [ "$got" -ge "$FLOOR" ]; then
  echo "mvs38[$TILE]: ISPF primary option menu on the framebuffer ($got lit px, floor $FLOOR)"
else
  echo "mvs38[$TILE]: WARNING — the rest scene is not the ISPF menu (lit px $got," \
    "wanted $FLOOR; logon.ok $([ -f "$M/work/logon.ok" ] && echo present || echo absent))" >&2
fi

echo "$HPID" >"$PIDFILE"
XV=""
for d in /proc/[0-9]*; do
  p="${d#/proc/}"
  [ "$(readlink "/proc/$p/ns/pid" 2>/dev/null)" = "$(readlink "/proc/$HPID/ns/pid" 2>/dev/null)" ] || continue
  case "$(readlink "/proc/$p/exe" 2>/dev/null)" in */Xvfb) XV="$p" ;; esac
done
[ -n "$XV" ] && echo "$XV" >"$XPIDFILE"
echo "mvs38[$TILE]: hercules=$HPID xvfb=${XV:-?} nspawn=$(cat "$NPIDFILE") display=$DISP geom=$GEOM cnslport=$PORT uidbase=$UIDBASE (contained relaunch from the pristine TK5 DASD)"

# The daemon freezes Hercules when nobody is here (SH_IDLE_PAUSE_*); this script does not:
# after a quick reset the visitor is back long before a delayed freeze would land.
if [ "$MODE" != spare ]; then
  next_spare
  exit 0
fi
# From here a reset may take this machine. It is frozen when scripts/local.rc has given
# the 3211 its classes, which happens about 50 s after TSO is up.
spare_ready
for _ in $(seq 1 120); do
  spare_waiting || exit 0
  [ "$(grep -c 'HASP000 .* Q=AX' "$M/work/emulator.log" 2>/dev/null || true)" != 2 ] || break
  sleep 1
done
grep -q 'HASP000 .* Q=AX' "$M/work/emulator.log" 2>/dev/null || ! spare_waiting ||
  echo "mvs38[$TILE]: WARNING — JES2 has not given the 3211 class A: most jobs will not print on it" >&2
sleep 5
spare_keep
