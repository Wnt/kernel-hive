#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'ataritt' (slot 156): Atari TT030 with Atari System V. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-6, docs/lab/MUSEUM-QEMU.md: machine ataritt, a 68030 in TCG.
# docs/guests/ataritt.md
#
# COLD BOOT: Atari's boot loader and the kernel time their delay loops with an 8-bit counter. On a
# loaded host a measurement can wrap, and the boot then takes minutes. The golden was made on an idle
# machine and carried in; make a new one the same way.
#
# SCREEN: the TT's own high resolution, 1280x960 in black and white, X11 with Motif.
#
# POINTER: absolute, the daemon warps it in the guest's X server (x11warp, 10.99.0.48:6000). The
# session runs "xhost +gateway", and gateway is 10.99.0.1 in the guest's /etc/hosts. A drag is relative
# (SH_X11WARP_GRAB). seamless=off takes away the IKBD's absolute pointer, which is for GEM: while a
# machine has one, QEMU's D-Bus refuses relative motion and no window can be dragged.
#
# NETWORK: a bridged port on the retronet (rn-tapnet.sh), static address 10.99.0.48, no default
# route. The MAC is in the golden's device state: the real one is RN_ATARITT_MAC in the box's
# registry/local.env, the placeholder below is for the public repo.
set -e
D=/data/vms/streamhost/stations/ataritt
A=/data/vms/streamhost/assets/ataritt
Q=/opt/qemu-museum-6
DISK=$D/disk.qcow2 # overlay on the base disk in $A
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock"
RN_ATARITT_MAC="$(sed -n 's/^RN_ATARITT_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_ATARITT_MAC="${RN_ATARITT_MAC:-02:00:00:00:00:30}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run ataritt -- "$Q/bin/qemu-system-m68k" -L "$Q/share/qemu" \
  -name streamhost-ataritt \
  -M ataritt,nvram=$D/asv.nvram,riebl-addr=0x10000,seamless=off -m 64 -bios "$A/tos306us.img" \
  -drive file=$DISK,format=qcow2,if=scsi,index=0 \
  -net nic,model=atari-riebl,netdev=rn0,macaddr="$RN_ATARITT_MAC" \
  -display dbus,p2p=on -audio none \
  -netdev tap,id=rn0,ifname=atarittrn0,script=no,downscript=no \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station ataritt qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54156 loadvm='${LOADVM:-<none>}'"
