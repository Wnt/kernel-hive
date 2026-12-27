#!/bin/bash
# Launch station 'g5' (slot 236): Mac OS X 10.4 Tiger on a Power Mac G5
# (PowerMac7,3, two PowerPC 970FX) under TCG. Kill only by pidfile.
#
# BINARY: /opt/qemu-g5, not /opt/qemu-ppc-fast. The U3/K2 machine exists only in
# github.com/cat7/qemu, branch G5-openbios; the two patches and the firmware are
# in scripts/build-guests/tiles/g5.sh. Patch 0001 is REQUIRED: without it a
# checkpoint loses the timebase, the U3 bridge and the K2 sound registers.
#
# POINTER: usb-tablet, true absolute. It sits on usb-bus.1, the OHCI bus: on the
# default EHCI bus it went dead once in a slow run, and the checkpoint keeps it dead.
# DISKS: disk before nvram, because savevm puts the RAM in the first image. The
# nvram is qcow2: with a raw one savevm fails.
# The checkpoint fixes two CPUs and 1024 MB.
# -machine, not -M: with only -M the emitter puts a pc machine after -smp.
set -e
D=/data/vms/streamhost/stations/g5
Q=/opt/qemu-g5
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run g5 -- "$Q/bin/qemu-system-ppc64" -L "$Q/share/qemu" \
  -name streamhost-g5 \
  -accel tcg,thread=multi -m 1024 \
  -machine mac99,via=pmu -cpu 970fx -smp 2 \
  -bios "$Q/share/qemu/openbios-ppc64-g5" \
  -g 1680x1050x32 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16 \
  -global macio-newworld.audiodev=snd0 \
  -nic none \
  -device usb-tablet,bus=usb-bus.1 \
  -rtc base=2005-06-01T10:00:00,clock=vm \
  -drive file=$D/disk.qcow2,format=qcow2,if=none,id=sata0,cache=writeback,aio=threads \
  -device ide-hd,bus=sata.0,drive=sata0 \
  -drive file=$D/nvram.qcow2,format=qcow2,if=mtd \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
QPID=$!
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  kill -0 "$QPID" 2>/dev/null || {
    echo "station g5: QEMU ended at start, see $D/qemu.log" >&2
    exit 1
  }
  sleep 0.5
done
echo "station g5 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock loadvm='${LOADVM:-<none: cold boot>}'"
