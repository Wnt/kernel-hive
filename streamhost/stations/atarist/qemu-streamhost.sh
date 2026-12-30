#!/bin/bash
# Launch tile 'atarist' (VMID 216) QEMU with the streamhost display wiring.
# BRIDGE tile: a captured Debian-13 (trixie) kiosk running Hatari (windowed) emulating
# an Atari ST booting EmuTOS to the GEM desktop (see scripts/build-guests/tiles/atarist.sh,
# scripts/atarist-tile-notes.md, streamhost/BRIDGE.md). Kill only by pidfile.
#
# GOLDEN FIXTURE tile (resetMode=loadvm, like alpine/haiku). The overlay.qcow2 holds
# an INTERNAL 'golden' snapshot (full RAM+device state) of the running EmuTOS GEM desktop.
#   * If the golden snapshot is present, boot STRAIGHT INTO it (-loadvm golden) so the
#     tile comes up already on the GEM desktop (no EmuTOS boot, no keypresses).
#   * overlay.qcow2 is a THIN qcow2 OVERLAY on the read-only shared base
#     /data/vms/bridge/bridge-base-trixie.qcow2 — NEVER delete/recreate it (the golden
#     snapshot lives inside it). Runs WITHOUT -snapshot so savevm persists.
#   * Device set MUST match the golden bake EXACTLY or -loadvm golden fails.
set -e
BASE=/data/vms/streamhost/stations/atarist
OVERLAY="$BASE/overlay.qcow2"
[ -f "$BASE/qemu.pid" ] && kill "$(cat "$BASE/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$BASE/qmp.sock" "$BASE/qemu.pid"
# The display of the MT-32 on the MIDI port: 1 MB of memory that this file and a PCI
# device of the kiosk share. Bytes 0-19 are the characters, byte 21 is the MIDI MESSAGE
# lamp (docs/guests/atarist.md). It is part of the checkpoint, so a reset resets it.
rm -f "$BASE/mt32.lcd"
truncate -s 1M "$BASE/mt32.lcd"
# Boot straight into the golden GEM-desktop fixture if the snapshot is present.
LOADVM=""
qemu-img snapshot -l "$OVERLAY" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# streamhost display fast-poll (pve-qemu 0047): dbus poll every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden (or vanish when unset/cold-boot)
nohup kh-emu-run --rw "$BASE/mt32.lcd" atarist -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name streamhost-atarist \
  -enable-kvm -m 1536 -smp 2 -machine pc-i440fx-11.0 -cpu host \
  -rtc base=localtime \
  -drive file="$OVERLAY",if=ide,format=qcow2 -boot c \
  -vga std \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 -device AC97,audiodev=snd0 \
  -usb -device usb-tablet \
  -netdev user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:5816-:22 -device e1000,netdev=n0 \
  -object memory-backend-file,id=mt32,size=1M,share=on,mem-path="$BASE/mt32.lcd" \
  -device ivshmem-plain,memdev=mt32,master=on,addr=0x1e \
  $LOADVM \
  -qmp unix:$BASE/qmp.sock,server=on,wait=off \
  -pidfile $BASE/qemu.pid \
  >"$BASE/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$BASE/qmp.sock" ] && [ -f "$BASE/qemu.pid" ] && break
  sleep 0.5
done
echo "tile atarist qemu pid=$(cat $BASE/qemu.pid 2>/dev/null) qmp=$BASE/qmp.sock udp=54116 ssh=127.0.0.1:5816 loadvm='${LOADVM:-<none: cold boot>}'"
