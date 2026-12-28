#!/bin/bash
# Symbolics XL1200 with Genera 8.3: xl1200-emu with our patch, no X server and no sound card. The name is the
# daemon's launcher contract. Picture IFB1 -> fb.shm, keys and an absolute pointer mamectl/1 -> ctl.sock,
# sound -> FIFO. The disk is read-only: what Genera writes stays in the emulator's memory.
# Every start restores the checkpoint `golden`; "LOADST golden" on ctl.sock is the reset of a running machine.
# Ethernet: the machine's own port, on the retronet tap symbolicsrn0 (docs/lab/retronet/STATION-symbolics.md).
#
# XL1200_COLD=1 starts without the checkpoint, at the prompt of the FEP, and SAVEST then writes to $BASE/emu
# (docs/guests/symbolics.md, The checkpoint).
set -euo pipefail
STATION="${SH_STATION:?SH_STATION not set, run under streamhost@<station>}"
BASE="${XL1200_BASE:-/data/vms/streamhost/stations/$STATION}"
ASSETS="${XL1200_ASSETS:-/data/vms/streamhost/assets/symbolics}"
BIN="$ASSETS/bin/ivory-xl1200"
DISK="$ASSETS/media/genera.vhd"
STATE="$ASSETS/state"
SHM="$BASE/fb.shm"
CTL="$BASE/ctl.sock"
FIFO="${SH_AUDIO_FIFO:-$BASE/audio.fifo}"
PIDFILE="$BASE/mame.pid" # the name ensure-, stop-station-x11.sh and reset-tile.sh look for
COLD="${XL1200_COLD:-0}"

NEED=("$BIN" "$DISK" "$ASSETS/media/rom.dump" "$ASSETS/media/fep8.raw" "$ASSETS/media/xl.nvram")
[ "$COLD" = 1 ] || NEED+=("$STATE/golden.snap")
for f in "${NEED[@]}"; do
  [ -f "$f" ] || {
    echo "symbolics: $f is missing, see docs/guests/symbolics.md" >&2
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

# The emulator's own directory: it sees $BASE/emu as $BASE. Settings and the small second disk are fresh copies.
rm -rf -- "$BASE/emu"
mkdir "$BASE/emu"
cp "$ASSETS/media/fep8.raw" "$ASSETS/media/xl.nvram" "$BASE/emu/"
chmod u+w "$BASE/emu/"*

[ -p "$FIFO" ] || { rm -f -- "$FIFO" && mkfifo -m 600 "$FIFO"; }
if [ ! -f "$BASE/afifo-holder.pid" ] || ! kill -0 "$(cat "$BASE/afifo-holder.pid")" 2>/dev/null; then
  # Holds the FIFO open, so that neither side ever waits for the other or gets SIGPIPE
  sleep infinity 3<>"$FIFO" >/dev/null 2>&1 &
  echo $! >"$BASE/afifo-holder.pid"
fi

# The cable. The emulator opens its tap in a network namespace of its own; rn-tapnet.sh puts the way out of
# that namespace on the retronet bridge behind its guard, and nothing starts when that fails.
TAP=symbolicsrn0
NETNS=symbolics-rn
MAC="$(sed -n 's/^RN_SYMBOLICS_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1 | tr -d '\042\047')"
MAC="${MAC:-02:00:00:00:00:db}"
kh-emu-netns up "$NETNS" "$TAP" "$TAP" $((400000 + 10#${SH_PORT#54}))
bash "$BASE/rn-tapnet.sh" up

# --rtc-y2k-shift: Genera's calendar is 28 years behind, on the same weekday.
# --vme-ivpv: the emulator's own card. Genera's driver for it, on the disk, gives the absolute pointer and lets
# the emulator rest when Lisp has nothing to do.
export HOME="$BASE" KH_SHM_PATH="$SHM" KH_CTL_SOCK="$CTL" KH_AUDIO_FIFO="$FIFO" KH_STATE_DIR="$STATE"
ARGS=(--headless --rom "$ASSETS/media/rom.dump" --disk-overlay "$DISK" --scsi-disk "1:$BASE/fep8.raw"
  --nvram "$BASE/xl.nvram" --ram-mw 16 --rtc-y2k-shift --clock realtime --vme-ivpv
  --eth-tap "$TAP" --eth-mac "$MAC")
SHOW=(--ro "$ASSETS/bin")
if [ "$COLD" = 1 ]; then
  KH_STATE_DIR="$BASE"
else
  ARGS+=(--load "$STATE/golden.snap")
  SHOW+=(--ro "$STATE")
fi
unset DISPLAY

cd "$BASE"
nohup kh-emu-run --dir "$BASE" --work --export fb.shm --export ctl.sock --rw "$FIFO" "${SHOW[@]}" \
  --netns "$NETNS" --dev /dev/net/tun --env HOME \
  "$STATION" -- "$BIN" "${ARGS[@]}" \
  >"$BASE/xl1200.log" 2>&1 </dev/null &
echo $! >"$PIDFILE"

for _ in $(seq 1 60); do
  [ -S "$CTL" ] && [ -s "$SHM" ] && break
  sleep 0.25
done
echo "symbolics: pid=$(cat "$PIDFILE") shm=$SHM ctl=$CTL cold=$COLD"

# Standby: nobody needs the machine to run until a visitor comes. The daemon continues it. Stopped only
# between two pictures (an even count), or the daemon could not read one.
if [ "$COLD" != 1 ] && [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  (
    sleep "${XL1200_STANDBY_DELAY_S:-20}"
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
