#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'bebox' (slot 158): the BeBox with BeOS 1.1d7. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-4, docs/lab/MUSEUM-QEMU.md: machine bebox, two 603e in TCG.
# docs/guests/bebox.md
#
# slice=1000: the two CPUs take turns on one host thread. QEMU's default of 100 us takes 70 % of a
# host core for an idle desktop, 1 ms takes 20 %, and the pointer is as quick.
#
# FLASH: read-only. A writable raw flash refuses savevm.
#
# POINTER: a PS/2 mouse, relative on the wire. kh-ptr reads the hardware cursor of the GD5434 back
# and converges on the daemon's target, over artistptr/1. While its socket is connected nothing else
# may move the mouse. Keep move-step below 86: a motion of 86 counts puts 0xAA on the wire, which BeOS
# takes for a mouse that was plugged in, and it drops the packet. BeOS has Mouse Speed at Slow, one
# pixel a count.
#
# SERIAL: the first line is the exec channel, a root shell started by the UserBootscript.
#
# NETWORK: a bridged port on the retronet (rn-tapnet.sh), static address 10.99.0.3, router
# and DNS 10.99.0.2. The MAC is in the golden's device state: the real one is RN_BEBOX_MAC in the box's
# registry/local.env, the placeholder below is for the public repo.
set -e
D=/data/vms/streamhost/stations/bebox
A=/data/vms/streamhost/assets/bebox
Q=/opt/qemu-museum-4
DISK=$D/disk.qcow2 # overlay on the base disk in $A
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
RN_BEBOX_MAC="$(sed -n 's/^RN_BEBOX_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_BEBOX_MAC="${RN_BEBOX_MAC:-02:00:00:00:00:03}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run bebox -- "$Q/bin/qemu-system-ppc" -L "$Q/share/qemu" \
  -name streamhost-bebox \
  -M bebox,slice=1000 -m 32 \
  -drive if=pflash,file=$A/flash.bin,format=raw,readonly=on \
  -drive file=$DISK,if=none,id=hd0,format=qcow2 -device scsi-hd,drive=hd0,scsi-id=0 \
  -drive if=none,id=cd0,media=cdrom,readonly=on -device scsi-cd,drive=cd0,scsi-id=3 \
  -nic none -device ne2k_isa,netdev=rn0,iobase=0x300,irq=5,mac="$RN_BEBOX_MAC" \
  -display dbus,p2p=on -audio none \
  -netdev tap,id=rn0,ifname=beboxrn0,script=no,downscript=no \
  -serial unix:$D/serial.sock,server=on,wait=off \
  -serial null -serial null -serial null \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off -device kh-ptr,chardev=ptr0,move-step=80,window-ms=8 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station bebox qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54158 loadvm='${LOADVM:-<none>}'"
