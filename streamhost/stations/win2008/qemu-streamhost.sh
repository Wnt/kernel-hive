#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'win2008' (slot 159): Windows Server 2008 on an Itanium 2. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-10, docs/lab/MUSEUM-QEMU.md: machine itanium2-vpc, TCG.
# docs/guests/win2008.md
#
# keep-tbs=on: a reset keeps the translated code of the pages that it did not change. Without it
# the first pencil strokes in Paint after every reset are straight lines. warm-up.py draws in Paint
# before the daemon starts, so the first visitor after a start has the translations too. It takes
# about a minute.
#
# SCREEN: 1280x1024 in 32-bit colour.
#
# POINTER: absolute, the usb-tablet that is built into the machine.
#
# FIRMWARE: nvram.bin in the station's directory is the EFI boot menu and is written by the guest.
#
# NETWORK: a bridged port on the retronet (rn-tapnet.sh), static address 10.99.0.5, no default
# route. The MAC is in the golden's device state: the real one is RN_WIN2008_MAC in the box's
# registry/local.env, the placeholder below is for the public repo.
set -e
D=/data/vms/streamhost/stations/win2008
Q=/opt/qemu-museum-10
DISK=$D/disk.qcow2 # overlay on assets/win2008/win2008-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock"
RN_WIN2008_MAC="$(sed -n 's/^RN_WIN2008_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_WIN2008_MAC="${RN_WIN2008_MAC:-02:00:00:00:00:05}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run win2008 -- "$Q/bin/qemu-system-ia64" -L "$Q/share/qemu" \
  -name streamhost-win2008 \
  -accel tcg,keep-tbs=on -M itanium2-vpc,nvram=$D/nvram.bin -m 2G \
  -drive file=$DISK,format=qcow2 \
  -drive media=cdrom,readonly=on \
  -netdev tap,id=rn0,ifname=win2008rn0,script=no,downscript=no \
  -net nic,netdev=rn0,macaddr="$RN_WIN2008_MAC" \
  -display dbus,p2p=on -audio none \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
if [ -n "$LOADVM" ]; then
  timeout -k 30 110 "$D/warm-up.py" "$D/qmp.sock" 3 || echo "warm-up: failed, the first strokes will be slow"
fi
echo "station win2008 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54159 loadvm='${LOADVM:-<none>}'"
