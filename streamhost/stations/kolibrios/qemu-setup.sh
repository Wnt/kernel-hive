#!/bin/bash
# SETUP launcher for tile 'kolibrios' golden-fixture build.
# Identical device models to production (qemu-streamhost.sh) EXCEPT:
#   - display: none (framebuffer captured via QMP screendump; not part of vmstate)
#   - audiodev: none  (AC97 device model kept; backend not part of vmstate)
#   - attaches the scratch state.qcow2 (virtio) that will HOLD the 'golden' snapshot
# Runs WITHOUT -snapshot so savevm can persist. Kill only by pidfile.
set -e
BASE="${TILE_DIR:-/data/vms/streamhost/stations/kolibrios}"
H="$(cd "$(dirname "$0")" && pwd)"
ISO="${KOLIBRI_ISO:-/data/vms/streamhost/assets/kolibrios/kolibri-retronet.iso}"
[ -f "$BASE/qemu.pid" ] && kill "$(cat "$BASE/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$BASE/qmp.sock" "$BASE/qemu.pid"
# The tap and the guard chain come first; without a verified guard this script stops here.
bash "$H/rn-tapnet.sh" up
# The card's real MAC is box-local; the committed one is a placeholder. It must match the one in the golden.
RN_LOCAL_ENV="${RN_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
RN_KOLIBRIOS_MAC="02:00:00:00:00:04"
if [ -r "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^RN_KOLIBRIOS_MAC=//p' "$RN_LOCAL_ENV" | head -1)"
  [ -n "$_m" ] && RN_KOLIBRIOS_MAC="$_m"
fi
nohup kh-emu-run --dir "$BASE" --slot 97 kolibrios -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name streamhost-kolibrios \
  -enable-kvm -m 256 -smp 2 \
  -machine pc-i440fx-11.0 -cpu host \
  -rtc base=localtime \
  -cdrom "$ISO" -boot d \
  -vga std \
  -usb -device usb-tablet \
  -display none \
  -audiodev none,id=snd0 -device AC97,audiodev=snd0 \
  -netdev tap,id=rn0,ifname=kolibriosrn0,script=no,downscript=no -device e1000,netdev=rn0,mac="$RN_KOLIBRIOS_MAC" \
  -drive file="$BASE/state.qcow2",if=virtio,format=qcow2 \
  -qmp unix:"$BASE/qmp.sock",server=on,wait=off \
  -pidfile "$BASE/qemu.pid" \
  >"$BASE/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$BASE/qmp.sock" ] && [ -f "$BASE/qemu.pid" ] && break
  sleep 0.5
done
echo "setup kolibrios qemu pid=$(cat "$BASE/qemu.pid" 2>/dev/null)"
