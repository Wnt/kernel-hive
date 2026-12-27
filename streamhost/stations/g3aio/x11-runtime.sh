#!/bin/bash
# Power Macintosh G3 All-in-One: DingusPPC with our patch, no X server and no sound card. The name is the
# daemon's launcher contract. Picture IFB1 -> fb.shm, keys and pointer vicectl/1 -> ctl.sock, sound -> FIFO.
# The hard disk is mapped copy-on-write, so nothing a visitor does reaches the file.
# The process started here boots the machine, stays at its ready desktop and lets visitors use a forked copy;
# "reset" on reset.sock (SH_RESET_CTL_*) makes a fresh one. A relaunch is a cold start.
# Ethernet: the machine's own port, on the retronet tap g3aiorn0 (docs/lab/retronet/STATION-g3aio.md).
set -euo pipefail
STATION="${SH_STATION:?SH_STATION not set, run under streamhost@<station>}"
BASE="${G3AIO_BASE:-/data/vms/streamhost/stations/$STATION}"
ASSETS="${G3AIO_ASSETS:-/data/vms/streamhost/assets/g3aio}"
BIN="$ASSETS/bin/dingusppc"
SHM="$BASE/fb.shm"
CTL="$BASE/ctl.sock"
FIFO="${SH_AUDIO_FIFO:-$BASE/audio.fifo}"
RESET="$BASE/reset.sock"
PIDFILE="$BASE/mame.pid" # the name ensure-, stop-station-x11.sh and reset-tile.sh look for
COPY="$BASE/g3.pid"      # the copy that runs, for the daemon's pause: a link to the kernel's own list

for f in "$BIN" "$ASSETS/media/g3v3.rom" "$ASSETS/media/g3aio.img" "$ASSETS/media/nvram.bin" "$ASSETS/media/pram.bin"; do
  [ -f "$f" ] || {
    echo "g3aio: $f is missing, see docs/guests/g3aio.md" >&2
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
rm -f -- "$PIDFILE" "$COPY" "$SHM" "$CTL" "$RESET"

# The emulator's own directory: it sees $BASE/emu as $BASE. The machine's settings are fresh copies
rm -rf -- "$BASE/emu"
mkdir "$BASE/emu"
cp "$ASSETS/media/nvram.bin" "$ASSETS/media/pram.bin" "$BASE/emu/"
chmod u+w "$BASE/emu/"*

[ -p "$FIFO" ] || { rm -f -- "$FIFO" && mkfifo -m 600 "$FIFO"; }
if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
  # Holds the FIFO open, so that neither side ever waits for the other or gets SIGPIPE
  sleep infinity 3<>"$FIFO" >/dev/null 2>&1 &
  echo $! >"$BASE/afifo-holder.pid"
fi

# The cable. The emulator opens its tap in a network namespace of its own; rn-tapnet.sh puts the way out of
# that namespace on the retronet bridge behind its guard, and nothing starts when that fails. DPPC_NET is
# held by the first process and each copy of it.
TAP=g3aiorn0
NETNS=g3aio-rn
G3AIO_MAC="$(sed -n 's/^RN_G3AIO_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
G3AIO_MAC="${G3AIO_MAC:-02:00:00:00:00:d5}"
kh-emu-netns up "$NETNS" "$TAP" "$TAP" $((400000 + 10#${SH_PORT#54}))
bash "$BASE/rn-tapnet.sh" up

# DPPC_KIOSK: no debugger prompt, and a Macintosh that is switched off starts again.
# DPPC_BOOST_MS: until this time of its own clock it runs as fast as it can, deaf and silent; the desktop
# is up at 31 s of that clock.
export HOME="$BASE" SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
export DPPC_KIOSK=1 DPPC_COW=1 DPPC_SHM="$SHM" DPPC_VICECTL="$CTL" DPPC_FIFO="$FIFO" DPPC_RESET="$RESET"
export DPPC_NET="tap:$TAP" DPPC_NET_MAC="$G3AIO_MAC"
export DPPC_PACE="${G3AIO_PACE:-5}" DPPC_BOOST_MS="${G3AIO_BOOST_MS:-32000}"
export DPPC_KEY_HOLD="${SH_KEY_MIN_HOLD_MS:-45}" DPPC_KEY_GAP="${SH_KEY_MIN_GAP_MS:-15}"
unset DISPLAY
ENVS=(--env HOME)
for name in "${!DPPC_@}"; do ENVS+=(--env "$name"); done

cd "$BASE"
nohup kh-emu-run --dir "$BASE" --work --export fb.shm --export ctl.sock --export reset.sock --rw "$FIFO" \
  --netns "$NETNS" --dev /dev/net/tun "${ENVS[@]}" \
  "$STATION" -- "$BIN" --log-to-stderr --log-verbosity=-3 -m pmg3aio -b "$ASSETS/media/g3v3.rom" \
  --hdd_img "$ASSETS/media/g3aio.img" --rambank1_size 128 --mon_id Multiscan15in --gfxmem_size 4 \
  --start-date 1998-09-01 \
  >"$BASE/g3.log" 2>&1 </dev/null &
echo $! >"$PIDFILE"
ln -s "/proc/$!/task/$!/children" "$COPY"

for _ in $(seq 1 60); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.25
done
echo "g3aio: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL"

# Standby: once the desktop is up nobody needs the machine to run until a visitor comes. The daemon
# continues it. Stopped only between two pictures (an even count), or the daemon could not read one.
word() { od -An -t "u$2" -j "$1" -N "$2" "$SHM" 2>/dev/null | tr -d ' '; }
if [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  (
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    copy() { tr -d ' ' <"$COPY" 2>/dev/null || true; }
    for _ in $(seq 1 300); do
      ours "$p" || exit 0
      [ "$(word 48 4)" = 1 ] && break # the emulator's "ready"
      sleep 1
    done
    sleep "${G3AIO_STANDBY_DELAY_S:-3}"
    for _ in $(seq 1 40); do
      c="$(copy)"
      ours "$c" || exit 0
      kill -STOP "$c"
      sleep 0.05
      n="$(word 24 8)"
      [ -n "$n" ] && [ $((n % 2)) = 0 ] && exit 0
      kill -CONT "$c"
      sleep 0.01
    done
  ) >/dev/null 2>&1 &
fi
