#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'hp370' (slot 157): HP 9000 Model 370, HP-UX 7.0 with Windows/9000. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-8, docs/lab/MUSEUM-QEMU.md: machine hp9k370, a 68030 in TCG.
# docs/guests/hp370.md
#
# SCREEN: the 98550A display, 1280x1024 in 256 colours.
#
# POINTER: absolute, HP's 46087A graphics tablet on the HIL loop (hp300-hi.tablet=on). Windows/9000
# is from before X and multiplies a mouse by 1.625 with no setting for it, so a mouse drifts away
# from the visitor's hand. It maps the tablet to the whole screen.
#
# NETWORK: a bridged port on the retronet (rn-tapnet.sh), static address 10.99.0.49, no default
# route. The MAC is in the golden's device state: the real one is RN_HP370_MAC in the box's
# registry/local.env, the placeholder below is for the public repo.
set -e
D=/data/vms/streamhost/stations/hp370
A=/data/vms/streamhost/assets/hp370
Q=/opt/qemu-museum-8
DISK=$D/disk.qcow2 # overlay on the base disk in $A
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock"
RN_HP370_MAC="$(sed -n 's/^RN_HP370_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_HP370_MAC="${RN_HP370_MAC:-02:00:00:00:00:31}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run hp370 -- "$Q/bin/qemu-system-m68k" -L "$Q/share/qemu" \
  -name streamhost-hp370 \
  -L "$A/rom" -M hp9k370,gfx=98550 -global hp300-hi.tablet=on -m 32 \
  -drive file=$DISK,if=none,id=hd0,format=qcow2 -device scsi-hd,scsi-id=0,drive=hd0 \
  -net nic,model=hp98643,netdev=rn0,macaddr="$RN_HP370_MAC" \
  -display dbus,p2p=on -audio none \
  -netdev tap,id=rn0,ifname=hp370rn0,script=no,downscript=no \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station hp370 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54157 loadvm='${LOADVM:-<none>}'"
