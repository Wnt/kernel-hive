#!/usr/bin/env bash
# The SGI Fuel station's launcher: Iris in a systemd-nspawn container, frames,
# input and sound through its own planes.
#
# stations/indyr4400/x11-runtime.sh explains every step. What differs: the Fuel
# profile with VPro V12 graphics at 1280x1024, one raw disk with an overlay and
# no X server. Guest RAM is a shared memory object, so /dev/shm in the container
# must hold more than 512 MB.
# The container has no network. The guest's Ethernet is a unix socket in run/, and
# rn-wire.py outside carries its frames to the station's tap on vmbr-rn
# (IRIS_NET=retronet; off unplugs it).
# IRIS_IDLE_LOOP is this disk's kernel's idle loop: idler to the end of idlerunq
# in `nm -Bp /unix`. Without it the emulator takes other loops for idle and the
# boot stands still for minutes; with the wrong range it never rests.
# A snapshot names the host architecture and the binary: "golden" is baked here,
# with IRIS_STATE= and IRIS_STATE_RW=1 (docs/guests/fuel.md).
# state/jit holds the code the recompiler made while the golden was baked. Making
# it takes this host minutes; the station only reads it.
set -euo pipefail
TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${IRIS_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${IRIS_ASSETS:-/data/vms/streamhost/assets/$TILE}"
BIN="${IRIS_BIN:-$ASSETS/iris}"
ROOTFS="${IRIS_ROOTFS:-$ASSETS/rootfs}"
DISK="${IRIS_DISK:-/data/vms/streamhost/assets/fuel/disk/irix6530-fuel.raw}"
GEOM="${IRIS_GEOM:-1280x1024}"
BANKS="${IRIS_MEM_BANKS:-[256, 256]}"
UIDBASE="${IRIS_UID_BASE:?a free 65536 id range}"
STATE="${IRIS_STATE:-}"
IDLE_LOOP="${IRIS_IDLE_LOOP:-c000000000265920-c000000000265ec0}"
MACHINE="kh-$TILE"
WORK="$BASE/work"
RUN="$BASE/run"
STATE_DIR="$BASE/state"
SHM="${SH_SHM_PATH:-$RUN/fb.shm}"
CTL="${SH_MAMECTL_SOCK:-$RUN/ctl.sock}"
AFIFO="${SH_AUDIO_FIFO:-$RUN/audio.fifo}"
MONITOR="${IRIS_MONITOR_ADDR:-127.0.0.1:18888}"
PROVENANCE="${KH_PROVENANCE:-strict}"
KEYMAP="${SH_MAMESOCK_KEYMAP:-$BASE/fuel.keymap}"
PIDFILE="$BASE/mame.pid"
NPIDFILE="$BASE/nspawn.pid"
LOG="$BASE/iris.log"
INNER="$BASE/nspawn-inner.sh"
[ -f "$INNER" ] || INNER="$(dirname "$(readlink -f "$0")")/nspawn-inner.sh"
RESET="$BASE/kh-reset.sh"
[ -f "$RESET" ] || RESET="$(dirname "$(readlink -f "$0")")/kh-reset.sh"
WPIDFILE="$BASE/wire.pid"
NET="${IRIS_NET:-off}"
NETSOCK="$RUN/net.sock"
WIRE="$BASE/rn-wire.py"
[ -f "$WIRE" ] || WIRE="$(dirname "$(readlink -f "$0")")/rn-wire.py"
TAPNET="$BASE/rn-tapnet.sh"
[ -f "$TAPNET" ] || TAPNET="$(dirname "$(readlink -f "$0")")/rn-tapnet.sh"
# The real address is box-local. It must keep SGI's prefix, or IRIX finds no ec0.
GUEST_MAC="${RN_TAP_GUEST_MAC:-$(sed -n 's/^[[:space:]]*RN_FUEL_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1 | tr -d '\042\047')}"
say() { printf 'iris[%s]: %s\n' "$TILE" "$*"; }
die() {
  printf 'iris[%s]: %s\n' "$TILE" "$*" >&2
  exit 1
}
[ -x "$BIN" ] || die "no iris binary at $BIN — run tiles/fuel.sh"
[ -f "$DISK" ] || die "no IRIX disk asset at $DISK — run tiles/fuel.sh"
[ -d "$ROOTFS/usr" ] && [ -f "$ROOTFS/etc/os-release" ] ||
  die "no container rootfs skeleton at $ROOTFS — run tiles/fuel.sh"
[ -f "$INNER" ] || die "missing $INNER (it travels as an emit --aux-file)"
[ -f "$RESET" ] || die "missing $RESET (it travels as an emit --aux-file)"
[ -s "$KEYMAP" ] || die "no mamectl keymap at $KEYMAP"
case "$NET" in
  retronet)
    [ -n "$GUEST_MAC" ] || die "IRIS_NET=retronet needs RN_FUEL_MAC in registry/local.env"
    [ -f "$TAPNET" ] || die "IRIS_NET=retronet needs $TAPNET (box-deploy installs it)"
    [ -f "$WIRE" ] || die "missing $WIRE (it travels as an emit --aux-file)"
    ;;
  off) ;;
  *) die "unknown IRIS_NET=$NET (retronet | off)" ;;
esac
station_emu_pids() {
  find /proc -mindepth 2 -maxdepth 2 -name exe -lname "$ASSETS/*" \
    -printf '%h\n' 2>/dev/null |
    sed 's#^/proc/##' |
    grep -E '^[0-9]+$' |
    grep -vx "$$" || true
}
station_nspawn_pid() {
  local p
  p="$(cat "$NPIDFILE" 2>/dev/null || true)"
  case "$p" in '' | *[!0-9]*) return 1 ;; esac
  [ "$(readlink "/proc/$p/exe" 2>/dev/null)" = "$(readlink -f "$(command -v systemd-nspawn)")" ] || return 1
  grep -qz -- "--machine=$MACHINE" "/proc/$p/cmdline" 2>/dev/null || return 1
  printf '%s\n' "$p"
}
reap_wire() {
  local p
  p="$(cat "$WPIDFILE" 2>/dev/null || true)"
  case "$p" in '' | *[!0-9]*) return 0 ;; esac
  if grep -qzx -- "$NETSOCK" "/proc/$p/cmdline" 2>/dev/null; then kill -TERM "$p" 2>/dev/null || true; fi
  rm -f "$WPIDFILE"
}
reap_previous() {
  local p
  if p="$(station_nspawn_pid)"; then kill -TERM "$p" 2>/dev/null || true; fi
  for p in $(station_emu_pids); do
    kill -CONT "$p" 2>/dev/null || true
    kill -TERM "$p" 2>/dev/null || true
  done
  for _ in $(seq 1 40); do
    [ -z "$(station_emu_pids)" ] && ! station_nspawn_pid >/dev/null && return 0
    sleep 0.25
  done
  for p in $(station_emu_pids) $(station_nspawn_pid || true); do
    kill -CONT "$p" 2>/dev/null || true
    kill -KILL "$p" 2>/dev/null || true
  done
  sleep 0.5
  [ -z "$(station_emu_pids)" ]
}
# shellcheck source=/dev/null
. /usr/local/lib/nspawn-unix-export.sh || {
  echo "iris[$TILE]: /usr/local/lib/nspawn-unix-export.sh missing — box-deploy --apply installs it" >&2
  exit 1
}
PREV_INIT="$(nspawn_init_pids "$(cat "$NPIDFILE" 2>/dev/null || true)")"
nspawn_stop_container "$(cat "$NPIDFILE" 2>/dev/null || true)" || true
reap_previous ||
  die "previous iris still alive after SIGKILL: $(station_emu_pids | tr '\n' ' ')— refusing to start a second one into one mapping"
reap_wire
rm -f "$PIDFILE" "$NPIDFILE"
KH_STATION_DIR="$BASE" KH_CHECKPOINT="${STATE:-golden}" KH_SAVES_DIR="$STATE_DIR"
export KH_STATION_DIR KH_CHECKPOINT KH_SAVES_DIR
# shellcheck source=/dev/null
. "$RESET"
if [ -n "$STATE" ]; then
  kh_reset_preflight
  STATE="$KH_STATE"
fi
rm -rf "$WORK" "$RUN"
mkdir -p "$WORK/tmp" "$RUN" "$STATE_DIR"
mkfifo -m 660 "$AFIFO"
ln -sfn "$DISK" "$WORK/disk.raw"
ln -sfn /state "$WORK/saves"
# The PROM boots IRIX by itself, on the graphics console, only with this NVRAM.
cp "$ASSETS/nvram.bin" "$ASSETS/flash.bin" "$WORK/"
NETDEV='type = "none"'
[ "$NET" = off ] || NETDEV="type = \"net\"
backend = \"stream:unix:$NETSOCK\"
mac = \"$GUEST_MAC\""
cat >"$WORK/iris.toml" <<TOML
banks    = $BANKS
nvram    = "/work/nvram.bin"
monitor_port = ${MONITOR##*:}
[machine]
profile = "fuel_ip34"
cpu = "r14000"
flash = "/work/flash.bin"
l1_port = 8882
[[devices]]
type = "vpro"
model = "v12"
[[devices]]
type = "hdd"
at = "scsi0/t1"
path = "/work/disk.raw"
overlay = true
[[devices]]
$NETDEV
at = "ethernet"
[[devices]]
type = "ice1724"
at = "xio14/pci0/1"
[[devices]]
type = "audio"
at = "xio14/pci0/1/audio"
backend = "file:$AFIFO"
TOML
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$INNER" "$WORK/nspawn-inner.sh"
chown -R "$UIDBASE:$UIDBASE" "$WORK" "$RUN"
chown "$UIDBASE:$UIDBASE" "$STATE_DIR"
if [ "$NET" = retronet ]; then
  # The guard, then the wire, then the machine. The wire outlives a LOADST.
  RN_TAP_GUEST_MAC="$GUEST_MAC" bash "$TAPNET" up || die "rn-tapnet.sh up failed: refusing to start on the bridge unguarded"
  python3 -I "$WIRE" --sock "$NETSOCK" --tap "${RN_TAP_IF:-fuelrn0}" --mac "$GUEST_MAC" --uid "$UIDBASE" \
    >"$BASE/wire.log" 2>&1 </dev/null &
  echo $! >"$WPIDFILE"
  for _ in $(seq 1 40); do
    [ -S "$NETSOCK" ] && break
    kill -0 "$(cat "$WPIDFILE")" 2>/dev/null || die "rn-wire.py died: $(cat "$BASE/wire.log")"
    sleep 0.1
  done
  [ -S "$NETSOCK" ] || die "rn-wire.py made no socket at $NETSOCK"
fi
STATE_BIND=(--bind-ro="$STATE_DIR:/state")
[ "${IRIS_STATE_RW:-0}" = 1 ] && STATE_BIND=(--bind="$STATE_DIR:/state")
BINDS=(--bind="$WORK:/work" --bind="$RUN" "${STATE_BIND[@]}")
BINDS+=(--bind="$WORK/tmp:/tmp")
# shellcheck disable=SC2086 # a pid list
nspawn_sweep_init $PREV_INIT || exit 1
nspawn_export_clear "$MACHINE" || exit 1
# Two cores at most: the 3D demos would take more. ensure-station-x11.sh runs
# this in a scope of its own, so the daemon's video and sound are not held back.
# Memory: a visitor's browser fills the JIT's page pool, and the scope's default 3G
# then killed the emulator after a restore.
SCOPE="$(sed -n 's#.*/\(qcap-'"$TILE"'-[0-9]*\.scope\).*#\1#p' /proc/self/cgroup)"
if [ -n "$SCOPE" ]; then
  systemctl set-property --runtime "$SCOPE" CPUQuotaPeriodSec=20ms CPUQuota="${IRIS_CPU_QUOTA:-200%}" \
    MemoryMax="${IRIS_MEMORY_MAX:-6G}" || say "no CPU and memory limits on $SCOPE" >&2
fi
# A restored desktop may rest at once; a cold boot keeps its busy first minute.
WARMUP=60
[ -z "$STATE" ] || WARMUP=0
nohup systemd-nspawn \
  --quiet --register=no --keep-unit --as-pid2 \
  --machine="$MACHINE" --uuid="$(printf '%032x' "$UIDBASE")" \
  --directory="$ROOTFS" --read-only \
  --private-users="$UIDBASE:65536" --private-users-ownership=off \
  --private-network \
  "${NSPAWN_HARDEN_ARGS[@]}" \
  --bind-ro=/usr --bind-ro=/etc/ld.so.cache --bind-ro=/etc/alternatives --bind-ro=/etc/fonts \
  --bind-ro="$BIN" --bind-ro="$DISK" \
  "${BINDS[@]}" \
  --setenv=IRIS_BIN="$BIN" --setenv=IRIS_IDLE_LOOP="$IDLE_LOOP" \
  --setenv=IRIS_SHM_PATH="$SHM" --setenv=IRIS_SHM_GEOMETRY="$GEOM" \
  --setenv=IRIS_CTL_SOCK="$CTL" --setenv=IRIS_CTL_SCREEN="$GEOM" \
  --setenv=IRIS_STATE="$STATE" \
  --setenv=IRIS_TIMER_SPIN_US=0 --setenv=IRIS_VPRO_SWAP_INTERVAL=2 --setenv=IRIS_IDLE_WARMUP_SECS="$WARMUP" --setenv=IRIS_JIT_CACHE=1 --setenv=IRIS_JIT_CACHE_DIR=/state/jit \
  --setenv=IRIS_CI_OVERLAY_DIR=/work --setenv=IRIS_MONITOR_ADDR="$MONITOR" \
  --setenv=KH_PROVENANCE="$PROVENANCE" \
  --setenv=IRIS_WORK=/work \
  --setenv=HOME=/work \
  --kill-signal=SIGTERM --console=pipe \
  /bin/bash /work/nspawn-inner.sh \
  >"$LOG" 2>&1 </dev/null &
echo $! >"$NPIDFILE"
nspawn_limit_userns "$(cat "$NPIDFILE")" || exit 1
alive_or_die() {
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    say "the container died at launch — tail of $LOG:" >&2
    tail -30 "$LOG" >&2
    exit 1
  }
}
IPID=""
for _ in $(seq 1 240); do
  IPID="$(station_emu_pids | head -1)"
  [ -n "$IPID" ] && break
  alive_or_die
  sleep 0.25
done
[ -n "$IPID" ] || die "iris did not appear in 60 s — tail of $LOG: $(tail -30 "$LOG")"
echo "$IPID" >"$PIDFILE"
TRIES=480
[ -n "$STATE" ] || TRIES=3600
for _ in $(seq 1 "$TRIES"); do
  [ -s "$SHM" ] && break
  alive_or_die
  sleep 0.25
done
[ -s "$SHM" ] || die "no frame published to $SHM"
say "pid=$IPID nspawn=$(cat "$NPIDFILE") uidbase=$UIDBASE audio=$AFIFO geom=$GEOM state=${STATE:-<none: COLD BOOT, one to a few minutes of PROM and IRIX>}"
if [ -n "$STATE" ]; then kh_reset_confirm 180; fi
if [ -n "${SH_IDLE_PAUSE_PIDFILE:-}" ] && [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ]; then
  (
    sleep "${IRIS_STANDBY_DELAY_S:-120}"
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    [ -n "$p" ] || exit 0
    exe="$(readlink "/proc/$p/exe" 2>/dev/null)"
    [ "${exe% (deleted)}" = "$(readlink -f "$BIN")" ] || exit 0
    kill -STOP "$p" 2>/dev/null &&
      printf 'iris[%s]: standby — frozen at the scene (pid %s; first session wakes it)\n' "$TILE" "$p"
  ) &
fi
