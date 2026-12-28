#!/bin/bash
# Launch station 'macos9' (slot 150) QEMU with the streamhost display wiring.
# Kill only by pidfile.
#
# Mac OS 9.2.2 on a PowerPC G4 "mac99" — the fleet's FIRST PowerPC station.
#
# THE BINARY IS NOT pve-qemu. The fleet package ships no ppc target, so this
# station runs a standalone build of the kernel-hive QEMU fork installed at
# /opt/qemu-ppc-fast (the macos753/-m68k arrangement). Its checkpoint is baked AND
# restored by this binary, so pve's pbs-state vmstate section never appears.
#
# THE FORK MUST INCLUDE THE cpu/tb_env VMSTATE PATCH (fork commit 196124d,
# 2026-08-24). Stock QEMU never migrates the softmmu timebase (tb_offset,
# decr_next): a checkpoint restored in a fresh process resumed with the TB
# jumped ~30 s ahead of the guest's own records, and Mac OS 9's nanokernel
# wedged permanently in its interrupts-off TB-repair loop (frozen clock,
# frozen framebuffer, 100% of a core). A golden captured by a pre-patch
# binary predates the subsection and still wedges — after any binary change
# here, re-bake the golden cold and re-prove the restore with the guest's
# menubar clock advancing two ticks in a fresh process.
# Rebuild whenever the fork moves (with streamhost/qemu-patches 0013, 0015 to 0018, 0024):
#   ../configure --target-list=ppc-softmmu --enable-slirp --enable-dbus-display \
#     --disable-docs --disable-gtk --disable-sdl --disable-vnc --disable-spice \
#     --disable-opengl --disable-werror --disable-tools --prefix=/opt/qemu-ppc-fast
# and copy pc-bios/{openbios-ppc,vgabios-stdvga.bin,qemu_vga.ndrv} into
# /opt/qemu-ppc-fast/share/qemu/ — ninja alone installs no firmware, and the machine
# needs all three (OpenBIOS boots it, Mac OS drives the display via the ndrv).
#
# via=pmu IS MANDATORY. The default via=cuda breaks USB keyboard and mouse in
# this guest. With via=pmu the machine instantiates its OWN USB keyboard and
# mouse behind a hub — do NOT add -device usb-kbd/-device usb-mouse: a second
# HID pair splits QEMU's input routing across two mice and clicks go nowhere
# (cost an hour of this bring-up).
#
# TCG, NO KVM: ppc guest on x86 host. Starts PAUSED at the checkpoint (-S) and
# leans on idle auto-pause; an unwatched station costs ~0.
#
# NIC: sungem, the Ethernet of the machine itself; the guest has Apple's driver.
# It is a real bridged port on the retronet (rn-tapnet.sh), DHCP by reservation,
# no default route. The MAC is in the golden's device state: the real one is
# RN_MACOS9_MAC in the box's registry/local.env, the placeholder below is for the
# public repo. docs/lab/retronet/STATION-macos9.md
#
# NO AUDIO: QEMU's mac99 has no sound device (the community "screamer" patch is
# not in the fork). Nothing to declare, nothing to capture.
#
# POINTER: relative USB HID. Mac OS 9 has no driver for QEMU's usb-tablet
# (verified on the framebuffer: abs events never move the cursor), so the
# daemon runs its abs->rel bridge. The checkpoint pins Mouse tracking to
# "Very Slow", the only NON-accelerated setting, measured DEAD LINEAR at
# exactly 0.18 px per delta unit (600 units -> 108 px at every chunk size
# 1..32). SH_CURSOR_SCALE=5.5556 is that factor's reciprocal.
#
# CHECKPOINT MODE (resetMode=loadvm):
#   * Boots the persistent station-LOCAL qcow2 (NO -snapshot) so QMP
#     savevm/loadvm can create/restore the live "golden" reset point in it.
#   * If a 'golden' snapshot exists, boots STRAIGHT INTO it (-loadvm golden -S),
#     frozen until the first visitor. The first-ever bake launches cold.
set -e
D=/data/vms/streamhost/stations/macos9
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
RN_MACOS9_MAC="$(sed -n 's/^RN_MACOS9_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_MACOS9_MAC="${RN_MACOS9_MAC:-02:00:00:00:00:2c}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
qemu-img snapshot -l "$D/macos9-golden.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# streamhost display fast-poll (fork patch); its run-state idle gate keeps a
# paused TCG station at ~0 cost.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run macos9 -- /opt/qemu-museum-2/bin/qemu-system-ppc \
  -L /opt/qemu-ppc-fast/share/qemu \
  -name streamhost-macos9 \
  -accel tcg -m 512 \
  -M mac99,via=pmu -cpu g4 \
  -g 1024x768x32 \
  -display dbus,p2p=on \
  -netdev tap,id=rn0,ifname=macos9rn0,script=no,downscript=no \
  -device sungem,netdev=rn0,mac="$RN_MACOS9_MAC" \
  -drive file=$D/macos9-golden.qcow2,format=qcow2,cache=writeback,aio=threads \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station macos9 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54150 loadvm='${LOADVM:-<none: cold boot>}' (checkpoint, no -snapshot)"
