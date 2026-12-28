#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'voyager' (slot 244): Solaris 2.6 with CDE and HotJava. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-3, docs/lab/MUSEUM-QEMU.md. The firmware is still that of the
# LEMU build the checkpoint was made with, /opt/qemu-lemu-sparc:
# scripts/build-guests/emulators/build-qemu-lemu.sh. It has a machine called Voyager: sun4m,
# microSPARC II, OpenBIOS. SPARC has no KVM: TCG only. docs/guests/voyager.md
#
# SCREEN: the TurboGX (cg6) of the real machine at the 1024x768 of its panel, 8 bits.
# Patch 0010 is in QEMU,cgsix.bin; without it Solaris 2.6 dies before its first line.
#
# POINTER: a serial Sun mouse, relative on the wire. kh-ptr reads the hardware cursor of the cg6
# back and converges on the daemon's target, over artistptr/1. It needs "xset m 1 1" in the guest.
# While its socket is connected nothing else may move the mouse.
#
# NETWORK: the machine's own LANCE Ethernet, a bridged port on the retronet (rn-tapnet.sh),
# static address 10.99.0.218, no default route. The MAC is in the golden's device state: the real one
# is RN_VOYAGER_MAC in the box's registry/local.env, the placeholder below is for the public repo.
# docs/lab/retronet/STATION-voyager.md
set -e
D=/data/vms/streamhost/stations/voyager
L=/opt/qemu-lemu-sparc
QEMU=/opt/qemu-museum-3/bin/qemu-system-sparc
DISK=$D/disk.qcow2 # overlay on assets/voyager/voyager-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
RN_VOYAGER_MAC="$(sed -n 's/^RN_VOYAGER_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_VOYAGER_MAC="${RN_VOYAGER_MAC:-02:00:00:00:00:da}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$L/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run voyager -- "$QEMU" -L "$L/share/qemu" \
  -name streamhost-voyager \
  -M Voyager -m 64 -vga cg6 -g 1024x768x8 \
  -display dbus,p2p=on -audio none \
  -drive if=none,id=hd0,file=$DISK,format=qcow2,cache=writeback,aio=threads -device scsi-hd,scsi-id=3,drive=hd0 \
  -drive if=none,id=cd0,readonly=on,media=cdrom -device scsi-cd,scsi-id=6,drive=cd0,physical_block_size=512 \
  -netdev tap,id=rn0,ifname=voyagerrn0,script=no,downscript=no \
  -net nic,model=lance,netdev=rn0,macaddr="$RN_VOYAGER_MAC" \
  -serial unix:$D/serial.sock,server=on,wait=off \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ptr,chardev=ptr0,reject-short=on \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station voyager qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54244 ptr=$D/ptr.sock loadvm='${LOADVM:-<none>}'"
