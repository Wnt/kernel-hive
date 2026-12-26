#!/bin/bash
# =============================================================================
# stations/vice-native/x11-runtime.sh — the SHARED launcher for host-native
# (de-bridged) VICE stations: vic20, plus4, pet2001, cbm8032, cbm2, c128, c64.
#
# LIVE since the vic20 conversion (2026-08-16), which is the wave's template:
# the fork submodule (third_party/vice-kernel-hive), the builder
# (scripts/build-guests/emulators/build-vice-native.sh) and this launcher are
# one contract. The audio recipe below is the one place the MAME wave's shape
# must NOT be copied. See docs/lab/research/vice-daemon-plane.md.
#
# Modelled on stations/mame-native/x11-runtime.sh, and like it there is NO X:
# VICE is built --enable-headlessui, publishes frames into $SH_SHM_PATH
# (VICE_SHM_PATH, the identical IFB1 wire format drawshm uses), takes input on
# the vicectl unix socket, and writes audio into a named FIFO the streamhost
# daemon clocks. The filename is the contract with ensure-station-x11.sh, which
# knows SH_CAPTURE=shm means "liveness = pidfile + mapping", not an X socket.
#
# ALL per-station knobs come from station.env (the systemd EnvironmentFile):
#   SH_STATION              station id == station dir name
#   SH_SHM_PATH             frame mapping ($BASE/fb.shm)
#   SH_VICECTL_SOCK         vicectl control socket ($BASE/ctl.sock)
#   SH_VICESOCK_KEYMAP      the shared generated keysym table (aux-file copy)
#   SH_AUDIO_FIFO           audio FIFO ($BASE/audio.fifo); empty = no audio
#   VICE_NATIVE_BIN         the host-native binary (xvic/xplus4/xpet/...)
#   VICE_NATIVE_ARGS        machine flags, shell-quoted (e.g. -model 8032)
#   VICE_NATIVE_DATA        VICE's data tree (-directory): ROMs, palettes, .vkm
#   VICE_NATIVE_CHECKPOINT  0 opts out of restore-at-startup (cold boot)
#   VICE_NATIVE_SHM_CHIP    which canvas publishes on a two-canvas machine (c128)
#   VICE_NATIVE_ATTACH8     disk image to put in drive 8 AFTER the restore (c128)
#   VICE_NATIVE_DISK_TEMPLATE    "<src>:<dest> ..." — every disk the station
#                           mounts, copied fresh from <src> at each start; <dest>
#                           is relative to the station dir and is the path
#                           VICE_NATIVE_ARGS / _ATTACH8 name
#   VICE_NATIVE_PRINTER=1   a Commodore printer is device 4, and every byte it gets
#                           goes to print.prn in the directory VICE writes to, for
#                           kh-prints (docs/lab/MACHINE-PRINTERS.md)
#   VICE_CTL_PTR=geos       the visitor's pointer moves GEOS's (SH_INPUT_BACKEND=viceptr);
#                           the module reads it itself
#   VICE_NATIVE_STANDBY_DELAY_S  settle before the standby freeze
#   SH_KEY_MIN_HOLD_MS/_GAP_MS   per-key dwell floors, handed to the module
#   SH_IDLE_PAUSE_PIDFILE/_SECS  the daemon's freezer; also arms standby here
#   SH_EMU_ISOLATION=1      start VICE through kh-emu-run: its own uid, no network,
#                           and of the station dir only $BASE/emu to write to
#                           (docs/lab/ISOLATION.md)
#
# RESET = RELAUNCH, restoring $BASE/sta/golden.vsf through the monitor's own
# playback file (-moncommands + -initbreak ready) — VICE has no -loadsnapshot.
# Unlike MAME there is no MACHINE_SUPPORTS_SAVE lottery: snapshot.c gates on
# machine name and per-module version and fails LOUDLY.
# =============================================================================
set -euo pipefail

STATION="${SH_STATION:?SH_STATION not set — run under streamhost@<station>}"
# VICE_NATIVE_BASE moves the whole station dir (a sandbox proof of this very
# launcher); VICE_NATIVE_BIN must then be a PRIVATE copy outside assets/, or the
# reap sweep below takes the live station's emulator with it.
BASE="${VICE_NATIVE_BASE:-/data/vms/streamhost/stations/$STATION}"
BIN="${VICE_NATIVE_BIN:?VICE_NATIVE_BIN not set in station.env}"
DATA="${VICE_NATIVE_DATA:?VICE_NATIVE_DATA not set}"
SHM="${SH_SHM_PATH:-$BASE/fb.shm}"
CTL="${SH_VICECTL_SOCK:-$BASE/ctl.sock}"
AFIFO="${SH_AUDIO_FIFO:-}"
PIDFILE="$BASE/vice.pid"

[ -x "$BIN" ] || {
  echo "vice-native[$STATION]: no binary at $BIN — run the builder" >&2
  exit 1
}

# Relaunch semantics: kill only what the pidfile names AND /proc proves is ours
# (never a cmdline match — it would match the shell running this script).
# TWO PROVEN LIVE-VIDEO BUGS ARE FIXED HERE, both found on 2026-08-17 after a
# binary swap left plus4, cbm2 and cbm8032 with TWO emulators each, both still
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
# anti-footgun as SH_IDLE_PAUSE_PROC_MATCH, and necessary because xpet serves
# both pet2001 and cbm8032. Resolution is /proc/<pid>/exe, NEVER a cmdline
# match, which would match the shell running this script.
ASSET_DIR="$(dirname "$(readlink -f "$BIN")")"

station_emu_pids() {
  # One find over /proc/*/exe, never a readlink fork per PID: the per-PID form
  # measured 13.4 s at 1322 PIDs under load and could not finish inside the
  # unit's 90 s start-pre. Still /proc/<pid>/exe, never a cmdline grep.
  find /proc -mindepth 2 -maxdepth 2 -name exe -lname "$ASSET_DIR/*" \
    -printf '%h\n' 2>/dev/null |
    sed 's#^/proc/##' |
    grep -E '^[0-9]+$' |
    grep -vx "$$" || true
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
  echo "vice-native[$STATION]: previous emulator(s) still alive after SIGKILL:" \
    "$(station_emu_pids | tr '\n' ' ')— refusing to start a second publisher" >&2
  exit 1
}
rm -f "$PIDFILE" "$CTL"
mkdir -p "$BASE/sta"

# THE LANDMINE, and it is a LAUNCHER requirement, not a version quirk: a
# headless VICE whose stdout is not a tty SEGFAULTS in vice_banner() before it
# prints anything. log_helper() computes the colour-stripped strings only when
# a log file is open, then hands those NULL pointers to log_archdep(), which
# strlen()s them. `-logfile` does NOT save you — the banner runs first. The
# cure is that VICE's own log file must be openable, and VICE creates
# $HOME/.cache and $HOME/.config itself but NOT $HOME/.local/state. Every
# station hands the emulator a fresh per-station HOME, so every station walks
# into this unless the directory exists first.
export HOME="$BASE/home"
mkdir -p "$HOME/.local/state/vice"

# ISOLATED: $BASE/emu is the directory VICE writes to, made anew at every start.
# It sees it AT $BASE, so every path on its command line is the same in both modes.
RUN=()
rm -rf -- "$BASE/emu"
if [ "${SH_EMU_ISOLATION:-0}" = 1 ]; then
  mkdir "$BASE/emu"
  cp -a "$HOME" "$BASE/emu/home"
  RUN=("${KH_EMU_RUN:-kh-emu-run}" --dir "$BASE" --work --ro "$BASE/sta" --env HOME
    --export "${SHM#"$BASE"/}" --export "${CTL#"$BASE"/}")
  [ -n "$AFIFO" ] && RUN+=(--rw "$AFIFO")
fi

# ---------------------------------------------------------------------------
# AUDIO. NOT the MAME recipe. `-sound sdl -audiodriver disk` is right for MAME
# because MAME's disk driver is a dumb sink; VICE's `sdl` device is flagged
# is_timing_source=true, so pointing it at a pipe makes THE PIPE the emulator's
# clock — measured 24 % speed from the guest's own jiffy counter, and no
# buffer/fragment/pipe-size tuning moved it. `fifo` is the fork's own record
# device (soundfifo.c): raw stereo PCM, NO header, is_timing_source=false —
# the daemon's contract exactly (channels=2 rate=48000 byterate=192000
# bits=16) and the same speed as `wav`. It replaced `wav` because a WAV stream
# opens with 44 bytes of RIFF header, which a consumer reading raw PCM decodes
# as ~11 frames of full-scale samples: an audible CLICK at every relaunch, i.e.
# on every reset of the exhibit. -soundoutput 2 is "always stereo" — 3 is a
# hard parse error.
# ---------------------------------------------------------------------------
SND=(-sounddev dummy)
if [ -n "$AFIFO" ]; then
  [ -p "$AFIFO" ] || { rm -f -- "$AFIFO" && mkfifo "$AFIFO"; }
  if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
    # Resident O_RDWR holder: the emulator's open() must succeed whichever side
    # comes up first, and a daemon restart must never SIGPIPE the exhibit. This
    # is not optional — without it the writer took EPIPE, audio died for good,
    # and NOTHING was logged. stdio detached (an inherited stdout once held an
    # ssh session open for the holder's whole life).
    sleep infinity 3<>"$AFIFO" >/dev/null 2>&1 &
    echo $! >"$BASE/afifo-holder.pid"
  fi
  # ASK THE BINARY, do not assume the pin. This launcher is shared, and a
  # station whose binary predates soundfifo.c would take `-sounddev fifo` as an
  # unknown device and lose its audio silently. The device advertises itself in
  # the binary's own device table, so grep for that string and fall back to the
  # header-prepending `wav` when it is not there.
  DEV=wav
  grep -aq 'Raw PCM stream (no header, stereo)' "$BIN" && DEV=fifo
  SND=(-sounddev "$DEV" -soundarg "$AFIFO" -soundrate 48000 -soundoutput 2)
fi

export VICE_SHM_PATH="$SHM"
export VICE_CTL_SOCK="$CTL"
# TWO-CANVAS MACHINES MUST CHOOSE. x128 has a VICII canvas and a VDC canvas and
# only one may publish; without this the VICII wins by refresh order even under
# -80col, which is measured, not feared (fork 507cf3e832). One-canvas stations
# leave it unset and the binary behaves exactly as before.
[ -n "${VICE_NATIVE_SHM_CHIP:-}" ] && export VICE_SHM_CHIP="$VICE_NATIVE_SHM_CHIP"
# PER-KEY dwell floors, applied inside the module (the daemon's SH_KEY_MIN_*
# gate runs only on the QEMU/dbus path). EXCL is MANDATORY: these guests scan
# their own matrix, the browser sends a typed line as ONE burst, and the same
# 36-edge burst without it printed `N ''N`. Modifiers are exempt by matrix
# position, read from the .vkm's own !LSHIFT/!RSHIFT/!LCBM/!LCTRL anchors.
export VICE_CTL_KEY_EXCL=1
[ -n "${SH_KEY_MIN_HOLD_MS:-}" ] && export VICE_CTL_KEY_HOLD="$SH_KEY_MIN_HOLD_MS"
[ -n "${SH_KEY_MIN_GAP_MS:-}" ] && export VICE_CTL_KEY_GAP="$SH_KEY_MIN_GAP_MS"
# Shift staging: the module presents the Shift level a key needs (deshift for
# `:` `*` `+`, virtual shift for `'`) this long before the key, instead of in
# the same matrix latch, where the KERNAL's scan could tear it. Measured per
# station; unset keeps the module's 0 = no staging. A binary that predates the
# knob ignores it.
[ -n "${SH_KEY_MOD_LEAD_MS:-}" ] && export VICE_CTL_KEY_MOD_LEAD="$SH_KEY_MOD_LEAD_MS"
unset DISPLAY

# FRESH MEDIA PER START (MAME_NATIVE_DISK_TEMPLATE's rule, mame-native/
# x11-runtime.sh): VICE writes a .d64 in place, so it is given a copy and the
# asset stays what the golden was baked against. Every Restore of a VICE station
# is a relaunch, so every Restore gets a fresh disk.
for tpl in ${VICE_NATIVE_DISK_TEMPLATE:-}; do
  src="${tpl%%:*}"
  dst="$BASE/${tpl#*:}"
  if [ "$src" = "$tpl" ] || [ "$dst" = "$BASE/" ] || [ ! -f "$src" ]; then
    echo "vice-native[$STATION]: bad VICE_NATIVE_DISK_TEMPLATE entry (want <src>:<dest>, src a file): $tpl" >&2
    exit 1
  fi
  mkdir -p "$(dirname "$dst")"
  cp --reflink=auto -f "$src" "$dst.tmp"
  chmod u+w "$dst.tmp"
  mv -f "$dst.tmp" "$dst"
done

# Restore-at-startup: VICE has no -loadsnapshot, so the checkpoint is replayed
# through the monitor's own command file. The FIRST `x` ends playback, so this
# is one command block per file.
#
# VICE_NATIVE_ATTACH8 rides in the SAME block, between the undump and the `x`,
# and c128 is why it exists. A snapshot stores a drive's state but not its
# MEDIA, so a station whose exhibit has a disk in drive 8 has to put the image
# back — and the C128 cannot simply carry `-8 <d64>` on its command line,
# because its KERNAL boots any CP/M disk it finds in drive 8 AT RESET and this
# station's scene is the BASIC power-on screen. The bridged kiosk dodged that
# with a helper inside the guest that waited ~10 s and spoke the text monitor;
# here the attach happens at the READY breakpoint, which is already past the
# boot-sector check, synchronously, with nothing to race. A station whose disk
# does NOT autoboot (c64's GEOS) puts `-8 <image>` in VICE_NATIVE_ARGS instead
# and never needs this.
REST=()
if [ "${VICE_NATIVE_CHECKPOINT:-1}" = 1 ] && [ -f "$BASE/sta/golden.vsf" ]; then
  {
    printf 'undump "%s"\n' "$BASE/sta/golden.vsf"
    [ -n "${VICE_NATIVE_ATTACH8:-}" ] && printf 'attach "%s" 8\n' "$VICE_NATIVE_ATTACH8"
    printf 'x\n'
  } >"$BASE/sta/restore.mon"
  REST=(-moncommands "$BASE/sta/restore.mon" -initbreak ready)
  # THE RESET MOMENT IS A CUT, NOT A BOOT. Restoring means the ROM's power-on
  # screen is painted first, cell by cell, and the monitor is open over a
  # cleared canvas while the snapshot lands — all of it published, which is
  # what the operator sees as black dashes across a half-drawn text row. With
  # this set the publisher leaves the mapping alone until the machine has
  # finished a frame of the RESTORED scene, so the exhibit cuts from the last
  # frame of the previous session straight to the scene. Only set alongside
  # the restore itself: a cold-booting station must publish its boot.
  export VICE_SHM_HOLD_RESTORE=1
fi

EXTRA=()
# shellcheck disable=SC2294 # the fixture value is a shell-quoted string on
# purpose, matching the MAME wave's MAME_NATIVE_ARGS.
[ -n "${VICE_NATIVE_ARGS:-}" ] && eval 'EXTRA=('"$VICE_NATIVE_ARGS"')'

# The printer is there from the start, with an empty file: that is how kh-prints
# sees that the machine is new, and takes the last visitor's paper away.
if [ "${VICE_NATIVE_PRINTER:-0}" = 1 ]; then
  if [ "${#RUN[@]}" -gt 0 ]; then paper="$BASE/emu/print.prn"; else paper="$BASE/print.prn"; fi
  rm -f -- "$paper"
  : >"$paper"
  export VICE_PRINTER_RAW_CASE=1 # OPEN 4,4,7 (lower case) stays in the bytes
  EXTRA+=(-devicebackend4 1 -busdevice4 -pr4drv raw -pr4output text -pr4txtdev 0
    -prtxtdev1 "$BASE/print.prn")
fi

# stdout is a file here, which is exactly the vice_banner() segfault condition
# above; the `mkdir -p "$HOME/.local/state/vice"` near the top is what makes it
# survive. Do not remove one without the other.
if [ "${#RUN[@]}" -gt 0 ]; then
  # A disk VICE writes to is a fresh copy at each start, under the same name.
  for word in ${EXTRA[@]+"${EXTRA[@]}"} "${VICE_NATIVE_ATTACH8:-}"; do
    case "${word,,}" in
      /*.d64 | /*.d71 | /*.d80 | /*.d81 | /*.d82 | /*.g64) RUN+=(--scratch "$word") ;;
    esac
  done
  RUN+=("$STATION" --)
fi
nohup ${RUN[@]+"${RUN[@]}"} "$BIN" \
  -directory "$DATA" \
  "${SND[@]}" \
  ${REST[@]+"${REST[@]}"} \
  ${EXTRA[@]+"${EXTRA[@]}"} \
  >"$BASE/vice.log" 2>&1 &
echo $! >"$PIDFILE"

for _ in $(seq 1 40); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.5
done
echo "vice-native[$STATION]: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL audio=${AFIFO:-none} restore=${REST[*]:-none}"

# ---------------------------------------------------------------------------
# STANDBY (instant-ready): an emulator nobody is watching must cost ~0 CPU.
# The daemon owns the steady state through SH_IDLE_PAUSE_PIDFILE (SIGSTOP after
# the idle grace, unconditional SIGCONT on connect); what it cannot cover is the
# FIRST grace period, so freeze here once the scene has painted.
# Backgrounded — ExecStartPre must return promptly — and inside the unit's
# BindsTo scope, so `systemctl stop` takes it too. Only ever signals a pid whose
# /proc/<pid>/exe is still OUR binary.
# ---------------------------------------------------------------------------
# freeze_published <pid>: SIGSTOP the emulator BETWEEN two frame publishes, the
# same guard mame-native/x11-runtime.sh has. A stop that lands mid-copy leaves
# the mapping's seqlock (offset 24) odd for as long as the station sleeps. The
# daemon does not listen before its first untorn frame, and it is the daemon
# that CONTs, so a restart that lost this race left the station unreachable
# until something else woke it: c128 (its sequence word is odd about half the
# time) stayed down 207 s after a Restore on 2026-12-23.
freeze_published() {
  local p=$1 i _ t word all
  for i in $(seq 1 40); do
    # Stop just AFTER a publish: wait, running, for an even word.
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
      echo "vice-native[$STATION]: frozen between two publishes (try $i)"
      return 0
    fi
    kill -CONT "$p" 2>/dev/null || return 1
  done
  echo "vice-native[$STATION]: no clean publish boundary in 40 tries; frozen anyway"
  kill -STOP "$p" 2>/dev/null
}
if [ -n "${SH_IDLE_PAUSE_PIDFILE:-}" ] && [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  (
    sleep "${VICE_NATIVE_STANDBY_DELAY_S:-8}"
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    [ -n "$p" ] || exit 0
    [ "$(readlink -f "/proc/$p/exe" 2>/dev/null)" = "$(readlink -f "$BIN")" ] || exit 0
    freeze_published "$p" &&
      echo "vice-native[$STATION]: standby — frozen at the scene (pid $p, ~0 CPU)"
  ) &
fi
