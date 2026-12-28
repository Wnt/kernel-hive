#!/bin/bash
# PS/2 Model 80: puts the station's own files in place. OS/2 2.0 was installed by hand from IBM's diskettes
# (docs/guests/ps2m80.md), so this takes a finished disk image, checks it and lays it out.
# Build the emulator first with emulators/build-86box.sh. Nothing of this goes into the repo.
set -euo pipefail
DEST="${PS2_ASSETS:?where bin/, media/ and roms/ go}"
DISK="${PS2_DISK:?the installed hard disk image}"
NVR="${PS2_NVR:?the directory with the two .nvr files}"
CFG="${PS2_CFG:?the 86box.cfg of the installation}"
ROMS="${PS2_ROMS:?a ROM directory of 86Box}"
SHA=2ba81c59724b8c5d7278c9867170c380fc6a9070b697e366e9e4d3ba3c61be2a
printf '%s  %s\n' "$SHA" "$DISK" | sha256sum --check --status
mkdir -p "$DEST/media"
install -m 444 "$DISK" "$DEST/media/hd.img"
install -m 644 "$CFG" "$DEST/media/86box.cfg"
cp -r "$NVR" "$DEST/media/nvr"
for dir in machines/ibmps2_m80 scsi/ibm hdd/esdi video/xga; do
  mkdir -p "$DEST/roms/$dir"
  cp "$ROMS/$dir/"* "$DEST/roms/$dir/"
done
