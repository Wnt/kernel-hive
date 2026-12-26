#!/bin/bash
# Build /opt/qemu-g4cube, the QEMU of station g4cube, as an installable tree.
#
# Runs in a throwaway debian:trixie root (container or chroot), never on labhost
# itself. The disk image is hand-made: see docs/guests/g4cube.md.
#
#   SRC  a tree of github.com/Wnt/qemu at 67f7e8b1e9
#   OUT  where opt/qemu-g4cube is staged (default: ./out)
set -euo pipefail

SRC=${SRC:?a checkout of github.com/Wnt/qemu at 67f7e8b1e9}
OUT=${OUT:-$PWD/out}
HERE=$(cd "$(dirname "$0")" && pwd)
PATCHES=$HERE/../../../streamhost/qemu-patches
OPENBIOS=https://raw.githubusercontent.com/mcayland/qemu/a3a5fd7967/pc-bios/openbios-ppc

apt-get install -y --no-install-recommends build-essential ninja-build pkgconf python3-venv \
  python3-setuptools flex bison curl ca-certificates libglib2.0-dev libpixman-1-dev libslirp-dev \
  libpng-dev zlib1g-dev libgdk-pixbuf-2.0-dev

cd "$SRC"
# The fork carries an older 0007: take the maintained file.
rm -f hw/misc/kh-ramabs.c
git apply --include='hw/misc/kh-ramabs.c' "$PATCHES"/0007-*.patch
for n in 0013 0015 0016 0017 0018 0019 0020 0021 0022 0023; do
  git apply "$PATCHES/$n"-*.patch
done
curl -fsSL "$OPENBIOS" -o pc-bios/openbios-ppc

mkdir -p build && cd build
../configure --target-list=ppc-softmmu --prefix=/opt/qemu-g4cube --enable-dbus-display --enable-png \
  --enable-slirp --enable-tools --disable-docs --disable-gtk --disable-sdl --disable-vnc --disable-spice \
  --disable-opengl --disable-werror
nice -n 19 ninja -j"${JOBS:-2}" qemu-system-ppc qemu-img

T=$OUT/opt/qemu-g4cube
mkdir -p "$T/bin" "$T/share/qemu"
strip -o "$T/bin/qemu-system-ppc" qemu-system-ppc
strip -o "$T/bin/qemu-img" qemu-img
cp ../pc-bios/{openbios-ppc,vgabios-stdvga.bin,qemu_vga.ndrv} "$T/share/qemu/"
(cd "$T" && sha256sum bin/* share/qemu/*)
