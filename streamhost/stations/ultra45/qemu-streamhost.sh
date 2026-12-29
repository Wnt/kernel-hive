#!/bin/bash
# Launch station 'ultra45' (slot 246): Solaris 10 with the Java Desktop System. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-8, docs/lab/MUSEUM-QEMU.md. The firmware is still that of the
# LEMU build the checkpoint was made with, /opt/qemu-lemu-2:
# scripts/build-guests/emulators/build-qemu-lemu.sh. SPARC64 has no KVM: TCG only.
# The machine it models is a Sun Ultra 5/10 (sun4u, UltraSPARC-IIi, OpenBoot 3.31),
# not an Ultra 45. The machine's name is all that is changed: NVRAMRC below renames the root node to that of the
# Ultra 45, SUNW,A70, before Solaris starts. The processor stays what it is (docs/guests/ultra45.md).
# It counts at a cold start only; the checkpoint has the name already.
#
# POINTER: a serial Sun mouse, relative on the wire. kh-ptr reads the hardware cursor of
# the Rage Pro back and converges on the daemon's target, over artistptr/1. While its
# socket is connected nothing else may move the mouse.
#
# romsize=16384 belongs to the checkpoint. QEMU rounds the RAM block of the card option ROM to the page of the
# host: a checkpoint saved with the default size on a Mac (16 KB pages) does not load here, nor the other way round.
#
# NIC: the machine's own hme0 (sunhme on the motherboard slot, hence -net nic and not -device), a port on the retronet
# (rn-tapnet.sh): fixed address, no default route. The MAC is in the checkpoint and in the IDPROM: the real one is
# RN_ULTRA45_MAC in the box's registry/local.env, the one below is a placeholder. docs/lab/retronet/STATION-ultra45.md
set -e
D=/data/vms/streamhost/stations/ultra45
L=/opt/qemu-lemu-2 # firmware
QEMU=/opt/qemu-museum-8/bin/qemu-system-sparc64
DISK=$D/disk.qcow2 # overlay on assets/ultra45/ultra45-base.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
RN_ULTRA45_MAC="$(sed -n 's/^RN_ULTRA45_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_ULTRA45_MAC="${RN_ULTRA45_MAC:-02:00:00:00:00:ce}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$L/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
NVRAMRC='probe-all install-console suppress-banner dev / " SUNW,A70" encode-string " name" property'
# OpenBoot computes banner-name at every reading until it is deleted.
NVRAMRC+=' " banner-name" delete-property " Sun Ultra 45 Workstation" encode-string " banner-name" property device-end'
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run ultra45 -- "$QEMU" -L "$L/share/qemu" \
  -name streamhost-ultra45 \
  -M sun4u,sun-keyboard=on -vga ati -global ati-rage-pro.vram-mb=8 -global ati-rage-pro.romsize=16384 -m 768 \
  -prom-env output-device=screen:r1280x1024x76 -prom-env 'use-nvramrc?=true' -prom-env "nvramrc=$NVRAMRC" \
  -display dbus,p2p=on -audio none \
  -drive file=$DISK,if=none,id=hd,format=qcow2,cache=writeback,aio=threads -device ide-hd,drive=hd,bus=ide.0,unit=0 \
  -netdev tap,id=rn0,ifname=ultra45rn0,script=no,downscript=no \
  -net nic,model=sunhme,netdev=rn0,macaddr="$RN_ULTRA45_MAC" -boot c \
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
echo "station ultra45 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54246 ptr=$D/ptr.sock loadvm='${LOADVM:-<none>}'"
