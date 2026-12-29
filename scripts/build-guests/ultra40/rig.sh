#!/bin/bash
# rig.sh <dir> [extra qemu args]: start the installer's machine on <dir>/disk.qcow2, without a network, and hold its serial console.
# The devices are those of streamhost/stations/ultra40/qemu-streamhost.sh. Kills only by its own pidfile.
set -euo pipefail
D="$(realpath "$1")"
shift
HERE="$(cd "$(dirname "$0")" && pwd)"
Q="${QEMU_PREFIX:-/opt/qemu-museum-8}"
[ ! -f "$D/qemu.pid" ] || {
  kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
  sleep 1
}
rm -f "$D"/*.sock "$D/qemu.pid"
nohup nice -n 19 kh-emu-run ultra40 --slot 160 --dir "$D" -- "$Q/bin/qemu-system-x86_64" -L "$Q/share/qemu" \
  -name ultra40-rig -enable-kvm -m 1024 -smp 1 -machine pc-i440fx-11.0 -rtc base=localtime \
  -cpu "Opteron_G1-v1,model-id=AMD Opteron(tm) Processor 246,tsc-frequency=2000000000" \
  -device VGA,id=vga0,vgamem_mb=16,bus=pci.0,addr=0x2 -display none \
  -audiodev none,id=snd0 -device AC97,audiodev=snd0,bus=pci.0,addr=0x4 \
  -drive "file=$D/disk.qcow2,if=ide,index=0,media=disk,format=qcow2,discard=unmap" \
  -netdev user,id=rn0,restrict=on -device e1000,netdev=rn0,mac=02:00:00:00:00:06,bus=pci.0,addr=0x3 \
  -chardev "socket,id=ghid0,path=$D/gallery-hid.sock,server=on,wait=off" \
  -device gallery-hid-pci,id=ghid0,chardev=ghid0,bus=pci.0,addr=0x1e \
  -serial "unix:$D/serial.sock,server=on,wait=off" \
  -qmp "unix:$D/qmp.sock,server=on,wait=off" -pidfile "$D/qemu.pid" "$@" >"$D/qemu.log" 2>&1 </dev/null &
for _ in $(seq 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
[ -S "$D/qmp.sock" ] || {
  cat "$D/qemu.log" >&2
  exit 1
}
setsid nohup python3 "$HERE/serd.py" "$D" >/dev/null 2>&1 </dev/null &
