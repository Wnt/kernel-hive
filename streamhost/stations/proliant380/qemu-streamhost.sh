#!/bin/bash
# proliant380: Windows 2000 Server SP4, a domain controller with Active Directory (docs/guests/proliant380.md).
# Emulated is a generic PC (i440FX, Pentium III, Cirrus, rtl8139), not Compaq's own hardware.
#   * No -snapshot: the savevm `golden` lives in the disk, and reset is loadvm (station.env.fixture).
#     With a golden present the station comes up in it, frozen; without one it boots cold for a bake.
#   * The clock starts at 16 March 2001 and runs with the machine (clock=vm): the domain, its tickets and the
#     directory agree on the time after every reset, however old the checkpoint is.
#   * NETWORK: a tap on the retronet bridge vmbr-rn (rn-tapnet.sh, containment chain PROLIANT380RN-IN), 10.99.0.210, static, no
#     default route. The guest's own TCP/IP filter keeps the other machines out of it; its DNS server asks 10.99.0.2 for
#     every name outside aldermoor.local (docs/lab/retronet/STATION-proliant380.md).
#   * -cpu pentium3 is a processor the server was sold with. Do not change the device set: the golden binds to it.
set -e
B=/data/vms/streamhost/stations/proliant380
DISK="$B/disk.qcow2"
[ -f "$B/qemu.pid" ] && kill "$(cat "$B/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$B/qmp.sock" "$B/qemu.pid"
# The tap and the guard chain come first; without a verified guard this script stops here.
bash "$B/rn-tapnet.sh" up
# The card's real MAC is box-local; the committed one is a placeholder. It must match the one in the golden.
RN_LOCAL_ENV="${RN_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
RN_PROLIANT380_MAC="02:00:00:00:00:d2"
if [ -r "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^RN_PROLIANT380_MAC=//p' "$RN_LOCAL_ENV" | head -1)"
  [ -n "$_m" ] && RN_PROLIANT380_MAC="$_m"
fi
LOADVM=()
qemu-img snapshot -l "$DISK" 2>/dev/null | grep -qw golden && LOADVM=(-loadvm golden -S)
# streamhost display fast-poll (pve-qemu 0047): dbus polls every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
nohup kh-emu-run proliant380 -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name streamhost-proliant380 \
  -enable-kvm -m 512 -smp 1 \
  -machine pc-i440fx-11.0 -cpu pentium3 \
  -rtc base=2001-03-16T10:00:00,clock=vm \
  -boot c \
  -vga cirrus \
  -display dbus,p2p=on \
  -usb -device usb-tablet \
  -drive file="$DISK",format=qcow2,if=ide,index=0,discard=unmap,detect-zeroes=unmap \
  -netdev tap,id=n0,ifname=proliant380rn0,script=no,downscript=no -device rtl8139,netdev=n0,mac="$RN_PROLIANT380_MAC" \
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
