#!/bin/bash
# Launch station 'xserve' (slot 243): Mac OS X Server 10.5 Leopard on an Xserve G4
# (RackMac1,2 as QEMU mac99) under TCG. Kill only by pidfile.
#
# BINARY: /opt/qemu-g4cube, shared with the Cube: it has the PowerPC checkpoint
# patches (0013, 0015-0020). Do not replace it without a restore test here too.
#
# MODEL: QEMU calls its machine PowerMac3,1 at 450 MHz, which 10.5 refuses. The
# boot-command renames it to RackMac1,2, an Xserve that 10.5 supports.
#
# NETWORK: a sungem card on a hub with nothing else on it. The server needs a card
# with a link and an address of its own; no packet can leave this process.
#
# POINTER: usb-tablet, absolute. Leopard stretches a tablet by 1/0.85 around the
# middle of the screen; station.env takes that back with scale and offset.
# TCG: a warm restart of the guest hangs on mac99. Restore is the way back.
set -e
D=/data/vms/streamhost/stations/xserve
Q=/opt/qemu-g4cube
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
M='RackMac1,2'
BOOT="dev / \" $M\" encode-string \" model\" property \" $M\" encode-string \" MacRISC2\" encode-string encode+ \" MacRISC\" encode-string encode+ \" Power Macintosh\" encode-string encode+ \" compatible\" property device-end boot hd:,\\\\:tbxi"
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run xserve -- "$Q/bin/qemu-system-ppc" -L "$Q/share/qemu" \
  -name streamhost-xserve \
  -accel tcg,tb-size=512 -m 1536 \
  -machine mac99,via=pmu -cpu 7455 \
  -g 1024x768x32 \
  -display dbus,p2p=on \
  -nic hubport,hubid=0,model=sungem \
  -device usb-tablet \
  -rtc base=utc,clock=vm \
  -prom-env "boot-args=" -prom-env "boot-command=$BOOT" \
  -drive file=$D/disk.qcow2,format=qcow2,cache=writeback,discard=unmap,detect-zeroes=unmap,index=0 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
QPID=$!
for _ in $(seq 1 60); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  kill -0 "$QPID" 2>/dev/null || {
    echo "station xserve: QEMU ended at start, see $D/qemu.log" >&2
    exit 1
  }
  sleep 0.5
done
echo "station xserve qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock loadvm='${LOADVM:-<none: cold boot>}'"
