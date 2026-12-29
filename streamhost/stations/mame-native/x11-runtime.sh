#!/bin/bash
# =============================================================================
# stations/mame-native/x11-runtime.sh — the SHARED launcher for host-native
# (de-bridged) MAME stations. Installed into each station dir by the emitter
# (`--x11-runtime-file $T/mame-native/x11-runtime.sh`) and started by
# ensure-station-x11.sh inside the streamhost@<tile> BindsTo scope.
#
# Despite the historical filename there is NO X here: MAME runs headless
# (SDL_VIDEODRIVER=dummy), publishes frames into $SH_SHM_PATH (drawshm),
# takes input on the ctlsock socket, and writes audio into a named FIFO the
# streamhost daemon clocks (the irix audio contract). The name is the
# contract with ensure-station-x11.sh, which knows SH_CAPTURE=shm means
# "liveness = pidfile + mapping", not an X socket.
#
# ALL per-station knobs come from station.env (the systemd EnvironmentFile,
# already loaded when ExecStartPre runs us):
#   SH_STATION           tile id == station dir name
#   SH_SHM_PATH          drawshm mapping ($BASE/fb.shm)
#   SH_MAMECTL_SOCK      ctlsock path ($BASE/ctl.sock)
#   SH_AUDIO_FIFO        audio FIFO ($BASE/audio.fifo); empty/unset = no audio
#   MAME_NATIVE_BIN      the host-native binary (assets/<tile>/mame-native/)
#   MAME_NATIVE_DRIVER   machine name
#   MAME_NATIVE_ROMS     rompath
#   MAME_NATIVE_GEOM     published surface (MAME_SHM_SIZE)
#   MAME_NATIVE_ARGS     extra flags, shell-quoted string (eval'd: the Dragon
#                        needs a literal empty argument, `-ext ""`)
#   MAME_NATIVE_DISK_TEMPLATE    "<src>:<dest> ..." — every disk the station
#                        mounts, copied fresh from an immutable template at
#                        each start (see below); -flopN/-hardN name the dest
#   MAME_NATIVE_DISK_BOX "<src>:<dest> ..." — diskettes that wait beside the
#                        machine, in no drive at the start. The media hook puts
#                        one in when the guest empties a drive (media-hook.sh)
#   MAME_NATIVE_DISK_ASK mac = put in the diskette the Macintosh asks for
#   MAME_NATIVE_STANDBY_DELAY_S  settle before the standby freeze (see below)
#   MAME_NATIVE_STANDBY_CLOCK    wall (default) | emulated: which clock the
#                        delay is counted on for a COLD boot (see below)
#   SH_IDLE_PAUSE_PIDFILE/_SECS  the daemon's freezer; also arms standby here
#   MAME_NATIVE_EXPORT   isolated only: more files or sockets MAME makes in the station
#                        dir that root's services open there (datarover: phone.sock)
#   MAME_NATIVE_BAKE     1 = cold start with sta/ writable, to SAVEST a checkpoint on
#                        a clone. By hand, never in a fixture.
#   SH_EMU_ISOLATION=1   start MAME through kh-emu-run: its own uid, no network,
#                        and of the station dir only $BASE/emu to write to
#                        (docs/lab/ISOLATION.md)
#
# RESET = RELAUNCH: if a pidfile-owned emulator is alive we KILL it (verified
# through /proc/<pid>/exe, never a name match) and start fresh; with a
# captured checkpoint ($BASE/sta/<driver>/golden.sta — the stored label lags
# by design, docs/GLOSSARY.md) the fresh start RESTORES it — the QEMU
# fleet's `-loadvm golden`, translated to MAME. MAME_NATIVE_CHECKPOINT=0
# opts a station out (drivers without MACHINE_SUPPORTS_SAVE).
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
# MAME_NATIVE_BASE moves the whole station dir (a sandbox proof of this very
# launcher); MAME_NATIVE_BIN must then be a PRIVATE copy outside assets/, or the
# reap sweep below takes the live station's emulator with it.
BASE="${MAME_NATIVE_BASE:-/data/vms/streamhost/stations/$TILE}"
BIN="${MAME_NATIVE_BIN:?MAME_NATIVE_BIN not set in station.env}"
DRIVER="${MAME_NATIVE_DRIVER:?MAME_NATIVE_DRIVER not set}"
ROMS="${MAME_NATIVE_ROMS:?MAME_NATIVE_ROMS not set}"
GEOM="${MAME_NATIVE_GEOM:-1024x768}"
SHM="${SH_SHM_PATH:-$BASE/fb.shm}"
CTL="${SH_MAMECTL_SOCK:-$BASE/ctl.sock}"
AFIFO="${SH_AUDIO_FIFO:-}"
PIDFILE="$BASE/mame.pid"

[ -x "$BIN" ] || {
  echo "mame-native[$TILE]: no binary at $BIN — run build-mame-native.sh $TILE" >&2
  exit 1
}

# TWO PROVEN LIVE-VIDEO BUGS ARE FIXED HERE, both found on 2026-08-17 after a
# binary swap left plus4, cbm2 and cbm8032 (the VICE wave) with TWO emulators
# each, both still
# mapping the station's fb.shm and both still publishing. What the visitor saw
# was the golden frame every other frame and the real machine every other
# frame — the operator's "two machines at once".
#
#   1. `readlink -f /proc/$P/exe` on a REPLACED binary yields "<path>
#      (deleted)", which never equals "$BIN", so the old guard silently spared
#      exactly the process a deploy most needs to kill. Strip the suffix.
#   2. A standby emulator is SIGSTOPped, and a stopped process NEVER RUNS to
#      handle SIGTERM. It just sits there holding the mapping until the wait
#      loop gives up. SIGCONT first, then TERM, then KILL.
#
# And the pidfile is not the whole truth (a crashed launcher leaks one), so the
# sweep is over /proc, scoped to THIS station's own asset directory — the same
# anti-footgun as SH_IDLE_PAUSE_PROC_MATCH, and necessary because bbcmicro and armeval both run a
# binary called bbcb. Resolution is /proc/<pid>/exe, NEVER a cmdline
# match, which would match the shell running this script.
ASSET_DIR="$(dirname "$(readlink -f "$BIN")")"

# A per-PID `readlink /proc/$p/exe` loop over every /proc/[0-9]* entry is
# O(n) syscalls in shell and measured at ~13.4s per scan at ~1300 PIDs under
# a loaded box (msx2 landing, 2026-09-20: it starved the unit's 90s
# start-pre and systemd killed the start before reap_previous ever finished
# — the same defect mvs38 found independently on medley). `find` walks
# /proc once and does the symlink-target match in ONE process; `-lname`
# compares the RAW link text (not readlink -f's resolved form), so a
# replaced/deleted binary's "$ASSET_DIR/foo (deleted)" still matches the
# trailing `*` — no separate deleted-suffix handling needed.
station_emu_pids() {
  find /proc -mindepth 2 -maxdepth 2 -name exe -lname "$ASSET_DIR/*" 2>/dev/null |
    sed -n 's#^/proc/\([0-9][0-9]*\)/exe$#\1#p'
}

reap_previous() {
  local p
  for p in $(station_emu_pids); do
    kill -CONT "$p" 2>/dev/null || true
    kill -TERM "$p" 2>/dev/null || true
  done
  for _ in $(seq 1 40); do
    [ -z "$(station_emu_pids)" ] && return 0
    sleep 0.25
  done
  for p in $(station_emu_pids); do
    kill -CONT "$p" 2>/dev/null || true
    kill -KILL "$p" 2>/dev/null || true
  done
  sleep 0.5
  [ -z "$(station_emu_pids)" ]
}

# FAIL LOUDLY rather than start a second publisher: a station that refuses to
# start is a visible outage someone fixes, while two publishers into one
# mapping is a subtle flicker nobody diagnoses.
reap_previous || {
  echo "mame-native[$TILE]: previous emulator(s) still alive after SIGKILL:" \
    "$(station_emu_pids | tr '\n' ' ')— refusing to start a second publisher" >&2
  exit 1
}
rm -f "$PIDFILE" "$CTL" "$BASE/scene.state"

mkdir -p "$BASE/cfg" "$BASE/nvram" "$BASE/sta"

# ISOLATED: $OWN is the directory MAME writes to. It sees it AT $BASE, so every
# path on its command line is the same in both modes. It is made anew at every
# start: cfg and nvram begin as copies of the station's own.
RUN=()
OWN="$BASE"
rm -rf -- "$BASE/emu"
if [ "${SH_EMU_ISOLATION:-0}" = 1 ]; then
  OWN="$BASE/emu"
  mkdir "$OWN"
  cp -a "$BASE/cfg" "$BASE/nvram" "$OWN/"
  STA=--ro
  [ "${MAME_NATIVE_BAKE:-0}" = 1 ] && STA=--rw
  RUN=("${KH_EMU_RUN:-kh-emu-run}" --dir "$BASE" --work "$STA" "$BASE/sta"
    --export "${SHM#"$BASE"/}" --export "${CTL#"$BASE"/}")
  [ -n "$AFIFO" ] && RUN+=(--rw "$AFIFO")
  for name in ${MAME_NATIVE_EXPORT:-}; do
    rm -f -- "$BASE/$name"
    RUN+=(--export "$name")
  done
fi

# MACHINE_NOT_WORKING/imperfect drivers nag on a red panel that would BE the
# exhibit; the skip-warnings build patch adds this ui.ini-only option.
if [ "${MAME_NATIVE_SKIP_WARNINGS:-0}" = 1 ]; then
  printf 'skip_warnings 1\n' >"$OWN/ui.ini"
fi

SND=(-sound none)
if [ -n "$AFIFO" ]; then
  [ -p "$AFIFO" ] || { rm -f -- "$AFIFO" && mkfifo "$AFIFO"; }
  if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
    # Resident FIFO holder: keeps a read-write end open forever so SDL's
    # blocking open() succeeds whichever side comes up first and a daemon
    # restart never delivers SIGPIPE. stdio detached — an inherited stdout
    # held an ssh session open for the holder's whole life (2026-08-12).
    sleep infinity 3<>"$AFIFO" >/dev/null 2>&1 &
    echo $! >"$BASE/afifo-holder.pid"
  fi
  export SDL_DISKAUDIOFILE="$AFIFO"
  export SDL_DISKAUDIODELAY=0
  SND=(-sound sdl -audiodriver disk -samplerate 48000)
fi

export MAME_SHM_PATH="$SHM"
export MAME_SHM_SIZE="$GEOM"
export MAME_CTL_SOCK="$CTL"
# The exhibit is the guest's framebuffer and nothing else: no savestate
# popmessage ("Loaded state from ... Warning: Save states are not officially
# supported"), no FPS overlay, no menu, no paused banner. Emulator chrome on
# a 1982 screen is the wrong machine (mame-kiosk-no-ui.patch).
export MAME_NO_UI=1
# The module's PER-FIELD key dwell floors (a release waits this long after
# its own press; a re-press after its own release) derive from the station's
# bisected SH_KEY_MIN_* pacing — the same knobs labctl types with. The
# module defaults (100/50, IRIX's) are the fallback.
[ -n "${SH_KEY_MIN_HOLD_MS:-}" ] && export MAME_CTL_KEY_HOLD="$SH_KEY_MIN_HOLD_MS"
[ -n "${SH_KEY_MIN_GAP_MS:-}" ] && export MAME_CTL_KEY_GAP="$SH_KEY_MIN_GAP_MS"
# The modifier lead: a key press waits this long after the last Shift/Ctrl
# edge reached the matrix, so the guest's own scan sees the level before the
# key it modifies (typeText() sends both back to back). Measured per station;
# unset keeps the module's 0 = no lead. A binary that predates the knob
# ignores it.
[ -n "${SH_KEY_MOD_LEAD_MS:-}" ] && export MAME_CTL_KEY_MOD_LEAD="$SH_KEY_MOD_LEAD_MS"
export SDL_VIDEODRIVER=dummy
unset DISPLAY

# MAME nests savestates per machine: the checkpoint (stored label `golden`,
# which lags by design — docs/GLOSSARY.md) lands in sta/<driver>/golden.sta
# (verified on the dragon32 cutover). MAME_NATIVE_CHECKPOINT=0 disables the
# restore for drivers WITHOUT MACHINE_SUPPORTS_SAVE: on those, -state golden
# restores garbage — bbcb died outright and kc85_4 restored to a black
# screen (2026-08-12, the operator's report). Their reset is the cold boot,
# which for every one of them reaches the documented power-on scene in
# seconds.
STARG=(-state_directory "$BASE/sta")
if [ "${MAME_NATIVE_CHECKPOINT:-1}" = 1 ] && [ "${MAME_NATIVE_BAKE:-0}" != 1 ] && [ -f "$BASE/sta/$DRIVER/golden.sta" ]; then
  STARG+=(-state golden)
fi

# FRESH MEDIA PER START: IMMUTABLE TEMPLATES (MAME_NATIVE_DISK_TEMPLATE=
# "<src>:<dest> [<src>:<dest> ...]" -- every disk, floppy and hard disk the
# station mounts; <dest> is relative to the station dir and is what the -flopN/
# -hardN argument names). MAME opens its media READ-WRITE: a hard-disk image
# takes every guest write in place, a floppy is committed back to its file
# whenever the drive motor stops (floppy.cpp mon_w) and on exit. Pointed at a
# shared asset, one visitor's saved file or renamed icon becomes the next
# visitor's exhibit (apple2e, 2026-09-08 -> 2026-10-05: a Dazzle Draw picture
# saved by a pointer test sat in /DAZZLE for four weeks). And a savestate is
# only valid against the bytes the disk had when it was saved (AGENTS.md rule
# 6: checkpoint + binary + device set + media are ONE combination). MEASURED on
# domainos, 2026-09-10: restored against a drifted disk, the guest decided its
# boot volume was inconsistent and cold-booted into SALVAGING BOOT VOL.
# The fix is irix's: keep each golden image IMMUTABLE in assets/ (mode 444; it
# is never handed to MAME) and give the emulator a fresh copy every start, so a
# launch always restores against the exact bytes the checkpoint was taken from.
# --reflink=auto makes that nearly free on a CoW filesystem. A cold-relaunch
# station's Restore IS a start; a LOADST station's Restore swaps the same
# copies in-process through the media hook below.
MEDIA_SRC=()
MEDIA_DST=()
MEDIA_BOX=()
for tpl in ${MAME_NATIVE_DISK_TEMPLATE:-} ${MAME_NATIVE_DISK_BOX:+--box $MAME_NATIVE_DISK_BOX}; do
  if [ "$tpl" = --box ]; then
    MEDIA_BOX=("ask:${MAME_NATIVE_DISK_ASK:-}")
    continue
  fi
  src="${tpl%%:*}"
  dst="$OWN/${tpl#*:}"
  [ -n "$src" ] && [ "$dst" != "$OWN/" ] && [ "$src" != "$tpl" ] || {
    echo "mame-native[$TILE]: MAME_NATIVE_DISK_TEMPLATE entry is not <src>:<dest>: $tpl" >&2
    exit 1
  }
  [ -f "$src" ] || {
    echo "mame-native[$TILE]: MAME_NATIVE_DISK_TEMPLATE source missing: $src" >&2
    exit 1
  }
  mkdir -p "$(dirname "$dst")"
  cp --reflink=auto -f "$src" "$dst.tmp"
  # the per-start COPY has to be writable or MAME mounts it read-only and the
  # guest cannot save anything (nor update its own volume label)
  chmod u+w "$dst.tmp"
  mv -f "$dst.tmp" "$dst"
  [ -w "$src" ] && [ "$(id -u)" != 0 ] &&
    echo "mame-native[$TILE]: WARNING template $src is writable — chmod a-w it" >&2
  if [ "${#MEDIA_BOX[@]}" -gt 0 ]; then
    MEDIA_BOX+=("box:$src:$BASE/${tpl#*:}")
  else
    MEDIA_SRC+=("$src")
    MEDIA_DST+=("$BASE/${tpl#*:}")
  fi
  [ "${#RUN[@]}" -gt 0 ] && RUN+=(--ro "$src")
  echo "mame-native[$TILE]: disk template $src -> $dst ($(stat -c %s "$dst") bytes)"
done

EXTRA=()
# shellcheck disable=SC2294 # the fixture value is a shell-quoted string on
# purpose: `-ext ""` must survive as a literal empty argument.
[ -n "${MAME_NATIVE_ARGS:-}" ] && eval 'EXTRA=('"$MAME_NATIVE_ARGS"')'
case " ${EXTRA[*]-} " in *" pty "*) [ "${#RUN[@]}" -gt 0 ] && RUN+=(--pty) ;; esac

# THE IN-PROCESS MEDIA HOOK (LOADST stations). Restore on a station with a
# checkpoint is an in-process `LOADST golden` (~0.4 s, no restart), and LOADST
# restores CPU, RAM and every device's registers but NOT media (a floppy's
# track data lives in the drive's in-memory image, which no savestate carries;
# a hard disk is the file itself). The companion media-hook.sh — an --aux-file
# next to this launcher, so the two travel together — arms a Lua hook that
# swaps the fresh copies in on request, and is also the Restore paths' client
# for it (`media-hook.sh --media-reset`). Without the companion, or with the
# hook off, Restore falls back to the service restart, which copies fresh
# media at its start: correct, only slower.
HOOK="$BASE/media-hook"
rm -rf "$HOOK"
rm -f "$BASE/media-reset.armed" "$BASE/media-reset.req" "$BASE/media-reset.ack"
if [ "${#MEDIA_DST[@]}" -gt 0 ] && { [ "${#STARG[@]}" -eq 4 ] || [ "${#MEDIA_BOX[@]}" -gt 0 ]; } && [ "${SH_MAME_RESET_INPROCESS:-1}" != 0 ]; then
  COMPANION="$(dirname "$(readlink -f "$0")")/media-hook.sh"
  case " ${EXTRA[*]-} " in
    *" -pluginspath "*)
      echo "mame-native[$TILE]: media hook OFF — the station sets its own -pluginspath; Restore is a cold relaunch"
      ;;
    *)
      if [ ! -f "$COMPANION" ]; then
        echo "mame-native[$TILE]: media hook OFF — no $COMPANION (emit it with --aux-file mame-native/media-hook.sh); Restore is a cold relaunch"
      else
        pairs=()
        for i in "${!MEDIA_DST[@]}"; do pairs+=("${MEDIA_SRC[$i]}:${MEDIA_DST[$i]}"); done
        bash "$COMPANION" --arm "$BASE" "${pairs[@]}" ${MEDIA_BOX[@]+"${MEDIA_BOX[@]}"}
        EXTRA+=(-pluginspath "$HOOK")
        [ "${#RUN[@]}" -gt 0 ] && RUN+=(--ro "$HOOK")
        echo "mame-native[$TILE]: media hook for ${#MEDIA_DST[@]} image(s) (in-process Restore swaps fresh copies)"
      fi
      ;;
  esac
fi

if [ "${#RUN[@]}" -gt 0 ]; then
  # The station's own files that the arguments name (a boot script) are shown too.
  for word in ${EXTRA[@]+"${EXTRA[@]}"}; do
    case " ${MEDIA_DST[*]-} $HOOK " in *" $word "*) continue ;; esac
    case "$word" in "$BASE"/*) [ -f "$word" ] && RUN+=(--ro "$word") ;; esac
  done
  RUN+=("$TILE" --)
fi
nohup ${RUN[@]+"${RUN[@]}"} "$BIN" "$DRIVER" \
  -rompath "$ROMS" -inipath "$BASE" -homepath "$BASE" \
  -cfg_directory "$BASE/cfg" -nvram_directory "$BASE/nvram" \
  -video shm -nofilter \
  "${SND[@]}" \
  -skip_gameinfo -throttle -frameskip 0 -noautoframeskip \
  "${STARG[@]}" \
  ${EXTRA[@]+"${EXTRA[@]}"} \
  >"$BASE/mame.log" 2>&1 &
echo $! >"$PIDFILE"

for _ in $(seq 1 40); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.5
done
echo "mame-native[$TILE]: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL audio=${AFIFO:-none} state=${STARG[*]}"
grep -m1 'ctlsock: setup' "$BASE/mame.log" || true

# ---------------------------------------------------------------------------
# STANDBY (instant-ready): an emulator nobody is watching must cost ~0 CPU.
# ---------------------------------------------------------------------------
# The fleet contract (docs/GLOSSARY.md "instant-ready"): launch restored-to-
# checkpoint and PAUSED; the first session resumes. The daemon owns the
# steady state through SH_IDLE_PAUSE_PIDFILE (SIGSTOP after the idle grace,
# and an UNCONDITIONAL SIGCONT on connect — idle.rs session_started, which is
# what makes a launcher-side freeze safe to hand over). What the daemon
# cannot do is cover the FIRST grace period: a station restarted at 03:00 and
# unvisited would burn a full core until its first idle tick. So freeze here,
# once the scene is actually on the mapping, and let the daemon take it from
# there.
#
# Backgrounded: ExecStartPre must return promptly, and this subshell lives in
# the unit's BindsTo scope, so `systemctl stop` takes it with everything else.
# Only ever signals a pid whose /proc/<pid>/exe is still OUR binary — the same
# stale-pid guard the daemon's freezer applies (idle.rs signal_pidfile).
#
# THE DELAY MUST END ON THE FINISHED SCENE, NOT IN THE BOOT. Whatever frame is
# on the glass at the freeze is what the next visitor walks up to, and a guest
# frozen mid-boot finishes booting in front of them, eating every key they
# type meanwhile. msx2 did exactly that (2026-10-04): its 8 s froze the
# Philips on a blank blue screen with the drive LED lit, 4 s short of "Ok",
# and the first line a visitor typed lost its first keys.
#
# MAME_NATIVE_STANDBY_CLOCK=emulated counts the delay in EMULATED seconds of a
# cold boot (the ctlsock's own clock, `PING` -> mtime), so it ends at the same
# point of the boot however loaded the box is: a MAME cold boot reaches its
# prompt at the same emulated instant every time (msx2's last boot frame at
# 14.215 s in three of three boots). The default, wall, is the old sleep, kept
# for the station measured on it: newsos (~45% of real time) chose its delay in
# wall seconds. A restore (-state golden) is ready in ~1
# s either way and always counts wall seconds.
#
# THE SCENE MARKER, $BASE/scene.state: `booting <pid>` from launch, `ready
# <pid>` once that pid is frozen at its scene. reset-tile.sh and `labctl reset`
# read it after a cold relaunch and do not report the reset done until the
# machine is at its scene. Before that, a visitor's Restore reconnected them to
# a booting machine: svi738's demo typed `MBASIC` into the MSX banner and the
# rest of the listing into CP/M (2026-10-04).
wait_emulated() { # wait_emulated <ctl.sock> <seconds> <pid>
  python3 - "$1" "$2" "$3" <<'PY'
import os, socket, sys, time
sock, want, pid = sys.argv[1], float(sys.argv[2]), sys.argv[3]
t0 = time.monotonic()
ceiling = t0 + 4 * want + 60  # a machine this slow is frozen anyway
while time.monotonic() < ceiling:
    if not os.path.exists(f"/proc/{pid}"):
        print(f"pid {pid} gone")
        sys.exit(0)
    try:
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(3)
        s.connect(sock)
        f = s.makefile("rw")
        f.readline()  # HELLO
        seq = 0
        while time.monotonic() < ceiling:
            seq += 1
            f.write(f"{seq} PING\n")
            f.flush()
            line = f.readline()
            while line.startswith("EV "):
                line = f.readline()
            if " OK " not in line or "mtime=" not in line:
                # a module without PING: the wall clock it is
                time.sleep(max(0.0, want - (time.monotonic() - t0)))
                print("no emulated clock; waited wall seconds")
                sys.exit(0)
            mt = float(line.split("mtime=")[1].split()[0])
            if mt >= want:
                print(f"emulated {mt:.2f} s after {time.monotonic() - t0:.1f} s")
                sys.exit(0)
            time.sleep(min(0.5, max(0.05, want - mt)))
    except (OSError, ValueError, IndexError):
        time.sleep(0.5)
print(f"emulated clock short of {want} s at the ceiling; freezing anyway")
PY
}
# freeze_published <pid>: SIGSTOP the emulator BETWEEN two frame publishes. A
# stop that lands while drawshm is copying a frame leaves the mapping's seqlock
# odd for as long as the station sleeps, and no reader can take a frame from it
# (shmshot, fb-wait, labctl shot: "could not read an untorn frame"). The daemon
# CONTs before it reads, so a visitor never saw it, but every passive look at a
# resting station failed. The emulated-clock wait above returns from a PING the
# module answers at a fixed point of its frame loop, so the stop landed
# mid-publish in 5 of 7 stations (2026-10-04) where a wall-clock sleep had hit
# it by chance. So: wait for an even sequence word (offset 24) while it runs,
# stop, wait until EVERY thread is in state T, and check the word again.
freeze_published() {
  local p=$1 i _ t word all
  for i in $(seq 1 40); do
    # Stop just AFTER a publish: wait, running, for an even word. A process
    # that was stopped mid-copy may not run again for a while on a loaded box,
    # so a blind CONT-sleep-STOP retry can find it parked mid-copy every time
    # (symbos, 2026-10-04: all 20 tries odd).
    for _ in $(seq 1 200); do
      word="$(od -An -t u8 -j 24 -N 8 "$SHM" 2>/dev/null | tr -d ' ')"
      [ -n "$word" ] && [ $((word % 2)) = 0 ] && break
      sleep 0.001
    done
    kill -STOP "$p" 2>/dev/null || return 1
    # every thread stopped, not only the leader /proc/<pid>/stat reports on
    for _ in $(seq 1 100); do
      all=1
      for t in /proc/"$p"/task/*/stat; do
        [ "$(awk '{print $3}' "$t" 2>/dev/null)" = T ] || {
          all=0
          break
        }
      done
      [ "$all" = 1 ] && break
      sleep 0.002
    done
    word="$(od -An -t u8 -j 24 -N 8 "$SHM" 2>/dev/null | tr -d ' ')"
    if [ "$all" = 1 ] && [ -n "$word" ] && [ $((word % 2)) = 0 ]; then
      echo "mame-native[$TILE]: frozen between two publishes (try $i)"
      return 0
    fi
    kill -CONT "$p" 2>/dev/null || return 1
  done
  echo "mame-native[$TILE]: no clean publish boundary in 40 tries; frozen anyway"
  kill -STOP "$p" 2>/dev/null
}
if [ -n "${SH_IDLE_PAUSE_PIDFILE:-}" ] && [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  echo "booting $(cat "$PIDFILE")" >"$BASE/scene.state"
  CLOCK=wall
  [ "${MAME_NATIVE_STANDBY_CLOCK:-wall}" = emulated ] && [ "${#STARG[@]}" -eq 2 ] && CLOCK=emulated
  (
    # Let the scene settle before freezing it. A checkpoint restore paints in
    # ~1 s; a cold-boot station needs its ROM banner; armeval's autoboot types
    # two supervisor lines at ~16 emulated seconds. Per-station via the
    # fixture, because only the station knows when its scene is DONE.
    # Bound to THIS launch's emulator: a subshell that outlived its launch (a
    # relaunch outside the unit's cgroup) must not freeze the next emulator,
    # whose ctl.sock and pidfile have the same paths (seen on a sandbox rig).
    mine="$(cat "$PIDFILE")"
    if [ "$CLOCK" = emulated ]; then
      echo "mame-native[$TILE]: scene clock: $(wait_emulated "$CTL" "${MAME_NATIVE_STANDBY_DELAY_S:-8}" "$mine")"
    else
      sleep "${MAME_NATIVE_STANDBY_DELAY_S:-8}"
    fi
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    [ -n "$p" ] && [ "$p" = "$mine" ] || exit 0
    [ "$(readlink -f "/proc/$p/exe" 2>/dev/null)" = "$(readlink -f "$BIN")" ] || exit 0
    freeze_published "$p" &&
      echo "mame-native[$TILE]: standby — frozen at the scene (pid $p, ~0 CPU; first session wakes it)"
    echo "ready $p" >"$BASE/scene.state"
  ) &
fi
