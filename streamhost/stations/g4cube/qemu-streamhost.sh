#!/bin/bash
# Launch station 'g4cube' (slot 235): Power Mac G4 Cube with
# Mac OS X 10.1 "Puma" (Apple, 2001) on QEMU mac99. Kill only by pidfile.
#
# BINARY: /opt/qemu-g4cube-24, the fork commit of /opt/qemu-ppc-fast plus
# streamhost/qemu-patches 0013 and 0015-0020, plus what this station needs:
#   0007      layout=point16be of kh-ramabs (a big-endian Point{int16 x,y})
#   0022      the screamer sound chip of mac99, with vmstate, and the OpenBIOS
#             that announces it (share/qemu/openbios-ppc)
#   0023      floating point on the host: without it iTunes takes a whole core
#   0024      sungem: the card no longer goes deaf when the paused guest's ring fills
# /opt/qemu-g4cube is the same without 0024, and station xserve's.
# The golden holds screamer device state: /opt/qemu-ppc-fast cannot restore it.
#
# via=cuda IS DELIBERATE, unlike macos9 and macosx: Mac OS X 10.1 takes its
# keyboard and mouse from the ADB of the CUDA. With via=pmu neither usb-tablet
# nor the USB mouse moves the arrow (measured on the installer).
#
# POINTER: ABSOLUTE through kh-ramabs. IOHIDSystem keeps the arrow as two int16
# at guest-physical 0x016734f0; the device writes the wanted pixel there and
# nudges the ADB mouse so that the window server repaints. THE ADDRESS IS BOUND
# TO THE GOLDEN: a re-bake means deriving it again. The device verifies it when
# the daemon connects and refuses every write if it is wrong.
#
# SOUND: screamer -> dbus. nsamples=960 with a
# 2.5 ms tick: at the dbus default the song ran at half speed, with holes.
# NIC: sungem, the Ethernet of the machine itself; the guest has Apple's driver.
# A real bridged port on the retronet (rn-tapnet.sh), DHCP by reservation, no
# default route. The MAC is in the golden's device state: the real one is
# RN_G4CUBE_MAC in the box's registry/local.env, the placeholder below is for the
# public repo. docs/lab/retronet/STATION-g4cube.md
#
# TCG: ppc guest on an x86 host. Warm system_reset is not trusted on mac99.
set -e
D=/data/vms/streamhost/stations/g4cube
Q=/opt/qemu-g4cube-24
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/ptr.sock"
RN_G4CUBE_MAC="$(sed -n 's/^RN_G4CUBE_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_G4CUBE_MAC="${RN_G4CUBE_MAC:-02:00:00:00:00:d3}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run g4cube -- "$Q/bin/qemu-system-ppc" -L "$Q/share/qemu" \
  -name streamhost-g4cube \
  -accel tcg -m 512 \
  -machine mac99,via=cuda -cpu g4 \
  -g 1024x768x32 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 \
  -global screamer.audiodev=snd0 \
  -netdev tap,id=rn0,ifname=g4cubern0,script=no,downscript=no \
  -device sungem,netdev=rn0,mac="$RN_G4CUBE_MAC" \
  -rtc base=utc,clock=vm \
  -drive file=$D/disk.qcow2,format=qcow2,cache=writeback,aio=threads -boot c \
  $LOADVM \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ramabs,chardev=ptr0,addr=0x016734f0,layout=point16be,width=1024,height=768,nudge-units=4,nudge-px=3,trace=${PTR_TRACE:-off} \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
QPID=$!
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  kill -0 "$QPID" 2>/dev/null || {
    echo "g4cube: the emulator died at start, see $D/qemu.log" >&2
    exit 1
  }
  sleep 0.5
done
echo "station g4cube qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock loadvm='${LOADVM:-<none: cold boot>}'"
