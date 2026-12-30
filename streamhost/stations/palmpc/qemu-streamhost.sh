#!/bin/bash
# Station palmpc: the Windows 95 PC at the other end of the PalmPilot's HotSync cradle.
# Kill only by pidfile.
#
# palmpc-golden.qcow2 holds the disk AND the 'golden' checkpoint (RAM and devices), so it
# boots straight into PalmPilot Desktop; without the checkpoint it boots cold. The
# checkpoint loads only on this device set: change one and make the other new
# (docs/guests/palmpc.md).
#   COM1  com1.sock, the cradle's cable: scripts/hotsync/cable.py joins it to the PalmPilot.
#   COM2  com2.sock, the pointer: streamhost writes to C:\WARPCOM.EXE (guest-agents/win9x/warpcom.c).
#   Network: a card on the retronet bridge, for the museum's printer hpm477
#   (rn-tapnet.sh, docs/lab/retronet/STATION-palmpc.md).
set -e
D=/data/vms/streamhost/stations/palmpc
DISK="$D/palmpc-golden.qcow2"
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/com1.sock" "$D/com2.sock" "$D/qemu.pid"
LOADVM=""
qemu-img snapshot -l "$DISK" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# The tap and the guard chain come first; without a verified guard this script stops here.
bash "$D/rn-tapnet.sh" up
# The card's real MAC is box-local; the committed one is a placeholder. The checkpoint holds the real one.
RN_LOCAL_ENV="${RN_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
RN_PALMPC_MAC="02:00:00:00:00:07"
if [ -r "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^RN_PALMPC_MAC=//p' "$RN_LOCAL_ENV" | head -1)"
  [ -n "$_m" ] && RN_PALMPC_MAC="$_m"
fi
# streamhost display fast-poll (pve-qemu 0047): dbus poll every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden (or vanish on a cold boot)
nohup kh-emu-run palmpc -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name streamhost-palmpc \
  -enable-kvm -m 256 -smp 1 \
  -machine pc-i440fx-11.0,acpi=off,usb=off,kernel-irqchip=off,accel=kvm -cpu pentium,-apic \
  -rtc base=localtime \
  -boot c \
  -vga std \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 -device sb16,audiodev=snd0 \
  -drive file="$DISK",format=qcow2,if=ide \
  -netdev tap,id=n0,ifname=palmpcrn0,script=no,downscript=no -device pcnet,netdev=n0,mac="$RN_PALMPC_MAC" \
  -chardev socket,id=com1,path=$D/com1.sock,server=on,wait=off -serial chardev:com1 \
  -chardev socket,id=com2,path=$D/com2.sock,server=on,wait=off -serial chardev:com2 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "tile palmpc qemu pid=$(cat $D/qemu.pid 2>/dev/null) qmp=$D/qmp.sock udp=54249 loadvm='${LOADVM:-<none: cold boot>}' (golden, no -snapshot)"
