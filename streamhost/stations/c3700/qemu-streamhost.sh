#!/bin/bash
# Launch station 'c3700' (slot 255): HP-UX 11i v2 with CDE on an hp workstation c3700.
# Kill only by pidfile.
#
# The emulator is LEMU (a QEMU 11.1.93 branch) with our patches, in /opt/qemu-lemu, shared with
# v120: scripts/build-guests/emulators/build-qemu-lemu.sh. PA-RISC has no KVM: TCG only.
# hpuxvue is the other HP: a B160L with HP-UX 10.20 and HP VUE on /opt/qemu-hppa.
#
# POINTER: relative on the wire. kh-ptr reads the hardware cursor of the Artist card back and
# converges on the daemon's target, over artistptr/1. While its socket is connected nothing
# else may move the mouse. The session runs `xset m 1 1`.
#
# The checkpoint was taken on an arm64 Mac whose build rounds RAM blocks as this host does
# (docs/guests/c3700.md): a stock build there writes a checkpoint that does not load here.
set -e
D=/data/vms/streamhost/stations/c3700
L=/opt/qemu-lemu
QEMU=$L/bin/qemu-system-hppa
DISK=$D/disk.qcow2 # overlay on assets/c3700/c3700-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
LOADVM=""
if "$L/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run c3700 -- "$QEMU" -L "$L/share/qemu" \
  -name streamhost-c3700 \
  -machine C3700 -accel tcg,thread=multi,tb-size=512 -smp 1 -m 1024 \
  -display dbus,p2p=on -audio none \
  -drive if=scsi,bus=0,index=6,file=$DISK,format=qcow2,cache=writeback,aio=threads \
  -nic user,model=tulip,restrict=on -device artist-pci -boot c -boot menu=off \
  -serial unix:$D/serial.sock,server=on,wait=off \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ptr,chardev=ptr0 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station c3700 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54255 ptr=$D/ptr.sock loadvm='${LOADVM:-<none>}'"
