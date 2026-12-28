#!/bin/bash
# Build LEMU (github.com/tenox7/lemu, GPL-2.0, a branch of QEMU 11.1.93) with our patches, for the
# stations that need its machines: SPARC64 sun4u with OpenBoot and Rage Pro, POWER pSeries, HP C3700.
#   LEMU_BUILD=<scratch> LEMU_PREFIX=/opt/qemu-lemu-3 build-qemu-lemu.sh
# LEMU_TARGETS=sparc builds the 32-bit SPARC machines alone (voyager, /opt/qemu-lemu-sparc).
# The checkpoints of its stations depend on this binary: build into a new prefix and prove a restore first.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PATCHES="$HERE/../../../streamhost/qemu-patches/lemu"
COMMIT=a90cf450c111f38f674ba5853cf7ffc6d8a6f02d
BUILD="${LEMU_BUILD:?a scratch directory}"
PREFIX="${LEMU_PREFIX:?where to install}"
read -ra TARGETS <<<"${LEMU_TARGETS:-sparc64 ppc64 hppa}"
[ -d "$BUILD/lemu" ] || git clone --filter=blob:none https://github.com/tenox7/lemu.git "$BUILD/lemu"
cd "$BUILD/lemu"
git checkout -q "$COMMIT"
git reset -q --hard "$COMMIT"
git clean -fdq
for p in "$PATCHES"/*.patch; do patch -s -p1 <"$p"; done
mkdir -p build
cd build
../configure --prefix="$PREFIX" --target-list="$(printf '%s-softmmu,' "${TARGETS[@]}" | sed 's/,$//')" \
  --enable-slirp --enable-dbus-display --enable-vnc --enable-png --enable-zstd --enable-tools \
  --disable-docs --disable-werror --disable-gtk --disable-sdl --disable-spice --disable-opengl \
  --disable-xkbcommon --disable-debug-info --disable-guest-agent --disable-install-blobs --disable-curses \
  --disable-libdw --disable-libudev --disable-blkio --disable-gnutls --disable-nettle --disable-gcrypt
nice -n 19 ninja -j"${LEMU_JOBS:-2}" "${TARGETS[@]/#/qemu-system-}" qemu-img
install -d "$PREFIX/bin" "$PREFIX/share/qemu/keymaps"
install -s -m755 "${TARGETS[@]/#/qemu-system-}" qemu-img "$PREFIX/bin/"
cd ../pc-bios
install -m644 QEMU,m64B.bin hppa-firmware.img hppa-firmware64.img hppa-sti-artist.rom hppa-sti-radeon.rom \
  openbios-sparc64 openbios-sun4v openbios-sparc32 slof.bin ultra5-obp-3.31.bin vgabios-ati.bin vof.bin vof-nvram.bin "$PREFIX/share/qemu/"
install -m644 "$PATCHES/QEMU,cgsix.bin" "$PREFIX/share/qemu/" # patch 0010, compiled
install -m644 keymaps/en-us "$PREFIX/share/qemu/keymaps/" 2>/dev/null ||
  install -m644 ../build/pc-bios/keymaps/en-us "$PREFIX/share/qemu/keymaps/"
"$PREFIX/bin/qemu-system-${TARGETS[0]}" -device help | grep -q kh-ptr
