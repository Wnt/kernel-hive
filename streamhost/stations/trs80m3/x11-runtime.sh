#!/bin/bash
# TRS-80 Model III: sdl2trs with our patch, no X server and no sound card. The name is the daemon's
# launcher contract. Picture IFB1 -> fb.shm, keys and drive lamps vicectl/1 -> ctl.sock, sound -> FIFO.
# Each start gets fresh copies of both diskettes, so a relaunch is the reset.
set -euo pipefail
STATION="${SH_STATION:?SH_STATION not set, run under streamhost@<station>}"
BASE="${TRS80_BASE:-/data/vms/streamhost/stations/$STATION}"
ASSETS="${TRS80_ASSETS:-/data/vms/streamhost/assets/trs80m3}"
BIN="$ASSETS/bin/sdl2trs"
SHM="$BASE/fb.shm"
CTL="$BASE/ctl.sock"
FIFO="${SH_AUDIO_FIFO:-$BASE/audio.fifo}"
PIDFILE="$BASE/trs.pid"

for f in "$BIN" "$ASSETS/media/model3.rom" "$ASSETS/media/trs80m3-boot.dsk" "$ASSETS/media/trs80m3-games.dmk"; do
  [ -f "$f" ] || {
    echo "trs80m3: $f is missing, see docs/guests/trs80m3.md" >&2
    exit 1
  }
done

ours() { # <pid>: is it this station's emulator?
  [ -n "$1" ] && [ "$(readlink -f "/proc/$1/exe" 2>/dev/null)" = "$(readlink -f "$BIN")" ]
}
OLD="$(cat "$PIDFILE" 2>/dev/null || true)"
if ours "$OLD"; then
  kill -CONT "$OLD" 2>/dev/null || true
  kill -TERM "$OLD" 2>/dev/null || true
  for _ in $(seq 1 20); do
    ours "$OLD" || break
    sleep 0.1
  done
  if ours "$OLD"; then kill -KILL "$OLD" 2>/dev/null || true; fi
fi
rm -f -- "$PIDFILE" "$SHM" "$CTL"

# The emulator's own directory: it sees $BASE/emu as $BASE
rm -rf -- "$BASE/emu"
mkdir "$BASE/emu"
cp "$ASSETS/media/trs80m3-boot.dsk" "$ASSETS/media/trs80m3-games.dmk" "$BASE/emu/"
chmod u+w "$BASE/emu/"*

[ -p "$FIFO" ] || { rm -f -- "$FIFO" && mkfifo -m 600 "$FIFO"; }
if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
  # Holds the FIFO open, so that neither side ever waits for the other or gets SIGPIPE
  sleep infinity 3<>"$FIFO" >/dev/null 2>&1 &
  echo $! >"$BASE/afifo-holder.pid"
fi

# SDLTRS_KIOSK is not optional: without it a program in the machine reads the host's files
export HOME="$BASE" SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
export SDLTRS_KIOSK=1 SDLTRS_CTL="$CTL" SDLTRS_SHM="$SHM" SDLTRS_FIFO="$FIFO"
export SDLTRS_KEY_HOLD="${SH_KEY_MIN_HOLD_MS:-70}" SDLTRS_KEY_GAP="${SH_KEY_MIN_GAP_MS:-70}"
unset DISPLAY
ENVS=(--env HOME)
for name in "${!SDLTRS_@}"; do ENVS+=(--env "$name"); done

nohup kh-emu-run --dir "$BASE" --work --export fb.shm --export ctl.sock --rw "$FIFO" "${ENVS[@]}" \
  "$STATION" -- "$BIN" -model 3 -romfile3 "$ASSETS/media/model3.rom" \
  -disk0 "$BASE/trs80m3-boot.dsk" -disk1 "$BASE/trs80m3-games.dmk" \
  -nofullscreen -hideled -scale 1 -borderwidth 0 -printer 0 \
  >"$BASE/trs.log" 2>&1 </dev/null &
echo $! >"$PIDFILE"

for _ in $(seq 1 60); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.25
done
echo "trs80m3: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL"

# Standby: once the menu is up nobody needs the machine to run until a visitor comes. The daemon
# continues it. Stopped only between two pictures (an even count), or the daemon could not read one.
if [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  (
    sleep "${TRS80_STANDBY_DELAY_S:-10}"
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    for _ in $(seq 1 40); do
      ours "$p" || exit 0
      kill -STOP "$p"
      sleep 0.05
      n="$(od -An -t u8 -j 24 -N 8 "$SHM" 2>/dev/null | tr -d ' ')"
      [ -n "$n" ] && [ $((n % 2)) = 0 ] && exit 0
      kill -CONT "$p"
      sleep 0.01
    done
  ) >/dev/null 2>&1 &
fi
