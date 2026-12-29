#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'drsnx' (slot 155): ICL DRS/NX 7, UNIX System V 4.2 with the UNIX Desktop. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-14, docs/lab/MUSEUM-QEMU.md: an ISA PC, a Pentium in KVM. The idle
# loop of this kernel spins; the disk image has a HLT there. docs/guests/drsnx.md
#
# SCREEN: an ET4000 at 1024x768 in 256 colours, the card the system's own X server knows.
#
# POINTER: absolute, the daemon warps it in the guest's X server (x11warp, 10.99.0.47:6000). The
# session runs "xhost +gateway", and gateway is 10.99.0.1 in the guest's /etc/hosts: without the name
# the X server blocks on a reverse lookup.
#
# NETWORK: a bridged port on the retronet (rn-tapnet.sh), static address 10.99.0.47, no default
# route. The MAC is in the golden's device state: the real one is RN_DRSNX_MAC in the box's
# registry/local.env, the placeholder below is for the public repo.
set -e
D=/data/vms/streamhost/stations/drsnx
A=/data/vms/streamhost/assets/drsnx
Q=/opt/qemu-museum-14
DISK=$D/disk.qcow2 # overlay on the base disk in $A
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock"
RN_DRSNX_MAC="$(sed -n 's/^RN_DRSNX_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_DRSNX_MAC="${RN_DRSNX_MAC:-02:00:00:00:00:2f}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  # No -S here: the X server stops listening for good if a caller has given up by the time it
  # answers. streamhost asks nothing of a guest it has paused itself, but it does not know of a -S
  # and would leave such calls waiting. It pauses the running guest after a minute.
  LOADVM="-loadvm golden"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run drsnx -- "$Q/bin/qemu-system-i386" -L "$Q/share/qemu" \
  -name streamhost-drsnx \
  -accel kvm,lenient-msrs=on -M isapc -cpu pentium -m 32 -rtc base=1995-06-01 -no-fd-bootchk -boot order=c,menu=off \
  -vga none -device et4000 \
  -drive file=$DISK,if=none,id=hd0,format=qcow2 \
  -device ide-hd,drive=hd0,bus=ide.0,unit=0,cmd-during-drq=on,cyls=1015,heads=16,secs=63 \
  -device wd8003,netdev=rn0,iobase=0x280,irq=3,mac="$RN_DRSNX_MAC" \
  -display dbus,p2p=on -audio none \
  -netdev tap,id=rn0,ifname=drsnxrn0,script=no,downscript=no \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station drsnx qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54155 loadvm='${LOADVM:-<none>}'"
