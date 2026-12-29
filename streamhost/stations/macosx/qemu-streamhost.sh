#!/bin/bash
# Launch station 'macosx' (slot 218) QEMU with the streamhost display wiring.
# Kill only by pidfile.
#
# Mac OS X 10.3 Panther on a PowerPC G4 "mac99" — the museum's first Mac OS X
# station, and the far end of the NeXTSTEP -> Rhapsody -> Mac OS X lineage it
# already exhibits.
#
# THE BINARY IS NOT pve-qemu. The fleet package ships no ppc target, so this
# station runs the standalone kernel-hive QEMU fork at /opt/qemu-ppc-fast (the
# macos9/macos753 arrangement; QEMU 11.0.2, fork commit carrying the cpu/tb_env
# vmstate patch that macos9's launcher documents). That patch is REQUIRED here
# too: a PowerPC checkpoint restored by a pre-patch binary resumes with the
# softmmu timebase jumped forward, and a Mach/BSD guest is no kinder about that
# than Mac OS 9's nanokernel. After any binary change, re-bake the golden cold.
#
# RELEASE CHOICE, MEASURED (2026-09-20). Mac OS X 10.2 Jaguar (Darwin 6.0) was
# the first target and it PANICS on this machine, reproducibly, ~50 s into a
# CD boot: a 0x300 data-access exception inside
# com.apple.iokit.IOSCSIMultimediaCommandsDevice / IODVDStorageFamily, i.e. its
# ATAPI CD stack cannot drive QEMU's emulated optical device. Verbose boot
# (-prom-env 'boot-args=-v') is what showed this; the non-verbose failure is
# only the four-language "You need to restart your computer" panel. 10.3.0
# Panther booted the SAME device set to a painted Aqua installer in ~7 minutes
# with no panic. Do not "upgrade" this station back to Jaguar.
#
# via=pmu IS MANDATORY (inherited from macos9): the default via=cuda breaks the
# machine's USB HID.
#
# -device usb-tablet IS DELIBERATE AND IS THE POINTER. Unlike Mac OS 9 — which
# has no driver for it, and therefore forces the daemon's abs->rel bridge —
# Mac OS X 10.3 drives QEMU's absolute tablet directly. MEASURED on the Panther
# installer's framebuffer: QMP `abs` events to (200,150) and (800,600) put the
# guest arrow at those pixels, and a click at the Continue button's coordinates
# activated Continue. That makes this the museum's first mac99 station with a
# TRUE absolute pointer: no cursor scale, no re-home bridge, no reset teleport.
# The macos9 warning about a second HID pair splitting QEMU's input routing
# does NOT reproduce under OS X's HID manager — but it is still one tablet
# only; do NOT also add -device usb-mouse/usb-kbd.
#
# TCG, NO KVM: ppc guest on x86 host.
#
# /opt/qemu-ppc-fast is the same fork plus streamhost/qemu-patches 0013, 0015 to 0018, 0024:
# half the host CPU for the same work, and the mode list that has 1680x1050 (the
# 16:10 desktop of a Cinema Display). On /opt/qemu-ppc the guest falls back to a
# smaller mode.
#
# NIC: sungem, the Ethernet of the machine itself; the guest has Apple's driver.
# It is a real bridged port on the retronet (rn-tapnet.sh), DHCP by reservation,
# no default route. The MAC is in the golden's device state: the real one is
# RN_MACOSX_MAC in the box's registry/local.env, the placeholder below is for the
# public repo. docs/lab/retronet/STATION-macosx.md
#
# NO AUDIO: QEMU's mac99 has no sound device in this fork.
#
# CHECKPOINT MODE (resetMode=loadvm): boots the persistent station-LOCAL qcow2
# (NO -snapshot) so QMP savevm/loadvm can create/restore "golden" in it.
set -e
D=/data/vms/streamhost/stations/macosx
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
RN_MACOSX_MAC="$(sed -n 's/^RN_MACOSX_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_MACOSX_MAC="${RN_MACOSX_MAC:-02:00:00:00:00:2d}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
qemu-img snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# streamhost display fast-poll (fork patch); its run-state idle gate keeps a
# paused TCG station at ~0 cost.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run macosx -- /opt/qemu-museum-7/bin/qemu-system-ppc \
  -L /opt/qemu-ppc-fast/share/qemu \
  -name streamhost-macosx \
  -accel tcg -m 1024 \
  -M mac99,via=pmu -cpu g4 \
  -g 1680x1050x32 \
  -display dbus,p2p=on \
  -netdev tap,id=rn0,ifname=macosxrn0,script=no,downscript=no \
  -device sungem,netdev=rn0,mac="$RN_MACOSX_MAC" \
  -device usb-tablet \
  -drive file=$D/disk.qcow2,format=qcow2,cache=writeback,aio=threads \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station macosx qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54218 loadvm='${LOADVM:-<none: cold boot>}' (checkpoint, no -snapshot)"
