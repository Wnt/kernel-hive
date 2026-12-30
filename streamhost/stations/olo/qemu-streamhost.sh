#!/bin/bash
# Launch tile 'olo' (VMID 228) QEMU with the streamhost display wiring.
# Kill only by pidfile.
#
# Olo 2026.12.20 (a Rust/Wayland desktop "in the spirit of BeOS") on its
# supported base, Fedora 45, installed from the Fedora Cloud Base image by
# upstream's own headless installer (`olo-installer --console --yes
# --login-screen`). Builder: scripts/build-guests/tiles/olo.sh.
#
# GOLDEN FIXTURE MODE (resetMode=loadvm):
#   * If a 'golden' snapshot exists, boots STRAIGHT INTO it (-loadvm golden -S).
#   * Otherwise cold-boots to Olo's own login screen (olo-login), which has no
#     automatic login and waits for the password. The golden is what makes the
#     logged-in desktop an exhibit.
#
# WHY THIS DEVICE SET (docs/guests/olo.md)
#   * virtio-vga WITHOUT virgl. Upstream says Olo needs a GPU; this box has no
#     render node to lend, and a virgl device cannot be snapshotted. Olo's
#     compositor instead runs on its own test-seat path (OLO_TEST_SEAT=seat0 +
#     ANVIL_DRM_DEVICE=/dev/dri/card0, set in the GUEST), which composes with
#     llvmpipe through GBM on the plain virtio-gpu KMS device; the apps draw with
#     lavapipe. xres/yres pin the 1280x800 canvas through EDID.
#   * 4 cores: llvmpipe and lavapipe are the GPU here, and Olo's app_server
#     keeps the last core for its own loop.
#   * usb-tablet on xHCI is the absolute pointer (libinput, no guest agent).
#   * virtio-blk system disk: the ONLY writable block device, so `savevm` puts
#     the vmstate in it.
#   * Two NICs, DIFFERENT roles, declared in this order (PCI slots follow
#     declaration order and `loadvm` matches by slot):
#       rn0  tap olorn0 on vmbr-rn  -> the retronet web plane (DHCP, no default
#            route; contained by rn-tapnet.sh's OLORN-IN chain)
#       n0   slirp restrict=on      -> no route anywhere; carries only the
#            hostfwd'd sshd that `labctl exec olo` uses
#   * THE ORDER OF THE -device FLAGS IS LOAD-BEARING. Change it and re-bake.
set -e
D="${OLO_DIR:-/data/vms/streamhost/stations/olo}"
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
# Retronet link: create/enslave the vmbr-rn tap and arm the guest-containment
# chain BEFORE QEMU opens it (script=no means QEMU attaches to an EXISTING tap).
# Fail-closed under set -e: no containment, no guest.
bash "$(dirname "$0")/rn-tapnet.sh" up
# UNIQUE per-station MAC on vmbr-rn. The real value is box-local in gitignored
# registry/local.env RN_OLO_MAC; the committed fallback is a scrubbed
# placeholder. The MAC is ALSO in the golden's device vmstate, so this mac=
# must MATCH the one the golden was baked with.
RN_OLO_MAC="02:00:00:00:00:33" # placeholder (committed); real value from local.env
RN_LOCAL_ENV=/data/kernel-hive/registry/local.env
if [ -f "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^[[:space:]]*RN_OLO_MAC=//p' "$RN_LOCAL_ENV" | tail -1 | tr -d '\042\047')"
  [ -n "$_m" ] && RN_OLO_MAC="$_m"
fi
LOADVM=""
qemu-img snapshot -l "$D/olo.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# streamhost display fast-poll (pve-qemu 0047): dbus poll every SH_DBUS_UPDATE_MS ms.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden (or vanish when unset/cold-boot)
nohup kh-emu-run olo -- /opt/qemu-museum-5/bin/qemu-system-x86_64 \
  -L /opt/qemu-station/share/kvm \
  -name "streamhost-${OLO_NAME:-olo}" \
  -enable-kvm -m 4096 -smp cores=4,sockets=1 \
  -machine pc-q35-11.0 -cpu host \
  -drive file="$D/olo.qcow2",if=none,id=hd0,format=qcow2,cache=writeback,discard=unmap \
  -device virtio-blk-pci,drive=hd0,bootindex=1 \
  -device virtio-vga,xres=1280,yres=800 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 \
  -device qemu-xhci,id=xhci \
  -device usb-kbd,bus=xhci.0 \
  -device usb-tablet,bus=xhci.0 \
  -device intel-hda,id=hda -device hda-duplex,bus=hda.0,audiodev=snd0 \
  -object rng-random,id=rng0,filename=/dev/urandom \
  -device virtio-rng-pci,rng=rng0 \
  -netdev tap,id=rn0,ifname="${OLO_TAP:-olorn0}",script=no,downscript=no \
  -device virtio-net-pci,netdev=rn0,id=net0,mac="$RN_OLO_MAC" \
  -netdev user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:"${OLO_SSH_PORT:-5928}"-:22 \
  -device e1000e,netdev=n0,id=net1 \
  $LOADVM \
  -boot menu=off,strict=on \
  -qmp unix:"$D/qmp.sock",server=on,wait=off \
  -pidfile "$D/qemu.pid" \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
[ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ]
echo "tile olo qemu pid=$(cat "$D/qemu.pid") qmp=$D/qmp.sock udp=54228 loadvm='${LOADVM:-<none: cold boot>}' (Olo on Fedora 45; retronet 10.99.0.51 via tap ${OLO_TAP:-olorn0})"
