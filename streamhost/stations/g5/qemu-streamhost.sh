#!/bin/bash
# Launch station 'g5' (slot 236): Mac OS X 10.4 Tiger on a Power Mac G5
# (PowerMac7,3, two PowerPC 970FX) under TCG. Kill only by pidfile.
#
# BINARY: the museum's QEMU (docs/lab/MUSEUM-QEMU.md), number 8 or later: usb-modem is
# new in it. The firmware is the one of /opt/qemu-g5 (scripts/build-guests/tiles/g5.sh).
#
# POINTER: usb-tablet, true absolute. It sits on usb-bus.1, the OHCI bus: on the
# default EHCI bus it went dead once in a slow run, and the checkpoint keeps it dead.
# MODEM: usb-modem of the museum's QEMU, for Mac OS X's own fax. The telephone exchange
# (docs/lab/MUSEUM-PHONE.md) is the other end of com1.sock.
# DISKS: disk before nvram, because savevm puts the RAM in the first image. The
# nvram is qcow2: with a raw one savevm fails.
# The checkpoint fixes two CPUs, 1024 MB and the network card.
# NIC: `-net nic`, not `-device`: that way the machine puts it where a G5 has its own
# Ethernet (the K2 GMAC), and Apple's driver takes it as en0. A real bridged port on the
# retronet (rn-tapnet.sh), DHCP by reservation, no default route. The real MAC is
# RN_G5_MAC in the box's registry/local.env. docs/lab/retronet/STATION-g5.md
# -machine, not -M: with only -M the emitter puts a pc machine after -smp.
set -e
D=/data/vms/streamhost/stations/g5
Q=/opt/qemu-g5
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/com1.sock" "$D/qemu.pid"
RN_G5_MAC="$(sed -n 's/^RN_G5_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_G5_MAC="${RN_G5_MAC:-02:00:00:00:00:d4}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run g5 -- "/opt/qemu-museum-8/bin/qemu-system-ppc64" -L "$Q/share/qemu" \
  -name streamhost-g5 \
  -accel tcg,thread=multi -m 1024 \
  -machine mac99,via=pmu -cpu 970fx -smp 2 \
  -bios "$Q/share/qemu/openbios-ppc64-g5" \
  -g 1680x1050x32 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16 \
  -global macio-newworld.audiodev=snd0 \
  -netdev tap,id=rn0,ifname=g5rn0,script=no,downscript=no \
  -net nic,netdev=rn0,model=sungem,macaddr="$RN_G5_MAC" \
  -device usb-tablet,bus=usb-bus.1 \
  -chardev socket,id=com1,path=$D/com1.sock,server=on,wait=off \
  -device usb-modem,bus=usb-bus.1,chardev=com1,id=modem0 \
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
