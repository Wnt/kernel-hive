#!/bin/bash
# proliant380: Windows 2000 Server SP4, a domain controller with Active Directory (docs/guests/proliant380.md).
# Emulated is a generic PC (i440FX, Pentium III, Cirrus, rtl8139), not Compaq's own hardware.
#   * No -snapshot: the savevm `golden` lives in the disk, and reset is loadvm (station.env.fixture).
#     With a golden present the station comes up in it, frozen; without one it boots cold for a bake.
#   * The clock starts at 16 March 2001 and runs with the machine (clock=vm): the domain, its tickets and the
#     directory agree on the time after every reset, however old the checkpoint is.
#   * NETWORK: QEMU's own, restrict=on. A domain controller runs DNS and must never answer the other machines
#     of the museum, so it has no tap and no bridge. Its card needs a link, or Active Directory's DNS stops.
#   * -cpu pentium3 is a processor the server was sold with. Do not change the device set: the golden binds to it.
set -e
B=/data/vms/streamhost/stations/proliant380
DISK="$B/disk.qcow2"
[ -f "$B/qemu.pid" ] && kill "$(cat "$B/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$B/qmp.sock" "$B/qemu.pid"
LOADVM=()
qemu-img snapshot -l "$DISK" 2>/dev/null | grep -qw golden && LOADVM=(-loadvm golden -S)
# streamhost display fast-poll (pve-qemu 0047): dbus polls every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
nohup kh-emu-run proliant380 -- /opt/qemu-station/bin/qemu-system-x86_64 \
  -name streamhost-proliant380 \
  -enable-kvm -m 512 -smp 1 \
  -machine pc-i440fx-11.0 -cpu pentium3 \
  -rtc base=2001-03-16T10:00:00,clock=vm \
  -boot c \
  -vga cirrus \
  -display dbus,p2p=on \
  -usb -device usb-tablet \
  -drive file="$DISK",format=qcow2,if=ide,index=0,discard=unmap,detect-zeroes=unmap \
  -netdev user,id=n0,restrict=on -device rtl8139,netdev=n0,mac=02:00:00:00:00:01 \
  -chardev socket,id=com1,path="$B/com1.sock",server=on,wait=off -serial chardev:com1 \
  "${LOADVM[@]}" \
  -qmp unix:"$B/qmp.sock",server=on,wait=off \
  -pidfile "$B/qemu.pid" \
  >"$B/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$B/qmp.sock" ] && [ -f "$B/qemu.pid" ] && break
  sleep 0.5
done
echo "station proliant380 qemu pid=$(cat "$B/qemu.pid" 2>/dev/null) qmp=$B/qmp.sock udp=54253 loadvm='${LOADVM[*]:-<none: cold boot>}'"
