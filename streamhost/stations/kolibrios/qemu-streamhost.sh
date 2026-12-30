#!/bin/bash
# Launch tile 'kolibrios' (VMID 97) QEMU with the streamhost display wiring.
# Kill only by pidfile. This REPLACES the neko capture for this one tile during
# its pilot; neko is restored by ROLLBACK.md.
#
# GOLDEN FIXTURE (resetMode=loadvm): the KolibriOS LiveCD has NO writable disk,
# so a scratch qcow2 (state.qcow2, virtio, never booted by the guest) is attached
# SOLELY to hold the live 'golden' savevm snapshot. Runs WITHOUT -snapshot so the
# snapshot persists. When the 'golden' snapshot exists we boot straight into it with
# -loadvm golden (device models here are IDENTICAL to qemu-setup.sh, only display/
# audio backends differ, which are NOT part of vmstate). NEVER delete state.qcow2.
#
# NETWORK: a tap on the retronet bridge vmbr-rn (rn-tapnet.sh, containment chain KOLIBRIOSRN-IN), 10.99.0.4 by DHCP,
# no default route. The CD is the museum's own build with a mended NetSurf and an ICQ client
# (scripts/build-guests/assets/kolibrios/retronet/make-cd.sh, docs/lab/retronet/STATION-kolibrios.md).
set -e
BASE=/data/vms/streamhost/stations/kolibrios
[ -f "$BASE/qemu.pid" ] && kill "$(cat "$BASE/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$BASE/qmp.sock" "$BASE/qemu.pid"
# The tap and the guard chain come first; without a verified guard this script stops here.
bash "$BASE/rn-tapnet.sh" up
# The card's real MAC is box-local; the committed one is a placeholder. It must match the one in the golden.
RN_LOCAL_ENV="${RN_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
RN_KOLIBRIOS_MAC="02:00:00:00:00:04"
if [ -r "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^RN_KOLIBRIOS_MAC=//p' "$RN_LOCAL_ENV" | head -1)"
  [ -n "$_m" ] && RN_KOLIBRIOS_MAC="$_m"
fi

# Auto-load the golden fixture snapshot if present in the scratch state disk.
LOADVM=()
if qemu-img snapshot -l "$BASE/state.qcow2" 2>/dev/null | grep -qw golden; then
  LOADVM=(-loadvm golden -S)
fi

# streamhost display fast-poll (pve-qemu 0047): dbus poll every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
nohup kh-emu-run kolibrios -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name streamhost-kolibrios \
  -enable-kvm -m 256 -smp 2 \
  -machine pc-i440fx-11.0 -cpu host \
  -rtc base=localtime \
  -cdrom /data/vms/streamhost/assets/kolibrios/kolibri-retronet.iso -boot d \
  -vga std \
  -usb -device usb-tablet \
  -drive file="$BASE/state.qcow2",if=virtio,format=qcow2 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 -device AC97,audiodev=snd0 \
  "${LOADVM[@]}" \
  -netdev tap,id=rn0,ifname=kolibriosrn0,script=no,downscript=no -device e1000,netdev=rn0,mac="$RN_KOLIBRIOS_MAC" \
  -qmp unix:"$BASE/qmp.sock",server=on,wait=off \
  -pidfile "$BASE/qemu.pid" \
  >"$BASE/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$BASE/qmp.sock" ] && [ -f "$BASE/qemu.pid" ] && break
  sleep 0.5
done
echo "tile kolibrios qemu pid=$(cat "$BASE/qemu.pid" 2>/dev/null) qmp=$BASE/qmp.sock udp=54097 loadvm=${LOADVM[*]:-none}"
