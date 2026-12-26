#!/bin/bash
# Power Macintosh G3 All-in-One: puts the finished disk, the ROM and the two settings files in place and checks them.
# The disk was installed by hand from the discs in docs/guests/g3aio.md, which also has the steps. Build the emulator
# with emulators/build-dingusppc.sh. Nothing here may go into the repo.
set -euo pipefail
STAGING="${G3AIO_STAGING:?a directory with aio.qcow2, g3v3.rom, nvram.bin and pram.bin}"
DEST="${G3AIO_ASSETS:?where bin/ and media/ go}"
check() { printf '%s  %s\n' "$2" "$1" | sha256sum --check --status; }
check "$STAGING/aio.qcow2" 946ddc1b3022a558369162ec11185462bdd1f200e9c7ec922c0a669db3a7fd85
check "$STAGING/g3v3.rom" 6e389f7f2621d0a8e0302a68946cb49eef4fe17a650a0b5da1c0314e53b5c55c
mkdir -p "$DEST/media"
# DingusPPC maps the disk into memory, so it has to be raw; the empty parts stay holes
qemu-img convert -O raw "$STAGING/aio.qcow2" "$DEST/media/g3aio.img.new"
check "$DEST/media/g3aio.img.new" 88c9b93efd49ddfe65f989c19f13f6227529f611acbfdc695177abb875f75f7f
mv "$DEST/media/g3aio.img.new" "$DEST/media/g3aio.img"
install -m 444 "$STAGING/g3v3.rom" "$STAGING/nvram.bin" "$STAGING/pram.bin" "$DEST/media/"
chmod 444 "$DEST/media/g3aio.img"
