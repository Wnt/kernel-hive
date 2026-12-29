#!/bin/bash
# Launch station 'v120' (slot 254): Solaris 9 with CDE. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-8, docs/lab/MUSEUM-QEMU.md. The firmware is still that of the
# LEMU build the checkpoint was made with, /opt/qemu-lemu:
# scripts/build-guests/emulators/build-qemu-lemu.sh. SPARC64 has no KVM: TCG only.
# The machine it models is a Sun Ultra 5/10 (sun4u, UltraSPARC-IIi, OpenBoot 3.31),
# not a Sun Fire V120; Solaris says SUNW,Ultra-5_10 (docs/guests/v120.md).
#
# POINTER: a serial Sun mouse, relative on the wire. kh-ptr reads the hardware cursor of
# the Rage Pro back and converges on the daemon's target, over artistptr/1. While its
# socket is connected nothing else may move the mouse. reject-short=on: right after a restore the
# guest reads its mouse late, and without it kh-ptr gave up finding the corner in most starts.
#
# romsize=16384: the checkpoint was taken on an arm64 Mac, whose pages are 16 KB. QEMU rounds the
# RAM block of the card option ROM to the page of the host, so with the default size (8 KB)
# a checkpoint from there does not load here. The fixed size makes both sides equal.
#
# NIC: the hme on the board, a real port of the retronet (rn-tapnet.sh), static address, no default
# route. `-net nic` puts it in the board's own place (network@1,1 = hme0); `-device` would add a second
# card. The MAC is also the machine's IDPROM address and is in the checkpoint: the real one is
# RN_V120_MAC in the box's registry/local.env. docs/lab/retronet/STATION-v120.md
set -e
D=/data/vms/streamhost/stations/v120
L=/opt/qemu-lemu # firmware
QEMU=/opt/qemu-museum-8/bin/qemu-system-sparc64
DISK=$D/disk.qcow2 # overlay on assets/v120/v120-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
RN_V120_MAC="$(sed -n 's/^RN_V120_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_V120_MAC="${RN_V120_MAC:-02:00:00:00:00:cc}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$L/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run v120 -- "$QEMU" -L "$L/share/qemu" \
  -name streamhost-v120 \
  -M sun4u,sun-keyboard=on -vga ati -global ati-rage-pro.vram-mb=8 -global ati-rage-pro.romsize=16384 -m 512 \
  -prom-env output-device=screen:r1280x1024x76 \
  -display dbus,p2p=on -audio none \
  -drive file=$DISK,if=none,id=hd,format=qcow2,cache=writeback,aio=threads -device ide-hd,drive=hd,bus=ide.0,unit=0 \
  -netdev tap,id=rn0,ifname=v120rn0,script=no,downscript=no \
  -net nic,model=sunhme,netdev=rn0,macaddr="$RN_V120_MAC" -boot c \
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
echo "station v120 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54254 ptr=$D/ptr.sock loadvm='${LOADVM:-<none>}'"
