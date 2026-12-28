#!/bin/bash
# Build /opt/qemu-g5, the QEMU and the firmware of station g5, as an installable tree.
#
# Runs in a throwaway debian:trixie root (container or chroot), never on labhost
# itself. The disk image is hand-made: see docs/guests/g5.md.
#
#   SRC       a clone of github.com/cat7/qemu, branch G5-openbios, at 150751b9a4
#   OPENBIOS  a clone of github.com/cat7/openbios, branch G5-openbios, at de698b8e0e
#   OUT       where opt/qemu-g5 is staged (default: ./out)
set -euo pipefail

SRC=${SRC:?a clone of github.com/cat7/qemu at 150751b9a4}
OPENBIOS=${OPENBIOS:?a clone of github.com/cat7/openbios at de698b8e0e}
OUT=${OUT:-$PWD/out}
HERE=$(cd "$(dirname "$0")" && pwd)
PATCHES=$HERE/../../../streamhost/qemu-patches/g5-cat7
RING=$HERE/../../../streamhost/qemu-patches/0024-sungem-receive-again-after-a-full-ring.patch

apt-get install -y --no-install-recommends build-essential ninja-build pkgconf python3-venv \
  python3-setuptools flex bison git ca-certificates libglib2.0-dev libpixman-1-dev libslirp-dev \
  libpng-dev zlib1g-dev libgdk-pixbuf-2.0-dev gcc-powerpc-linux-gnu xsltproc fcode-utils

cd "$SRC"
for p in "$PATCHES"/*.patch; do git apply "$p"; done
# Only the net.c half: this tree's sungem already flushes the queue on RXDMA_KICK.
git apply --include=net/net.c "$RING"
mkdir -p build && cd build
../configure --target-list=ppc64-softmmu --prefix=/opt/qemu-g5 --enable-dbus-display --enable-png \
  --enable-slirp --enable-tools --disable-docs --disable-gtk --disable-sdl --disable-vnc --disable-spice \
  --disable-opengl --disable-werror --extra-cflags="-O2 -ffp-contract=off"
nice -n 19 ninja -j"${JOBS:-2}" qemu-system-ppc64 qemu-img

cd "$OPENBIOS"
config/scripts/switch-arch ppc
nice -n 19 make -j"${JOBS:-2}" CROSS_COMPILE=powerpc-linux-gnu- \
  EXTRACFLAGS="-Wno-array-bounds -Wno-address-of-packed-member"

T=$OUT/opt/qemu-g5
mkdir -p "$T/bin" "$T/share/qemu"
strip -o "$T/bin/qemu-system-ppc64" "$SRC/build/qemu-system-ppc64"
strip -o "$T/bin/qemu-img" "$SRC/build/qemu-img"
cp "$SRC"/pc-bios/{vgabios-stdvga.bin,qemu_vga.ndrv} "$T/share/qemu/"
cp "$OPENBIOS/obj-ppc/openbios-qemu.elf" "$T/share/qemu/openbios-ppc64-g5"
(cd "$T" && sha256sum bin/* share/qemu/*)
