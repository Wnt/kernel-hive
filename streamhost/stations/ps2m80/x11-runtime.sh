#!/bin/bash
# IBM PS/2 Model 80: 86Box with our patch, no X server and no sound card. The name is the daemon's launcher
# contract. Picture IFB1 -> fb.shm, keys, pointer and lamps vicectl/1 -> ctl.sock, sound -> FIFO.
# The emulator boots OS/2 once, as fast as the host allows, and each visitor gets a forked copy of that
# machine (docs/guests/ps2m80.md). The disk image is only ever read.
set -euo pipefail
STATION="${SH_STATION:?SH_STATION not set, run under streamhost@<station>}"
BASE="${PS2_BASE:-/data/vms/streamhost/stations/$STATION}"
ASSETS="${PS2_ASSETS:-/data/vms/streamhost/assets/ps2m80}"
BIN="$ASSETS/bin/86Box"
DISK="$ASSETS/media/hd.img"
SHM="$BASE/fb.shm"
CTL="$BASE/ctl.sock"
FIFO="${SH_AUDIO_FIFO:-$BASE/audio.fifo}"
PIDFILE="$BASE/mame.pid" # the name reset-tile.sh knows

for f in "$BIN" "$DISK" "$ASSETS/media/86box.cfg" "$ASSETS/media/nvr" "$ASSETS/roms"; do
  [ -e "$f" ] || {
    echo "ps2m80: $f is missing, see docs/guests/ps2m80.md" >&2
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
mkdir -p "$BASE/emu/vm"
cp -r "$ASSETS/media/nvr" "$BASE/emu/vm/"
sed "s|^hdd_01_fn = .*|hdd_01_fn = $DISK|" "$ASSETS/media/86box.cfg" >"$BASE/emu/vm/86box.cfg"
chmod -R u+w "$BASE/emu"

[ -p "$FIFO" ] || { rm -f -- "$FIFO" && mkfifo -m 600 "$FIFO"; }
if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
  # Holds the FIFO open, so that neither side ever waits for the other or gets SIGPIPE
  sleep infinity 3<>"$FIFO" >/dev/null 2>&1 &
  echo $! >"$BASE/afifo-holder.pid"
fi

# KH_CTL is not optional: without it 86Box opens a window with its menus
export HOME="$BASE" SDL_VIDEODRIVER=dummy
export KH_CTL="$CTL" KH_SHM="$SHM" KH_FIFO="$FIFO" KH_READY="$BASE/ready" KH_PTR="${PS2_PTR:?PS2_PTR is in station.env}"
unset DISPLAY
ENVS=(--env HOME)
for name in "${!KH_@}"; do
  case "$name" in KH_CTL | KH_SHM | KH_FIFO | KH_READY | KH_PTR) ENVS+=(--env "$name") ;; esac
done

nohup kh-emu-run --dir "$BASE" --work --export fb.shm --export ctl.sock --export ready --rw "$FIFO" \
  --ro "$ASSETS/roms" --ro "$DISK" "${ENVS[@]}" \
  "$STATION" -- "$BIN" -P "$BASE/vm" -R "$ASSETS/roms" -N \
  >"$BASE/86box.log" 2>&1 </dev/null &
echo $! >"$PIDFILE"

for _ in $(seq 1 60); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.25
done
echo "ps2m80: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL"
