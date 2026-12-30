#!/bin/bash
# Launch station 'aux' (slot 145) QEMU with the streamhost display wiring.
# Kill only by pidfile.
#
# A/UX 3.0.1 — Apple's System V Unix wearing the Macintosh Finder — on the same
# emulated Quadra 800 the macos753 station runs: qemu-system-m68k -M q800 from
# the kernel-hive QEMU fork at /opt/qemu-m68k (pve-qemu ships no m68k target;
# see macos753's launcher for the full argument). TCG only, no KVM.
#
# THE INSTALL CD IS NOT ROM-BOOTABLE. The archived A/UX 3.0.1 CD's HFS boot
# blocks are zeroed and its Driver Descriptor Map lists no driver, so the ROM
# skips it (blinking-floppy) — on real hardware it was booted from the
# "Installation Boot Disk" floppy, and QEMU's SWIM floppy is a stub. So the
# INSTALL PHASE boots a throwaway copy of the macos753 System 7.5.3 disk as a
# helper at SCSI 5, mounts the CD's HFS partition in the Finder, and runs the
# CD's own Apple HD SC Setup (A/UX) + A/UX Startup from there. The helper and
# the CD leave the device set once the install is done, and the checkpoint is
# baked WITHOUT them — a checkpoint's device set is fixed at bake time and this
# one must not depend on 450 MB of install media.
#
# THE A/UX DISK IS SCSI 0 (c0d0s*), the A/UX default the distribution's
# /etc/fstab, swap (slice 1) and A/UX Startup's launch all assume; MacPartition
# on it carries the CD's minimal System + A/UX Startup and is what the ROM
# boots. THE INSTALL CD IS ATTACHED AS A WRITABLE scsi-hd (qcow2 overlay over
# the ISO), NOT scsi-cd: A/UX Startup's standalone SCSI code hangs forever on a
# CD-ROM and on a read-only disk (tested both), and reads a writable disk fine.
#
# THE PRAM IS A qcow2 (raw if=mtd makes savevm refuse) and it carries the boot
# device selection (offset 120): SCSI 5 (helper) during the install, SCSI 0
# afterwards. AUDIO IS NOT OPTIONAL on -M q800 (Apple Sound Chip).
#
# POINTER: ABSOLUTE. -device kh-ramabs writes the Mac environment's own cursor
# globals, as on macos753, but A/UX keeps that environment in a paged process:
# its low memory sits at guest-physical 0x4558000 in THIS golden, not at 0. A
# re-bake moves it; scripts/dev/aux-ramabs-derive.py finds it again.
#
# THREE LAUNCH SHAPES, decided by what exists in $D:
#   1. golden snapshot in the disk -> -loadvm golden -S (the exhibit)
#   2. $D/INSTALLED marker         -> cold boot from the A/UX disk (SCSI 0)
#   3. neither                     -> INSTALL PHASE (helper at 5 + CD overlay
#      at 3), boot the helper. Dark launch: on camera at /os/aux.
set -e
D=/data/vms/streamhost/stations/aux
A=/data/vms/streamhost/assets/aux
QEMU=/opt/qemu-museum-7/bin/qemu-system-m68k
DISK=$D/aux-golden.qcow2
PRAM=$D/pram-golden.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/ptr.sock"
[ -f "$DISK" ] || qemu-img create -f qcow2 "$DISK" 1000M >/dev/null
LOADVM=""
INSTALL=""
BOOT_SCSI=0
if qemu-img snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
elif [ ! -f "$D/INSTALLED" ]; then
  BOOT_SCSI=5
  [ -f "$D/cd-overlay.qcow2" ] || qemu-img create -q -f qcow2 -b "$A/AUX_3.0.1_Install.iso" -F raw "$D/cd-overlay.qcow2"
  INSTALL="-device scsi-hd,scsi-id=5,drive=hd5 -drive file=$D/helper.qcow2,format=qcow2,cache=writeback,aio=threads,if=none,id=hd5 -device scsi-hd,scsi-id=3,drive=cd0 -drive file=$D/cd-overlay.qcow2,format=qcow2,if=none,id=cd0"
fi
# PRAM: create if missing; outside a checkpoint force the boot-device bytes
# (offset 120: ffff + ~(scsi+32) big-endian) so the shape above is what boots.
if [ -z "$LOADVM" ]; then
  [ -f "$PRAM" ] && qemu-img convert -f qcow2 -O raw "$PRAM" "$D/pram.raw" || head -c 256 /dev/zero >"$D/pram.raw"
  python3 - "$D/pram.raw" "$BOOT_SCSI" <<'PY'
import sys
p, scsi = sys.argv[1], int(sys.argv[2])
b = bytearray(open(p, "rb").read().ljust(256, b"\0")[:256])
v = (~(scsi + 32)) & 0xFFFF
b[120:124] = bytes([0xFF, 0xFF, (v >> 8) & 0xFF, v & 0xFF])
open(p, "wb").write(b)
PY
  qemu-img convert -f raw -O qcow2 "$D/pram.raw" "$PRAM"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM/$INSTALL must word-split into flags (or vanish)
nohup kh-emu-run aux -- "$QEMU" \
  -L /opt/qemu-m68k/share/qemu \
  -name streamhost-aux \
  -accel tcg -m 128 \
  -M q800,audiodev=snd0 -cpu m68040 \
  -bios $A/800.ROM \
  -g 1152x870x8 \
  -display dbus,p2p=on,audiodev=snd0 \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ramabs,chardev=ptr0,addr=0x4558828,layout=macpoint16be,publish=crsrnew,width=1152,height=870 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 \
  -drive file=$PRAM,format=qcow2,if=mtd \
  -device scsi-hd,scsi-id=0,drive=hd0 \
  -drive file=$DISK,format=qcow2,cache=writeback,aio=threads,if=none,id=hd0 \
  $INSTALL \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -net nic -net user,restrict=on \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station aux qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54145 loadvm='${LOADVM:-<none>}' install='${INSTALL:+helper+cd}' boot-scsi=$BOOT_SCSI"
