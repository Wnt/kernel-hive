#!/bin/bash
# Launch station 'hpm477' — the HP Color LaserJet Pro MFP M477fdw — with the
# streamhost display wiring. `qemu-streamhost.sh [start]` starts it and returns
# once qmp.sock and qemu.pid are live (ensure-station-qemu.sh contract);
# `qemu-streamhost.sh stop` stops it; `status` shows it; `checkpoint` remakes
# the box-local checkpoint every launch resumes from (see CHECKPOINT below).
#
# THE BINARY IS NOT pve-qemu, AND QEMU IS NOT STARTED HERE DIRECTLY. The
# printer is the museum's own QEMU (docs/lab/MUSEUM-QEMU.md; machine hp-neptune,
# TCG, one vCPU) plus the emulator project's Python peers: a NAND bridge, the
# print-engine peer, the page-image workers, a user-space L2 gateway, and the
# operator front end (hw-emu/harness/live/ui/frontend.py) that owns them all
# and serves the hardware-plane API (/api/touch, /api/door, ...) on loopback.
# The front end (`frontend.py start --foreground`, the project's station mode)
# runs as the main process of a transient systemd service and builds the whole
# QEMU command line itself, display, second QMP, pidfile, seccomp and NIC
# included; SIGTERM powers the unit off cleanly (KillMode=mixed, so only the
# front end gets it; up to minutes from a unit still starting):
#   - User=hpemu             a static, unprivileged system user (made here on
#                            first launch) — static because it must OWN the
#                            retronet tap, which a DynamicUser uid cannot
#   - CPUQuota / MemoryMax   2 cores / 2 GB by default (the brief's budget)
#   - ProtectSystem=strict, ProtectHome, PrivateTmp, NoNewPrivileges,
#     DevicePolicy=closed (+ /dev/net/tun on the retronet) and QEMU's own
#     seccomp filter (--sandbox)
# The firmware is untrusted guest code; the patched device models are the
# escape surface. Nothing here is writable by it except its own state dir.
#
# FILES (no firmware in this repo — box-local only):
#   $HPM477_PKG/hw-emu/{harness,machine}, $HPM477_PKG/tools/out/goldens/hpn-20201022/inputs
#                     the emulator harness and the firmware inputs (flash.bin, stage2.bin, ...)
#   $HPM477_QEMU      qemu-system-arm built on labhost (scripts/provision/build-museum-qemu.sh)
#   $HPM477_SEED      the seed unit (NAND, EEPROM, engine NVRAM); copied fresh on EVERY
#                     launch (resetMode restart). m477-demo (station-8): m477 after HP's
#                     update for the same build, so the reserved flash holds the stored
#                     report pages and the panel's Demo Page prints; m477 is the rollback
#   $HPM477_CHECKPOINT the checkpoint (emulator E5, station-4): QEMU's state, flash, EEPROM
#                     and the engine's request log of the unit on the home screen past the
#                     Wi-Fi module's start (firmware.wifi_started; checkpoint.sh); ~75 MB, box-local like the seed. When it is there every launch
#                     RESUMES it (Ready ~7 s) instead of cold-booting (Ready ~35 s + the
#                     firmware's own start): a launch is a rollback to the checkpoint.
#   /var/lib/kh-$ID/unit   the running unit (StateDirectory; hpemu owns it)
#   /run/kh-$ID/{qmp.sock,qemu.pid}   QEMU's streamhost QMP + pidfile (RuntimeDirectory)
#   $HPM477_DIR/{qmp.sock,qemu.pid}   symlinks to the two above, where streamhost,
#                     labctl and ensure/stop-station-qemu.sh look
#
# Network, HPM477_NET:
#   retronet (the station's default, when rn-tapnet.sh sits next to this file)
#             the unit and its phone book run in a network namespace of their own
#             (rn-netns.sh): the printer's tap and the front end's 10.99.0.250 on
#             a small bridge, whose uplink hpm477rn0 is on vmbr-rn. labhost's
#             loopback, the LAN and its routes are not in there. The printer DHCPs
#             10.99.0.50 from CT 951 (reservation on its EEPROM MAC) and other
#             retronet stations print to it on 9100/515/631. The front end runs
#             `--net tap --unit-addr 10.99.0.50`, so Ready, its /api/print and its
#             SNMP poll all go to the unit's own address. The gallery server keeps
#             asking 127.0.0.1:$HPM477_UI_PORT: kh-$ID-ui.socket listens there and
#             a systemd-socket-proxyd inside the namespace passes it on.
#             HPM477_UPLINK= (empty) leaves the uplink out: a rig that resumes the
#             station's own checkpoint and that the retronet never sees.
#   gateway   (rigs) the emulator's own user-space segment: 10.47.7.x from a
#             Python gateway that forwards the printer's services to
#             127.0.0.1:$HPM477_PORT_BASE+port. Scan-to needs the gateway's
#             host peers, so it only works in this mode (the station's scan
#             destinations are copy and scan-to-browser, which work on both).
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
PKG="${HPM477_PKG:-/opt/hpemu-main25-e20}"
QEMU="${HPM477_QEMU:-/opt/qemu-museum-16/bin/qemu-system-arm}"
# The firmware's busy-wait loops, which QEMU skips. The list is box-local (docs/lab/MUSEUM-QEMU.md).
SPIN="${HPM477_SPIN_TABLE-/data/vms/streamhost/assets/qemu-museum/m477-spin-table.txt}"
SEED="${HPM477_SEED:-/data/vms/streamhost/assets/hpm477/seed/m477-demo}"
UI_PORT="${HPM477_UI_PORT:-31477}"
PORT_BASE="${HPM477_PORT_BASE:-31000}"
CPU_QUOTA="${HPM477_CPU_QUOTA:-200%}"
MEM_MAX="${HPM477_MEM_MAX:-2G}"
PACE="${HPM477_PACE:-1}"
UPLINK="${HPM477_UPLINK-hpm477rn0}"
UNIT_ADDR="${HPM477_UNIT_ADDR:-10.99.0.50}"
FRONT_ADDR="${HPM477_FRONT_ADDR:-10.99.0.250}"
# A station binds the emulator's lifetime to its daemon; a rig has no daemon unit.
BINDS_TO="${HPM477_BINDS_TO-streamhost@$ID.service}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PHONEBOOK="${HPM477_PHONEBOOK:-/data/kernel-hive/scripts/phone/phonebook.py}"
SVC="kh-$ID-emu"
RUN_USER="${HPM477_USER:-hpemu}"
NET="${HPM477_NET:-}"
if [ -z "$NET" ]; then
  NET=gateway
  [ "$ID" = hpm477 ] && [ -x "$HERE/rn-tapnet.sh" ] && NET=retronet
fi
STATE="/var/lib/kh-$ID"
RT="/run/kh-$ID"
# CHECKPOINT. A checkpoint resumes only on the binary (sha256), firmware, devices,
# network kind, clock options (--pace) and engine arguments it was made with; the
# supervisor refuses anything else before QEMU starts, and a failed resume does
# NOT boot by itself. So this launcher falls back to a cold boot whenever the
# resume is not at Ready within HPM477_RESUME_TIMEOUT s. Rigs set their own (or
# none: an empty value is "always cold-boot").
CKPT_DEFAULT=""
[ "$ID" = hpm477 ] && CKPT_DEFAULT=/data/vms/streamhost/assets/hpm477/checkpoint
CKPT="${HPM477_CHECKPOINT-$CKPT_DEFAULT}"
RESUME_TIMEOUT="${HPM477_RESUME_TIMEOUT:-60}"
COLD_NEXT="/run/kh-$ID.cold-next" # `checkpoint` touches it: the next launch cold-boots
LAUNCHING="/run/kh-$ID.launching" # while it exists a front end that ends is not "down"
DOWN_LOG="/run/kh-$ID.down-restarts"
DOWN_MAX="${HPM477_DOWN_MAX:-3}"              # station restarts after the unit went down by
DOWN_WINDOW_S="${HPM477_DOWN_WINDOW_S:-1800}" # itself, at most this many in this window
POWER_LOG="/run/kh-$ID.power-restarts"
POWER_MAX="${HPM477_POWER_MAX:-30}" # station restarts after a power-off from the page, in DOWN_WINDOW_S
SELF="$HERE/$(basename "${BASH_SOURCE[0]}")"
# The firmware-halt watchdog (station-7): `watch`, start_watch.
# shellcheck source=streamhost/stations/hpm477/watchdog.sh
. "$HERE/watchdog.sh"

stop() {
  systemctl stop "$WATCH_SVC.service" 2>/dev/null || true
  systemctl stop "kh-$ID-phonebook.service" "kh-$ID-doorbell.service" 2>/dev/null || true
  systemctl stop "kh-$ID-ui.socket" "kh-$ID-ui.service" 2>/dev/null || true
  systemctl stop "$SVC.service" 2>/dev/null || true
  systemctl reset-failed "$SVC.service" 2>/dev/null || true
  rm -f "$D/qmp.sock" "$D/qemu.pid"
}

# The unit's directory belongs to the unit: what is in it is read as its user, so a
# name in there never stands for a file only root may read.
as_unit() { runuser -u "$RUN_USER" -- "$@"; }

# The emulator unit's ExecStopPost (as root): the front end ended with exit
# status 3 (--exit-on-down) = the unit is gone and this front end will not start
# another QEMU. Two causes:
#   - it went down by itself (QEMU died, a reset that cannot be done in the
#     process, more than four firmware resets in 30 min; station-4): a CRASH,
#     at most DOWN_MAX restarts in DOWN_WINDOW_S; past that the station is left
#     as it is, loudly;
#   - a visitor switched it off with the power button on the page (station-5:
#     the power-off ends the front end with 3, so the station comes back on its
#     own). Not a crash and never counted against DOWN_MAX; its own, looser cap
#     POWER_MAX only stops a power-button loop. The front end's own log says
#     which ("powered off from the page: ending the front end ...").
# The daemon stays attached to a dead QEMU and never re-attaches by itself, so
# the STATION restarts: its ExecStartPre relaunches the unit (from the
# checkpoint) and the new daemon attaches to it.
down_hook() {
  local binds="$1" now n log="$DOWN_LOG" max="$DOWN_MAX" why="the unit went down by itself"
  [ "${EXIT_CODE:-}" = exited ] && [ "${EXIT_STATUS:-}" = 3 ] || exit 0
  if [ -e "$LAUNCHING" ]; then
    echo "hpm477 down-hook: the unit ended while the launcher runs (it handles that)" >&2
    exit 0
  fi
  [ -n "$binds" ] || {
    echo "hpm477 down-hook: the unit went down by itself; no station unit to restart" >&2
    exit 0
  }
  # The front end's last word on why it ended (its log: "<time> <text>").
  if as_unit grep -a 'ending the front end with exit status' "$STATE/unit/ui/front.log" 2>/dev/null | tail -n 1 |
    grep -q 'powered off from the page'; then
    log="$POWER_LOG" max="$POWER_MAX" why="a visitor switched it off from the page"
  fi
  now="$(date +%s)"
  touch "$log"
  n="$(awk -v t=$((now - DOWN_WINDOW_S)) '$1 >= t' "$log" | wc -l)"
  if [ "$n" -ge "$max" ]; then
    echo "hpm477 down-hook: START LIMIT: $why $n times in ${DOWN_WINDOW_S}s; not restarting $binds (journalctl -u $SVC; $STATE/unit/live/supervisor.log)" >&2
    exit 0
  fi
  echo "$now" >>"$log"
  echo "hpm477 down-hook: $why (exit 3): restarting $binds ($((n + 1)) of $max in ${DOWN_WINDOW_S}s, $(basename "$log"))" >&2
  systemctl restart --no-block "$binds"
  exit 0
}

# RECAPTURE: `qemu-streamhost.sh checkpoint` — checkpoint.sh beside this file
# (sourced; it uses this file's variables). docs/guests/hpm477.md "Reset".

case "${1:-start}" in
  stop)
    stop
    exit 0
    ;;
  status)
    systemctl status --no-pager "$SVC.service" || true
    exit 0
    ;;
  down-hook)
    down_hook "${2:-}"
    ;;
  watch)
    watch_loop
    exit 0
    ;;
  checkpoint)
    # shellcheck source=streamhost/stations/hpm477/checkpoint.sh
    . "$HERE/checkpoint.sh"
    recapture
    exit $?
    ;;
  start) ;;
  *)
    echo "usage: $0 [start|stop|status|checkpoint|watch]" >&2
    exit 2
    ;;
esac

for f in "$QEMU" ${SPIN:+"$SPIN"} "$PKG/hw-emu/harness/live/ui/frontend.py" \
  "$PKG/tools/out/goldens/hpn-20201022/inputs/inputs.json" "$SEED/unit.json"; do
  [ -e "$f" ] || {
    echo "hpm477: missing $f (box-local package; docs/guests/hpm477.md)" >&2
    exit 1
  }
done
mkdir -p "$D"
touch "$LAUNCHING"
trap 'rm -f "$LAUNCHING"' EXIT
stop

getent passwd "$RUN_USER" >/dev/null ||
  useradd --system --user-group --no-create-home --home-dir /nonexistent \
    --shell /usr/sbin/nologin "$RUN_USER"

# The unit: a fresh copy of the seed, owned by the run user. (A DynamicUser
# launch of an older launcher left it under /var/lib/private: cleared too.)
fresh_unit() {
  rm -rf "/var/lib/private/kh-$ID" "/var/lib/kh-$ID"
  install -d -m 0750 -o "$RUN_USER" -g "$RUN_USER" "/var/lib/kh-$ID"
  cp -a "$SEED" "/var/lib/kh-$ID/unit"
  chown -R "$RUN_USER:$RUN_USER" "/var/lib/kh-$ID/unit"
}
# The QEMU wrapper of the pre-E3 launcher (qemu-exec.sh) is gone: its root-owned copy too.
rm -rf "/usr/local/libexec/kh/$ID"

net_args=(--net gateway --port-base "$PORT_BASE" --scan off)
dev_props=()
# Sockets reach loopback and the printer, whatever a page or an answer names.
net_props=(-p IPAddressDeny=any -p IPAddressAllow=localhost)
if [ "$NET" = retronet ]; then
  # Contained BEFORE QEMU exists (set -e): the namespace, its uplink's place on
  # vmbr-rn, and a fail-closed guard chain for each of the two addresses behind it.
  FRONT_MAC=02:00:00:00:00:fa
  RN_NS="kh-$ID" RN_NS_UPLINK="$UPLINK" RN_TAP_USER="$RUN_USER" RN_TAP_GUEST_IP="$UNIT_ADDR" \
    RN_NS_FRONT_IP="$FRONT_ADDR" RN_NS_FRONT_MAC="$FRONT_MAC" "$HERE/rn-netns.sh" up
  if [ -n "$UPLINK" ]; then
    RN_TAP_IF="$UPLINK" RN_TAP_GUEST_IP="$UNIT_ADDR" "$HERE/rn-tapnet.sh" up
    RN_TAP_IF="$UPLINK" RN_TAP_GUEST_IP="$FRONT_ADDR" RN_TAP_GUEST_MAC="$FRONT_MAC" \
      RN_TAP_IN_CHAIN=HPM477UI-IN "$HERE/rn-tapnet.sh" up
  fi
  net_args=(--net tap --tap tap0 --unit-addr "$UNIT_ADDR")
  dev_props=(-p "DeviceAllow=/dev/net/tun rw")
  net_props+=(-p "IPAddressAllow=$UNIT_ADDR" -p "NetworkNamespacePath=/run/netns/kh-$ID")
fi

props=(
  -p "User=$RUN_USER"
  -p "Group=$RUN_USER"
  -p NoNewPrivileges=yes
  -p ProtectSystem=strict
  -p RemoveIPC=yes
  -p DevicePolicy=closed
  "${dev_props[@]}"
  "${net_props[@]}"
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
  # SIGTERM to the front end alone: it powers the unit off and ends with status
  # 0, ~7 s from Ready, measured 132 s from a unit still starting (NOTES: >= 330).
  -p KillMode=mixed
  -p TimeoutStopSec=330
  -p "WorkingDirectory=$STATE"
  -p "Environment=HPEMU_ROOT=$PKG HPEMU_QEMU=$QEMU HPEMU_RUNS=$STATE/runs${SPIN:+ HPEMU_MPROPS=spin-table=$SPIN}"
)
# BindsTo without After= (as ensure-station-qemu.sh does for qcap scopes): the
# launcher runs in the daemon's ExecStartPre, so After= would deadlock the start.
[ -n "$BINDS_TO" ] && props+=(-p "BindsTo=$BINDS_TO")
# exit status 3 (--exit-on-down) restarts the station: down_hook above. `+` = as root.
props+=(-p "ExecStopPost=+/usr/bin/env HPM477_ID=$ID /bin/bash $SELF down-hook $BINDS_TO")

# The panel through the stream (E3, patches 0138/0139): the LCD announces only
# the rows that changed, and the panel is an absolute pointer of QEMU's input
# layer, so the daemon's dbus-abs Mouse.SetAbsPosition/Press/Release is a touch.
# --warm-reset (station-3): a reset the FIRMWARE asks for (an orderly restart,
# an assert) is a QMP system_reset inside the same QEMU process, so the pid, the
# tap, the second QMP monitor, the pidfile and the D-Bus display the daemon is
# attached to all stay.
# --no-respawn + --exit-on-down (station-4): the supervisor never starts a second
# QEMU; when the unit goes down by itself the front end ends with status 3 and
# down_hook restarts the station. A stop or SIGTERM ends with 0; a power-off from
# the page ends with 3 as well (station-5), and down_hook restarts the station.
# --checkpointable (station-4): the engine model keeps its request log, so the
# running unit can be checkpointed (`$0 checkpoint`). It changes nothing else.
# --pace is FIXED here: a checkpoint resumes only at the pace it was made at (the
# page's /api/pace is not routed to visitors, and the unit is fresh every launch).
# --discard-on-stop (station-5): when the unit ends for good (stop, SIGTERM, a
# power-off from the page, QEMU gone) QEMU is ended at once, with no flash settle
# and no NAND/EEPROM write-back: every launch starts from the checkpoint or the
# seed in a fresh unit dir anyway, so a Restore no longer waits on a clean
# power-off of a unit it throws away.
# The scanner (station-5, patch 0140): the feeder's sheets A4 long (the model's
# default is Letter: the last 18 mm of an A4 document would not be scanned) and
# the originals at the library's 150 dpi (else each one is resampled, 26 MB). A
# checkpoint does NOT record -global values: it must be made with this same line.
# The front end writes the documents into the unit dir (ui/originals, ui/feeder)
# and QEMU (same user, under -sandbox) opens them when one is set.
# --keep-pages 50 (station-6, operator Q3): only the newest 50 printed pages stay
# listed, older images are removed. Since station-6 the front end also adds
# `-object filter-dump,...,file=jobs.pcap` to QEMU by itself (who sent which
# job): written in the unit's live/run/, its read blocks punched out again (ext4:
# ~1 MB on disk), its LENGTH bounded by the front end's own 2 GiB RLIMIT_FSIZE,
# where QEMU stops the dump for the rest of that launch (docs/guests/hpm477.md).
# Since station-8 the front end begins jobs.pcap anew in the running QEMU once
# --job-capture-max MiB (HPM477_JOB_CAPTURE_MAX, default 256) of it were read.
launch() {
  systemd-run --quiet --collect --unit "$SVC" "${props[@]}" \
    /usr/bin/python3 -I "$PKG/hw-emu/harness/live/ui/frontend.py" start --foreground --exit-on-down \
    --unit "$STATE/unit" --ui-port "$UI_PORT" --snmp-s 0 --pace "$PACE" --page-workers 2 --warm-reset --keep-pages 50 \
    --job-capture-max "${HPM477_JOB_CAPTURE_MAX:-256}" --no-respawn --checkpointable --discard-on-stop "$@" \
    "${net_args[@]}" \
    --display dbus,p2p=on --qmp "$RT/qmp.sock" --qemu-pidfile "$RT/qemu.pid" \
    --sandbox "${HPM477_SANDBOX:-on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny}" \
    --qemu-name "streamhost-$ID" --qemu "$QEMU" \
    --qemu-arg=-device --qemu-arg=usb-bcm43143,port=1 \
    --qemu-arg=-global --qemu-arg=hp-neptune-faxspi.gpio-in=2 \
    --qemu-arg=-global --qemu-arg=hp-neptune-panel.abs-input=on \
    --qemu-arg=-global --qemu-arg=hp-neptune-lcd.dirty-rows=on \
    --qemu-arg=-global --qemu-arg=hp-neptune-scanmotor.adf-sheet-counts=18545 \
    --qemu-arg=-global --qemu-arg=hp-neptune-scanpipe.original-dpi=150
  ln -sfn "$RT/qmp.sock" "$D/qmp.sock"
  ln -sfn "$RT/qemu.pid" "$D/qemu.pid"
  start_ui
}

# The front end's port on labhost's loopback: the listening socket is made out here, the
# proxy that serves it runs in the unit's namespace, where the front end listens. Both end
# with the unit, so the port is free for whatever starts next.
start_ui() {
  [ "$NET" = retronet ] || return 0
  systemctl reset-failed "kh-$ID-ui.service" "kh-$ID-ui.socket" 2>/dev/null || true
  systemd-run --quiet --collect --unit "kh-$ID-ui" \
    --socket-property="ListenStream=127.0.0.1:$UI_PORT" --socket-property=TriggerLimitIntervalSec=0 \
    --socket-property="BindsTo=$SVC.service" -p "BindsTo=$SVC.service" \
    -p DynamicUser=yes -p ProtectSystem=strict -p ProtectHome=yes -p PrivateDevices=yes \
    -p NoNewPrivileges=yes -p "RestrictAddressFamilies=AF_UNIX AF_INET" -p MemoryMax=64M \
    -p IPAddressDeny=any -p IPAddressAllow=localhost -p "NetworkNamespacePath=/run/netns/kh-$ID" \
    /usr/lib/systemd/systemd-socket-proxyd "127.0.0.1:$UI_PORT"
}

# Condition wait (not a guess): QEMU's QMP socket and pidfile exist. The front
# end powers the unit on itself; QEMU appears after the NAND bridge and the
# engine peer are up (seconds).
wait_qmp() {
  for _ in $(seq 1 240); do
    [ -S "$D/qmp.sock" ] && [ -s "$D/qemu.pid" ] && return 0
    systemctl is-active --quiet "$SVC.service" || return 1
    sleep 0.5
  done
  return 1
}

# The supervisor's phase, from its own state file.
live_phase() {
  as_unit python3 -I -c 'import json,sys
try: print(json.load(open(sys.argv[1])).get("phase") or "-")
except Exception: print("-")' "$STATE/unit/live/state.json"
}

# A resume is good once the unit is at Ready (its listeners answer) with the
# checkpoint loaded; it is bad when the front end ended (exit 3), the phase is
# crashed/failed, or RESUME_TIMEOUT passes.
wait_resumed() {
  local ph
  for _ in $(seq 1 $((RESUME_TIMEOUT * 2))); do
    systemctl is-active --quiet "$SVC.service" || return 1
    ph="$(live_phase)"
    case "$ph" in
      ready) [ -S "$D/qmp.sock" ] && [ -s "$D/qemu.pid" ] && return 0 ;;
      crashed | failed) return 1 ;;
    esac
    sleep 0.5
  done
  return 1
}

# Worth trying: a checkpoint is there, no cold boot was asked for, and it was made
# by this binary on this kind of network (cheap checks; the supervisor checks all).
resume_ok() {
  if [ -e "$COLD_NEXT" ]; then # consumed by THIS launch, checkpoint or not
    rm -f "$COLD_NEXT"
    echo "hpm477: a cold boot was asked for (checkpoint recapture, or a halt the checkpoint carried)" >&2
    return 1
  fi
  [ -n "$CKPT" ] && [ -f "$CKPT/checkpoint.json" ] || return 1
  if ! runuser -u "$RUN_USER" -- test -r "$CKPT/vm.mig"; then
    echo "hpm477: checkpoint $CKPT not readable by $RUN_USER (every parent needs o+x): cold boot" >&2
    return 1
  fi
  local why
  why="$(python3 -c 'import hashlib,json,sys
m=json.load(open(sys.argv[1]))
h=hashlib.sha256(open(sys.argv[2],"rb").read()).hexdigest()
if (m.get("qemu") or {}).get("sha256") != h: print("made by QEMU %s, this is %s" % (str((m.get("qemu") or {}).get("sha256"))[:12], h[:12]))
elif m.get("net_mode") != sys.argv[3]: print("made on net %s, this is %s" % (m.get("net_mode"), sys.argv[3]))' \
    "$CKPT/checkpoint.json" "$QEMU" "$1")"
  if [ -n "$why" ]; then
    echo "hpm477: checkpoint $CKPT not usable ($why): cold boot; remake it: $SELF checkpoint" >&2
    return 1
  fi
  return 0
}

# The other fax machines' numbers go into the printer's own phone book, through its web
# page and beside the launch (docs/lab/MUSEUM-PHONE.md). A printer without them still
# works, so nothing here can fail a launch.
start_phonebook() {
  [ "$NET" = retronet ] || return 0
  systemctl stop "kh-$ID-phonebook.service" 2>/dev/null || true
  systemd-run --quiet --collect --unit "kh-$ID-phonebook" -p "BindsTo=$SVC.service" -p "After=$SVC.service" \
    -p Nice=10 -p MemoryMax=64M -p DynamicUser=yes "${net_props[@]}" \
    /usr/bin/python3 -I "$PHONEBOOK" --printer "http://$UNIT_ADDR" || true
}

# Wakes the paused unit for a print job or anything else that comes over the retronet
# (doorbell.py). A rig without an uplink hears nobody, and its checkpoint is made paused.
start_doorbell() {
  [ "$NET" = retronet ] && [ -n "$UPLINK" ] || return 0
  local mac
  mac="$(curl -s -m 4 "http://127.0.0.1:$UI_PORT/api/state" | python3 -c '
import json, sys
print((json.load(sys.stdin).get("printer") or {}).get("mac") or "")' 2>/dev/null || true)"
  systemctl stop "kh-$ID-doorbell.service" 2>/dev/null || true
  systemctl reset-failed "kh-$ID-doorbell.service" 2>/dev/null || true
  systemd-run --quiet --collect --unit "kh-$ID-doorbell" -p "BindsTo=$SVC.service" -p "After=$SVC.service" \
    -p "NetworkNamespacePath=/run/netns/kh-$ID" -p Restart=always -p RestartSec=1 -p MemoryMax=64M \
    -p "CapabilityBoundingSet=CAP_NET_RAW CAP_DAC_OVERRIDE" -p NoNewPrivileges=yes -p PrivateDevices=yes \
    -p "RestrictAddressFamilies=AF_UNIX AF_PACKET" -p ProtectSystem=strict -p ProtectHome=yes \
    -p ReadWritePaths=/run/streamhost/wake \
    /usr/bin/python3 -I "$HERE/doorbell.py" --qmp "$RT/qmp.sock" --lease "/run/streamhost/wake/$ID.lease" \
    --unit-addr "$UNIT_ADDR" --unit-mac "$mac" --ui-port "$UI_PORT" || true
}

# The checkpoint remembers the MAC address the bridge had when it was made, and a
# bridge's address follows its ports. Until the printer asks again, minutes later,
# its answers to labhost go nowhere: what a visitor prints from the page is lost.
# A question from labhost tells it the address of today.
greet_printer() {
  [ "$NET" = retronet ] || return 0
  arping -c 3 -w 3 -I "${RN_TAP_BRIDGE:-vmbr-rn}" "$UNIT_ADDR" >/dev/null 2>&1 ||
    echo "hpm477: the printer did not answer an ARP request from labhost" >&2
}

live_net=gateway
[ "$NET" = retronet ] && live_net=tap
if resume_ok "$live_net"; then
  fresh_unit
  t0="$(date +%s.%N)"
  launch --from-checkpoint "$CKPT"
  if wait_resumed; then
    echo "hpm477: resumed from $CKPT, Ready $(python3 -c "import sys; print('%.1f' % (float(sys.argv[2]) - float(sys.argv[1])))" "$t0" "$(date +%s.%N)") s after the launch" >&2
    greet_printer
    # station-9: the checkpoint's wifi_started and firmware error (watchdog.sh).
    if resume_check; then
      start_watch
      start_doorbell
      start_phonebook
      exit 0
    fi
    why="it carried a firmware error"
  else
    why="phase $(live_phase)"
  fi
  # A failed resume does not boot by itself: end it (it may hang loading) and boot.
  # Its logs outlive the fresh unit in /run (for the emulator project).
  systemctl kill --signal=SIGKILL "$SVC.service" 2>/dev/null || true
  stop
  as_unit tail -n 200 "$STATE/unit/live/supervisor.log" "$STATE/unit/ui/power.log" \
    "$STATE/unit/live/run/qemu.log" >"/run/kh-$ID.resume-failed.log" 2>&1 || true
  echo "hpm477: the resume from $CKPT failed ($why); cold boot instead. Its logs: /run/kh-$ID.resume-failed.log" >&2
fi
fresh_unit
launch
if wait_qmp; then
  start_watch
  start_doorbell
  start_phonebook
  exit 0
fi
echo "hpm477: QMP/pidfile did not appear; journalctl -u $SVC.service; $STATE/unit/live/supervisor.log" >&2
exit 1
