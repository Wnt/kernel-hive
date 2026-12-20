#!/bin/bash
# Launch station 'hpm477' — the HP Color LaserJet Pro MFP M477fdw — with the
# streamhost display wiring. `qemu-streamhost.sh [start]` starts it and returns
# once qmp.sock and qemu.pid are live (ensure-station-qemu.sh contract);
# `qemu-streamhost.sh stop` stops it; `status` shows it.
#
# THE BINARY IS NOT pve-qemu, AND QEMU IS NOT STARTED HERE DIRECTLY. The
# printer is the emulator project's patched QEMU 11.1.4 (machine hp-neptune,
# TCG, one vCPU, build "main25") plus its Python peers: a NAND bridge, the
# print-engine peer, the page-image workers, a user-space L2 gateway, and the
# operator front end (hw-emu/harness/live/ui/frontend.py) that owns them all
# and serves the hardware-plane API (/api/touch, /api/door, ...) on loopback.
# The front end runs as the main process of a transient systemd service:
#   - DynamicUser=yes        an unprivileged, per-run uid; no files of its own
#                            outside StateDirectory/RuntimeDirectory
#   - CPUQuota / MemoryMax   2 cores / 2 GB by default (the brief's budget)
#   - ProtectSystem=strict, ProtectHome, PrivateTmp, NoNewPrivileges (implied
#     by DynamicUser) and QEMU's own seccomp filter (-sandbox, qemu-exec.sh)
# The firmware is untrusted guest code; the patched device models are the
# escape surface. Nothing here is writable by it except its own state dir.
#
# FILES (no firmware in this repo — box-local only):
#   $HPM477_PKG/hw-emu/{harness,machine}, $HPM477_PKG/tools/out/goldens/hpn-20201022/inputs
#                     the emulator harness and the firmware inputs (flash.bin, stage2.bin, ...)
#   $HPM477_QEMU      qemu-system-arm built on labhost (scripts/provision/build-hpm477-qemu.sh)
#   $HPM477_SEED      the seed unit (NAND, EEPROM, engine NVRAM); copied fresh on EVERY
#                     launch, so a launch is a cold boot of the seed (resetMode restart)
#   /var/lib/kh-$ID/unit   the running unit (StateDirectory; the dynamic user owns it)
#   /run/kh-$ID/{qmp.sock,qemu.pid}   QEMU's streamhost QMP + pidfile (RuntimeDirectory)
#   $HPM477_DIR/{qmp.sock,qemu.pid}   symlinks to the two above, where streamhost,
#                     labctl and ensure/stop-station-qemu.sh look
#
# Network: the emulator's own user-space segment (live mode `gateway`): the
# printer gets 10.47.7.x from a Python gateway that forwards its services to
# 127.0.0.1:$HPM477_PORT_BASE+port. No tap, nothing of the fleet's. The
# retronet tap is H6/E1 (rule 15: no rn-tapnet.sh until proven).
#
# A rig runs this with HPM477_ID/HPM477_DIR/ports namespaced (docs/guests/hpm477.md).
set -euo pipefail

ID="${HPM477_ID:-hpm477}"
case "$ID" in *[!a-z0-9-]* | '')
  echo "bad HPM477_ID '$ID'" >&2
  exit 2
  ;;
esac
D="${HPM477_DIR:-/data/vms/streamhost/stations/$ID}"
PKG="${HPM477_PKG:-/opt/hpemu-main25}"
QEMU="${HPM477_QEMU:-$PKG/bin/qemu-system-arm}"
SEED="${HPM477_SEED:-/data/vms/streamhost/assets/hpm477/seed/m477}"
UI_PORT="${HPM477_UI_PORT:-31477}"
PORT_BASE="${HPM477_PORT_BASE:-31000}"
CPU_QUOTA="${HPM477_CPU_QUOTA:-200%}"
MEM_MAX="${HPM477_MEM_MAX:-2G}"
PACE="${HPM477_PACE:-1}"
# A station binds the emulator's lifetime to its daemon; a rig has no daemon unit.
BINDS_TO="${HPM477_BINDS_TO-streamhost@$ID.service}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SVC="kh-$ID-emu"
STATE="/var/lib/kh-$ID"
RT="/run/kh-$ID"

stop() {
  systemctl stop "$SVC.service" 2>/dev/null || true
  systemctl reset-failed "$SVC.service" 2>/dev/null || true
  rm -f "$D/qmp.sock" "$D/qemu.pid"
}

case "${1:-start}" in
  stop)
    stop
    exit 0
    ;;
  status)
    systemctl status --no-pager "$SVC.service" || true
    exit 0
    ;;
  start) ;;
  *)
    echo "usage: $0 [start|stop|status]" >&2
    exit 2
    ;;
esac

for f in "$QEMU" "$PKG/hw-emu/harness/live/ui/frontend.py" \
  "$PKG/tools/out/goldens/hpn-20201022/inputs/inputs.json" "$SEED/unit.json" "$HERE/qemu-exec.sh"; do
  [ -e "$f" ] || {
    echo "hpm477: missing $f (box-local package; docs/guests/hpm477.md)" >&2
    exit 1
  }
done
mkdir -p "$D"
stop

# The unit: a fresh copy of the seed. systemd re-owns StateDirectory to the
# run's dynamic uid at start, so root prepares it here.
install -d -m 0700 /var/lib/private
rm -rf "/var/lib/private/kh-$ID"
mkdir -p "/var/lib/private/kh-$ID"
cp -a "$SEED" "/var/lib/private/kh-$ID/unit"
# The station dir is root-only (0700) and StateDirectory is mounted noexec, so
# the dynamic user runs a root-owned copy of the wrapper from /usr/local/libexec
# (read-only to it under ProtectSystem=strict).
WRAP="/usr/local/libexec/kh/$ID/qemu-exec.sh"
install -d -m 0755 "$(dirname "$WRAP")"
install -m 0555 "$HERE/qemu-exec.sh" "$WRAP"

live_args="$(python3 -I -c 'import json,sys; print(json.dumps(sys.argv[1:]))' \
  --qemu "$WRAP" \
  --icount "shift=0,sleep=on,align=off,pace=$PACE" \
  --port-base "$PORT_BASE" --scan off --page-workers 2 \
  --qemu-arg=-device --qemu-arg=usb-bcm43143,port=1 \
  --qemu-arg=-global --qemu-arg=hp-neptune-faxspi.gpio-in=2)"

props=(
  -p DynamicUser=yes
  -p "StateDirectory=kh-$ID"
  -p "RuntimeDirectory=kh-$ID"
  -p "CPUQuota=$CPU_QUOTA"
  -p "MemoryMax=$MEM_MAX"
  -p MemorySwapMax=0
  -p TasksMax=512
  -p LimitFSIZE=2G
  -p PrivateTmp=yes
  -p ProtectHome=yes
  -p "RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6"
  -p Nice=5
  -p "WorkingDirectory=$STATE"
  -p "Environment=HPEMU_ROOT=$PKG HPEMU_QEMU=$QEMU HPEMU_RUNS=$STATE/runs HPM477_QEMU=$QEMU HPM477_RT=$RT HPM477_ID=$ID"
)
# BindsTo without After= (as ensure-station-qemu.sh does for qcap scopes): the
# launcher runs in the daemon's ExecStartPre, so After= would deadlock the start.
[ -n "$BINDS_TO" ] && props+=(-p "BindsTo=$BINDS_TO")

systemd-run --quiet --collect --unit "$SVC" "${props[@]}" \
  /usr/bin/python3 -I "$PKG/hw-emu/harness/live/ui/frontend.py" serve \
  --unit "$STATE/unit" --ui-port "$UI_PORT" --snmp-s 0 --live-args "$live_args"

ln -sfn "$RT/qmp.sock" "$D/qmp.sock"
ln -sfn "$RT/qemu.pid" "$D/qemu.pid"
# Condition wait (not a guess): QEMU's QMP socket and pidfile exist. The front
# end powers the unit on itself; QEMU appears after the NAND bridge and the
# engine peer are up (seconds).
for _ in $(seq 1 240); do
  [ -S "$D/qmp.sock" ] && [ -s "$D/qemu.pid" ] && exit 0
  systemctl is-active --quiet "$SVC.service" || break
  sleep 0.5
done
echo "hpm477: QMP/pidfile did not appear; journalctl -u $SVC.service; $STATE/unit/live/supervisor.log" >&2
exit 1
