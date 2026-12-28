#!/bin/bash
# xl1200-emu for the Symbolics station: pinned source and our patch, for x86-64 Linux.
# Runs where the compiler is: Debian 13 with make, pkg-config and libsdl3-dev, and gcc of the target. On another
# architecture set XL1200_CROSS=x86_64-linux-gnu- and have libsdl3-dev:amd64. Touches no live file.
# The binary needs glibc 2.38 and libsdl3-0. The checkpoint does not name the binary: one made on arm64 loads here.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="${XL1200_BUILD:?a scratch directory}"
DEST="${XL1200_DEST:?where bin/ goes}"
CROSS="${XL1200_CROSS:-}"
PIN=4881fe1
SRC="$BUILD/xl1200-emu"
PATCH="$ROOT/streamhost/xl1200-emu-patches/0001-kh-station-plane.patch"
mkdir -p "$BUILD" "$DEST/bin"
[ -d "$SRC/.git" ] || git clone https://github.com/unya/xl1200-emu.git "$SRC"
git -C "$SRC" checkout -q --detach "$PIN"
if git -C "$SRC" apply --check "$PATCH" 2>/dev/null; then
  git -C "$SRC" apply "$PATCH"
else
  git -C "$SRC" apply --reverse --check "$PATCH"
fi
if [ -n "$CROSS" ]; then
  export PKG_CONFIG_LIBDIR="/usr/lib/${CROSS%-}/pkgconfig:/usr/share/pkgconfig"
fi
make -C "$SRC/emu" -j"${JOBS:-2}" USE_NIX=0 CC="${CROSS}gcc" PKG_CONFIG="${CROSS}pkg-config" \
  build/ivory-xl1200 build/libivory_core.so
for f in ivory-xl1200 libivory_core.so; do
  "${CROSS}strip" -g -o "$DEST/bin/$f.new" "$SRC/emu/build/$f"
  mv "$DEST/bin/$f.new" "$DEST/bin/$f"
done
sha256sum "$DEST"/bin/*
