#!/bin/bash
# Launch station 'blade1000' (slot 245): Solaris 8 with CDE. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-5, docs/lab/MUSEUM-QEMU.md. The firmware is still that of the
# LEMU build the checkpoint was made with, /opt/qemu-lemu-2:
# scripts/build-guests/emulators/build-qemu-lemu.sh. SPARC64 has no KVM: TCG only.
# The machine it models is a Sun Ultra 5/10 (sun4u, UltraSPARC-IIi, OpenBoot 3.31),
# not a Sun Blade 1000; Solaris says SUNW,Ultra-5_10 (docs/guests/blade1000.md).
#
# POINTER: a serial Sun mouse, relative on the wire. kh-ptr reads the hardware cursor of
# the Rage Pro back and converges on the daemon's target, over artistptr/1. While its
# socket is connected nothing else may move the mouse.
#
# romsize=16384 belongs to the checkpoint. QEMU rounds the RAM block of the card option ROM to the page of the
# host: a checkpoint saved with the default size on a Mac (16 KB pages) does not load here, nor the other way round.
#
# NIC: sunhme, the Ethernet on the machine's own board (hme0). It must come from "-net nic": "-device sunhme" would add
# a second card. It is a real port on the retronet bridge (rn-tapnet.sh), with a static address and no default route.
# The MAC goes into the IDPROM and the checkpoint: the real one is RN_BLADE1000_MAC in the box's registry/local.env,
# the placeholder below is for the public repo. docs/lab/retronet/STATION-blade1000.md
set -e
D=/data/vms/streamhost/stations/blade1000
L=/opt/qemu-lemu-2 # not /opt/qemu-lemu: it lacks patch 0006 for the idle loop
QEMU=/opt/qemu-museum-5/bin/qemu-system-sparc64
DISK=$D/disk.qcow2 # overlay on assets/blade1000/blade1000-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
RN_BLADE1000_MAC="$(sed -n 's/^RN_BLADE1000_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_BLADE1000_MAC="${RN_BLADE1000_MAC:-02:00:00:00:00:cf}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$L/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run blade1000 -- "$QEMU" -L "$L/share/qemu" \
  -name streamhost-blade1000 \
  -M sun4u,sun-keyboard=on -vga ati -global ati-rage-pro.vram-mb=8 -global ati-rage-pro.romsize=16384 -m 512 \
  -prom-env output-device=screen:r1280x1024x76 \
  -display dbus,p2p=on -audio none \
  -drive file=$DISK,if=none,id=hd,format=qcow2,cache=writeback,aio=threads -device ide-hd,drive=hd,bus=ide.0,unit=0 \
  -netdev tap,id=rn0,ifname=blade1000rn0,script=no,downscript=no \
  -net nic,model=sunhme,netdev=rn0,macaddr="$RN_BLADE1000_MAC" -boot c \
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
echo "station blade1000 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54245 ptr=$D/ptr.sock loadvm='${LOADVM:-<none>}'"
