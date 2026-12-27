#!/bin/bash
# Power Macintosh G3 All-in-One: puts the finished disk, the ROM and the two settings files in place and checks them.
# The disk was installed by hand from the discs in docs/guests/g3aio.md, which also has the steps. Build the emulator
# with emulators/build-dingusppc.sh. Nothing here may go into the repo.
set -euo pipefail
STAGING="${G3AIO_STAGING:?a directory with aio.qcow2, g3v3.rom, nvram.bin and pram.bin}"
DEST="${G3AIO_ASSETS:?where bin/ and media/ go}"
check() { printf '%s  %s\n' "$2" "$1" | sha256sum --check --status; }
check "$STAGING/aio.qcow2" 047dde10d5f279cfed2a81c8463396c3603138c875c5944465af4e5a0c8b3b86
check "$STAGING/g3v3.rom" 6e389f7f2621d0a8e0302a68946cb49eef4fe17a650a0b5da1c0314e53b5c55c
mkdir -p "$DEST/media"
# DingusPPC maps the disk into memory, so it has to be raw; the empty parts stay holes
qemu-img convert -O raw "$STAGING/aio.qcow2" "$DEST/media/g3aio.img.new"
check "$DEST/media/g3aio.img.new" 4d802f36bbf414ff14c61d119faa380b5220d3e113032cebe7a421c6a72d4ea7
mv "$DEST/media/g3aio.img.new" "$DEST/media/g3aio.img"
install -m 444 "$STAGING/g3v3.rom" "$STAGING/nvram.bin" "$STAGING/pram.bin" "$DEST/media/"
chmod 444 "$DEST/media/g3aio.img"
