#!/usr/bin/env bash
###############################################################################
# build-guests/tiles/sculpt.sh
#
# Genode Sculpt OS 25.04 — the microkernel "component graph" desktop
# (Leitzentrale). Tier 1 (QEMU/KVM, x86-64). There is nothing to compile: the
# guest is the official Genode Labs release disk image plus the depot packages
# its '+' menu starts, both downloaded from origin and composed into one writable
# qcow2. The packages are on the disk because the station's contained network
# cannot reach depot.genode.org.
#
#   sculpt/pkgs.txt         which packages (and catalogues) the depot holds
#   sculpt/depot-fetch.py   downloads them, checking every signature against the
#                           provider keys inside the pinned image
#   sculpt/compose-disk.py  rebuilds the image's third partition over the whole
#                           disk, named GENODE* so Sculpt uses it at boot
#   sculpt/config/          copied over Sculpt's built-in configuration at boot
#   sculpt/seed/            files the started programs find on the disk
#
#   media : https://genode.org/files/sculpt/sculpt-25-04.img
#   size  : 33,923,072 bytes
#   sha256: 54e8bd5f3b7c5ebf0fac84aa2c103d8bb8efa62ef6bcb5a08f2cad42cc29c366
###############################################################################
set -euo pipefail

OS_ID="sculpt"
URL="https://genode.org/files/sculpt/sculpt-25-04.img"
SHA256="54e8bd5f3b7c5ebf0fac84aa2c103d8bb8efa62ef6bcb5a08f2cad42cc29c366"
WORK="${WORK:-/data/vms/build-${OS_ID}}"
OUT="${OUT:-/data/gallery-guests/Sculpt}"
IMG="$WORK/sculpt-25-04.img"
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)/sculpt"
DISK="$OUT/sculpt.qcow2"

log() { printf '[build:%s] %s\n' "$OS_ID" "$*" >&2; }
die() {
  log "ERROR: $*"
  exit 1
}

mkdir -p "$WORK" "$OUT"

if [ ! -f "$IMG" ]; then
  log "fetching $URL"
  curl -fsSL -o "$IMG.part" "$URL" || die "download failed"
  mv "$IMG.part" "$IMG"
fi

log "verifying publisher sha256"
have="$(sha256sum "$IMG" | awk '{print $1}')"
[ "$have" = "$SHA256" ] || die "sha256 mismatch: got $have want $SHA256"

log "fetching and verifying the depot packages"
rm -rf "$WORK/config" "$WORK/root"
nice -n 19 python3 -I "$HERE/compose-disk.py" --image "$IMG" --extract-config "$WORK/config"
nice -n 19 python3 -I "$HERE/depot-fetch.py" --keys "$WORK/config/depot" --out "$WORK/packages" --pkgs "$HERE/pkgs.txt"

log "composing writable station disk $DISK (4 GiB)"
mkdir -p "$WORK/root/config/25.04"
cp -a "$WORK/packages/depot" "$WORK/root/"
cp -r "$WORK/config/depot/." "$WORK/root/depot/"
cp -r "$HERE/config/." "$WORK/root/config/25.04/"
cp -r "$HERE/seed/." "$WORK/root/"
nice -n 19 python3 -I "$HERE/compose-disk.py" --image "$IMG" --tree "$WORK/root" --out "$WORK/disk.raw"
nice -n 19 qemu-img convert -f raw -O qcow2 "$WORK/disk.raw" "$DISK.tmp"
rm -f "$WORK/disk.raw"
mv "$DISK.tmp" "$DISK"

log "done: $DISK"
log "curate the scene and bake: docs/guests/sculpt.md, Checkpoint"
