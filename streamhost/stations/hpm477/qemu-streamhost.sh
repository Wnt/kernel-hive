#!/bin/bash
# Launch station 'hpm477' — the HP Color LaserJet Pro MFP M477fdw — with the
# streamhost display wiring. `qemu-streamhost.sh [start]` starts it and returns
# once qmp.sock and qemu.pid are live (ensure-station-qemu.sh contract);
# `qemu-streamhost.sh stop` stops it; `status` shows it; `checkpoint` remakes
# the box-local checkpoint every launch resumes from (see CHECKPOINT below).
#
# THE BINARY IS NOT pve-qemu, AND QEMU IS NOT STARTED HERE DIRECTLY. The
# printer is the emulator project's patched QEMU 11.1.4 (machine hp-neptune,
# TCG, one vCPU, patches 0001-0139: "main25" + E3) plus its Python peers: a NAND bridge, the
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
#   $HPM477_QEMU      qemu-system-arm built on labhost (scripts/provision/build-hpm477-qemu.sh)
#   $HPM477_SEED      the seed unit (NAND, EEPROM, engine NVRAM); copied fresh on EVERY
#                     launch (resetMode restart)
#   $HPM477_CHECKPOINT the checkpoint (emulator E5, station-4): QEMU's state, flash, EEPROM
#                     and the engine's request log of the unit at `responsive` on the home
#                     screen; ~75 MB, box-local like the seed. When it is there every launch
#                     RESUMES it (Ready ~7 s) instead of cold-booting (Ready ~35 s + the
#                     firmware's own start): a launch is a rollback to the checkpoint.
#   /var/lib/kh-$ID/unit   the running unit (StateDirectory; hpemu owns it)
#   /run/kh-$ID/{qmp.sock,qemu.pid}   QEMU's streamhost QMP + pidfile (RuntimeDirectory)
#   $HPM477_DIR/{qmp.sock,qemu.pid}   symlinks to the two above, where streamhost,
#                     labctl and ensure/stop-station-qemu.sh look
#
# Network, HPM477_NET:
#   retronet (the station's default, when rn-tapnet.sh sits next to this file)
#             the printer's NIC on the persistent tap hpm477rn0 on vmbr-rn; it
#             DHCPs 10.99.0.50 from CT 951 (reservation on its EEPROM MAC) and
#             other retronet stations print to it on 9100/515/631. The
#             front end runs `--net tap --unit-addr 10.99.0.50`, so Ready, its
#             /api/print and its SNMP poll all go to the unit's own address.
#   gateway   (rigs) the emulator's own user-space segment: 10.47.7.x from a
#             Python gateway that forwards the printer's services to
#             127.0.0.1:$HPM477_PORT_BASE+port. Scan-to needs the gateway's
#             host peers, so it only works in this mode.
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
PKG="${HPM477_PKG:-/opt/hpemu-main25-e5}"
QEMU="${HPM477_QEMU:-$PKG/bin/qemu-system-arm}"
SEED="${HPM477_SEED:-/data/vms/streamhost/assets/hpm477/seed/m477}"
UI_PORT="${HPM477_UI_PORT:-31477}"
PORT_BASE="${HPM477_PORT_BASE:-31000}"
CPU_QUOTA="${HPM477_CPU_QUOTA:-200%}"
MEM_MAX="${HPM477_MEM_MAX:-2G}"
PACE="${HPM477_PACE:-1}"
TAP="${HPM477_TAP:-hpm477rn0}"
UNIT_ADDR="${HPM477_UNIT_ADDR:-10.99.0.50}"
# A station binds the emulator's lifetime to its daemon; a rig has no daemon unit.
BINDS_TO="${HPM477_BINDS_TO-streamhost@$ID.service}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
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
SELF="$HERE/$(basename "${BASH_SOURCE[0]}")"

stop() {
  systemctl stop "$SVC.service" 2>/dev/null || true
  systemctl reset-failed "$SVC.service" 2>/dev/null || true
  rm -f "$D/qmp.sock" "$D/qemu.pid"
}

# The emulator unit's ExecStopPost (as root): the front end ended with exit
# status 3 = the unit went down by itself (QEMU died, a reset that cannot be done
# in the process, more than four firmware resets in 30 min; station-4
# --exit-on-down). The daemon stays attached to a dead QEMU and never re-attaches
# by itself, so the STATION restarts: its ExecStartPre relaunches the unit (from
# the checkpoint) and the new daemon attaches to it. At most DOWN_MAX times in
# DOWN_WINDOW_S; past that the station is left as it is, loudly.
down_hook() {
  local binds="$1" now n
  [ "${EXIT_CODE:-}" = exited ] && [ "${EXIT_STATUS:-}" = 3 ] || exit 0
  if [ -e "$LAUNCHING" ]; then
    echo "hpm477 down-hook: the unit ended while the launcher runs (it handles that)" >&2
    exit 0
  fi
  [ -n "$binds" ] || {
    echo "hpm477 down-hook: the unit went down by itself; no station unit to restart" >&2
    exit 0
  }
  now="$(date +%s)"
  touch "$DOWN_LOG"
  n="$(awk -v t=$((now - DOWN_WINDOW_S)) '$1 >= t' "$DOWN_LOG" | wc -l)"
  if [ "$n" -ge "$DOWN_MAX" ]; then
    echo "hpm477 down-hook: START LIMIT: the unit went down $n times in ${DOWN_WINDOW_S}s; not restarting $binds (journalctl -u $SVC; $STATE/unit/live/supervisor.log)" >&2
    exit 0
  fi
  echo "$now" >>"$DOWN_LOG"
  echo "hpm477 down-hook: the unit went down by itself (exit 3): restarting $binds ($((n + 1)) of $DOWN_MAX in ${DOWN_WINDOW_S}s)" >&2
  systemctl restart --no-block "$binds"
  exit 0
}

# RECAPTURE: `qemu-streamhost.sh checkpoint` (as root, on labhost, the station's
# own env: a rig sets its HPM477_* as for `start`). Redo it after EVERY re-pin
# (binary, firmware, seed) and whenever --pace or a --qemu-arg device changes:
# the launcher then cold-boots until it is done (it says so in the journal).
#   1. cold-boots the station (COLD_NEXT; restarts $BINDS_TO, or `start` on a rig);
#   2. waits for /api/state.responsive, presses Home, waits until the panel holds
#      still, and REFUSES unless: power on, phase ready, responsive, no firmware
#      reset, every door closed, tray 2 in, no jam, nothing in the paper path or
#      being converted, the launcher's pace, and the panel equal to the home-screen
#      reference "$CKPT.home.png" (box-local; on the first recapture the script
#      saves the panel as "$CKPT.candidate.png" and stops: look at it, rename it);
#   3. `live.py checkpoint` into the state dir (the unit pauses ~4.5 s), installs
#      it as $CKPT (root:$RUN_USER, not world-readable) keeping the old one as
#      $CKPT.prev, and restarts again to PROVE the resume (resumed_from = $CKPT,
#      responsive). Not proven: the new one goes to $CKPT.failed and the old one
#      comes back. Proven: $CKPT.prev is removed (rule 6: retire after proof).
api() { curl -fsS -m 10 "http://127.0.0.1:$UI_PORT/api/$1" "${@:2}"; }
restart_station() {
  if [ -n "$BINDS_TO" ]; then
    systemctl restart "$BINDS_TO"
  else
    "$SELF" start
  fi
}
wait_responsive() { # $1 = timeout s
  local r
  for _ in $(seq 1 $(($1 / 2))); do
    r="$(api state 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print("%s %s" % (d.get("phase"), d.get("responsive")))' 2>/dev/null || true)"
    [ "$r" = "ready True" ] && return 0
    sleep 2
  done
  echo "checkpoint: not responsive after $1 s (phase/responsive: ${r:-none})" >&2
  return 1
}
recapture() {
  local ck_tmp="$STATE/ck.new" prev a b t
  [ -n "$CKPT" ] || {
    echo "checkpoint: HPM477_CHECKPOINT is empty for $ID" >&2
    return 2
  }
  echo "checkpoint: cold-booting $ID" >&2
  touch "$COLD_NEXT"
  restart_station
  wait_responsive 400 || return 1
  if [ -n "$(python3 -c 'import json,sys
d=json.load(open(sys.argv[1])); print(1 if d.get("resumed_from") else "")' "$STATE/unit/live/state.json")" ]; then
    echo "checkpoint: the unit resumed instead of cold-booting; refusing" >&2
    return 1
  fi
  api key -X POST -H 'Content-Type: application/json' -d '{"key":"home"}' >/dev/null
  # Condition wait: two pictures of the panel 1 s apart are the same.
  a=""
  for _ in $(seq 1 30); do
    sleep 1
    b="$(api screen.png | sha256sum)"
    [ "$a" = "$b" ] && break
    a="$b"
  done
  api screen.png >"$STATE/ck-screen.png"
  api state >"$STATE/ck-state.json"
  python3 - "$STATE/ck-state.json" "$STATE/ck-screen.png" "$CKPT.home.png" "$PACE" <<'PYCHECK' || return 1
import json, os, shutil, struct, sys, zlib

def png_rgb(path):
    """Decode an 8-bit RGB/RGBA PNG (what the front end and QEMU write) to rows of bytes."""
    data = open(path, 'rb').read()
    pos, idat, w = 8, b'', None
    while pos < len(data):
        n, typ = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if typ == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', body[:10])
            assert depth == 8 and ctype in (2, 6), 'PNG %s: depth %d colour type %d' % (path, depth, ctype)
            bpp = 3 if ctype == 2 else 4
        elif typ == b'IDAT':
            idat += body
        pos += 12 + n
    raw, stride, rows, prev = zlib.decompress(idat), w * bpp, [], bytearray(w * bpp)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line[j] for j in range(stride) if j % bpp < 3))
        prev = line
    return w, h, rows

state_p, screen_p, ref_p, pace = sys.argv[1:5]
d = json.load(open(state_p))
hw, eng, pages, speed = d.get('hw') or {}, d.get('engine') or {}, d.get('pages') or {}, d.get('speed') or {}
bad = []
if d.get('power') != 'on' or d.get('phase') != 'ready' or d.get('responsive') is not True:
    bad.append('power %s, phase %s, responsive %s' % (d.get('power'), d.get('phase'), d.get('responsive')))
if d.get('reboots'):
    bad.append('%s firmware resets in this power cycle' % d.get('reboots'))
if any((hw.get('doors') or {}).values()) or hw.get('tray2_out'):
    bad.append('a door is open or tray 2 is out: %s' % hw)
if eng.get('jammed') or eng.get('stopped') or eng.get('stuck'):
    bad.append('engine jammed/stopped/sheets stuck: %s' % {k: eng.get(k) for k in ('jammed', 'stopped', 'stuck')})
if (eng.get('last') or [{}])[-1].get('event') == 'sheet-picked':
    bad.append('a sheet is in the paper path (last engine event sheet-picked)')
if pages.get('captured', 0) != pages.get('converted', 0) + pages.get('failed', 0):
    bad.append('pages being converted: %s' % pages)
if hw.get('pace') is not None or str(speed.get('pace')) != pace:
    bad.append('pace %s (page %s), the launcher pins %s' % (speed.get('pace'), hw.get('pace'), pace))
if not os.path.exists(ref_p):
    cand = ref_p[:-len('.png')] + '.candidate.png'
    shutil.copyfile(screen_p, cand)
    bad.append('no home-screen reference %s: the panel now is saved as %s; look at it, and if it is the home '
               'screen rename it to %s and run this again' % (ref_p, cand, ref_p))
else:
    w1, h1, r1 = png_rgb(screen_p)
    w2, h2, r2 = png_rgb(ref_p)
    if (w1, h1) != (w2, h2):
        bad.append('panel %dx%d, reference %dx%d' % (w1, h1, w2, h2))
    else:
        diff = sum(1 for y in range(h1) for x in range(0, w1 * 3, 3) if r1[y][x:x + 3] != r2[y][x:x + 3])
        if diff > w1 * h1 // 100:                  # 1 %: the status line may change, the screen may not
            bad.append('the panel is not the home screen: %d of %d pixels differ from %s (now: %s)' % (
                diff, w1 * h1, ref_p, screen_p))
for b in bad:
    print('checkpoint: REFUSED: ' + b, file=sys.stderr)
sys.exit(1 if bad else 0)
PYCHECK
  rm -rf "$ck_tmp"
  python3 -I "$PKG/hw-emu/harness/live/live.py" checkpoint --unit "$STATE/unit" --dir "$ck_tmp" || return 1
  rm -rf "$CKPT.new"
  cp -a "$ck_tmp" "$CKPT.new"
  rm -rf "$ck_tmp"
  chown -R "root:$RUN_USER" "$CKPT.new"
  chmod -R u=rwX,g=rX,o= "$CKPT.new"
  cp "$STATE/ck-screen.png" "$CKPT.new/screen-at-checkpoint.png"
  prev=""
  if [ -d "$CKPT" ]; then
    rm -rf "$CKPT.prev"
    mv "$CKPT" "$CKPT.prev"
    prev="$CKPT.prev"
  fi
  mv "$CKPT.new" "$CKPT"
  echo "checkpoint: installed $CKPT; proving the resume" >&2
  t="$(date +%s)"
  restart_station
  if [ "$(python3 -c 'import json,sys
d=json.load(open(sys.argv[1])); print((d.get("resumed_from") or {}).get("dir") or "")' "$STATE/unit/live/state.json" 2>/dev/null)" = "$CKPT" ] &&
    wait_responsive 120; then
    echo "checkpoint: PROVEN: resumed from $CKPT, responsive $(($(date +%s) - t)) s after the restart" >&2
    rm -rf "$CKPT.prev"
    return 0
  fi
  echo "checkpoint: the new checkpoint did NOT resume; it is kept as $CKPT.failed" >&2
  rm -rf "$CKPT.failed"
  mv "$CKPT" "$CKPT.failed"
  [ -n "$prev" ] && mv "$prev" "$CKPT"
  restart_station
  return 1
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
  down-hook)
    down_hook "${2:-}"
    ;;
  checkpoint)
    recapture
    exit $?
    ;;
  start) ;;
  *)
    echo "usage: $0 [start|stop|status|checkpoint]" >&2
    exit 2
    ;;
esac

for f in "$QEMU" "$PKG/hw-emu/harness/live/ui/frontend.py" \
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
if [ "$NET" = retronet ]; then
  # Contained BEFORE QEMU exists (set -e): the tap, its vmbr-rn slave and the
  # fail-closed guard chain, all read back out of the kernel.
  RN_TAP_USER="$RUN_USER" "$HERE/rn-tapnet.sh" up
  net_args=(--net tap --tap "$TAP" --unit-addr "$UNIT_ADDR")
  dev_props=(-p "DeviceAllow=/dev/net/tun rw")
fi

props=(
  -p "User=$RUN_USER"
  -p "Group=$RUN_USER"
  -p NoNewPrivileges=yes
  -p ProtectSystem=strict
  -p RemoveIPC=yes
  -p DevicePolicy=closed
  "${dev_props[@]}"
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
  -p "Environment=HPEMU_ROOT=$PKG HPEMU_QEMU=$QEMU HPEMU_RUNS=$STATE/runs"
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
# down_hook restarts the station. A stop, SIGTERM or the page's power button end
# with 0.
# --checkpointable (station-4): the engine model keeps its request log, so the
# running unit can be checkpointed (`$0 checkpoint`). It changes nothing else.
# --pace is FIXED here: a checkpoint resumes only at the pace it was made at (the
# page's /api/pace is not routed to visitors, and the unit is fresh every launch).
launch() {
  systemd-run --quiet --collect --unit "$SVC" "${props[@]}" \
    /usr/bin/python3 -I "$PKG/hw-emu/harness/live/ui/frontend.py" start --foreground --exit-on-down \
    --unit "$STATE/unit" --ui-port "$UI_PORT" --snmp-s 0 --pace "$PACE" --page-workers 2 --warm-reset \
    --no-respawn --checkpointable "$@" \
    "${net_args[@]}" \
    --display dbus,p2p=on --qmp "$RT/qmp.sock" --qemu-pidfile "$RT/qemu.pid" \
    --sandbox "${HPM477_SANDBOX:-on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny}" \
    --qemu-name "streamhost-$ID" --qemu "$QEMU" \
    --qemu-arg=-device --qemu-arg=usb-bcm43143,port=1 \
    --qemu-arg=-global --qemu-arg=hp-neptune-faxspi.gpio-in=2 \
    --qemu-arg=-global --qemu-arg=hp-neptune-panel.abs-input=on \
    --qemu-arg=-global --qemu-arg=hp-neptune-lcd.dirty-rows=on
  ln -sfn "$RT/qmp.sock" "$D/qmp.sock"
  ln -sfn "$RT/qemu.pid" "$D/qemu.pid"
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

# The supervisor's phase, from its own state file (root reads the unit dir).
live_phase() {
  python3 -c 'import json,sys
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
    echo "hpm477: a cold boot was asked for (checkpoint recapture)" >&2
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

live_net=gateway
[ "$NET" = retronet ] && live_net=tap
if resume_ok "$live_net"; then
  fresh_unit
  t0="$(date +%s.%N)"
  launch --from-checkpoint "$CKPT"
  if wait_resumed; then
    echo "hpm477: resumed from $CKPT, Ready $(python3 -c "import sys; print('%.1f' % (float(sys.argv[2]) - float(sys.argv[1])))" "$t0" "$(date +%s.%N)") s after the launch" >&2
    exit 0
  fi
  # A failed resume does not boot by itself: end it (it may hang loading) and boot.
  # Its logs outlive the fresh unit in /run (for the emulator project).
  systemctl kill --signal=SIGKILL "$SVC.service" 2>/dev/null || true
  stop
  tail -n 200 "$STATE/unit/live/supervisor.log" "$STATE/unit/ui/power.log" \
    "$STATE/unit/live/run/qemu.log" >"/run/kh-$ID.resume-failed.log" 2>&1 || true
  echo "hpm477: the resume from $CKPT failed (phase $(live_phase)); cold boot instead. Its logs: /run/kh-$ID.resume-failed.log" >&2
fi
fresh_unit
launch
wait_qmp && exit 0
echo "hpm477: QMP/pidfile did not appear; journalctl -u $SVC.service; $STATE/unit/live/supervisor.log" >&2
exit 1
