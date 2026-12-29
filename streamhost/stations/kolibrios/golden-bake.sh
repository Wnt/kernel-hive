#!/bin/bash
# ============================================================================
# golden-bake.sh -- make the 'kolibrios' golden from a cold boot of the retronet CD.
#   TILE_DIR=/data/vms/sandbox/<own dir> [KOLIBRI_ISO=<iso>] golden-bake.sh
# Runs in a clone directory, never beside the running station: both would own the one tap and address.
# The scene is the 1280x1024 desktop with the ICQ client signed on and minimised. Look at bake_*.ppm afterwards: they
# are the proof (HiveBot's greeting, the desktop, the restored desktop).
# Stops its own QEMU, by pidfile. Afterwards wait 15 minutes before the first restore on the retronet
# (docs/lab/retronet/STATION-kolibrios.md).
# ============================================================================
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"
BASE="${TILE_DIR:?a clone directory}"
export TILE_DIR
if [ "$(readlink -f "$BASE")" = /data/vms/streamhost/stations/kolibrios ] && systemctl is-active -q streamhost@kolibrios; then
  echo "the station is running: bake in a clone directory" >&2
  exit 1
fi
k() { python3 "$H/kolmouse.py" "$BASE/qmp.sock" "$@"; }
stop_qemu() {
  [ -s "$BASE/qemu.pid" ] || return 0
  local p
  p="$(cat "$BASE/qemu.pid")"
  kill "$p" 2>/dev/null || return 0
  for _ in $(seq 40); do
    kill -0 "$p" 2>/dev/null || return 0
    sleep 0.25
  done
  kill -9 "$p"
}
trap stop_qemu EXIT

cp "$H/state.qcow2.base-empty" "$BASE/state.qcow2"
bash "$H/qemu-setup.sh"
# the boot menu waits for five seconds: a, Down, Enter = 1280x1024; Enter boots; n = do not save the choice
k sleep 1.2 key a sleep 1 key down sleep 0.3 key ret sleep 0.5 shot "$BASE/bake_menu.ppm" key ret sleep 1 key n
k sleep "${BOOT_WAIT:-45}" dclick 237 961 sleep "${ICQ_WAIT:-20}" shot "$BASE/bake_icq.ppm"
k click 756 110 sleep 3 move 640 760 sleep 2 shot "$BASE/bake_desktop.ppm"
[ "$(head -c 15 "$BASE/bake_desktop.ppm" | tr '\n' ' ')" = "P6 1280 1024 25" ] || {
  echo "not a 1280x1024 screen" >&2
  exit 1
}
k savevm golden sleep 1 dclick 33 26 sleep 3 shot "$BASE/bake_dirty.ppm" loadvm golden cont sleep 0.5 shot "$BASE/bake_restored.ppm"
qemu-img snapshot -U -l "$BASE/state.qcow2" | awk '{print $2}' | grep -qx golden
ls -l "$BASE"/bake_*.ppm
