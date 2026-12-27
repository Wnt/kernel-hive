#!/usr/bin/env bash
# build-hatari-mt32.sh — Hatari with a Roland MT-32 on its MIDI port, for the
# `atarist` kiosk (docs/guests/atarist.md). Hatari and Munt's libmt32emu at fixed
# versions, the synth linked in, so the kiosk needs one new file.
#
# Build it on Debian 13, as the kiosk is (labhost is). Needs cmake, g++ and
# libsdl2-dev, zlib1g-dev, libpng-dev, libudev-dev. No ROM is involved.
#
# Usage: build-hatari-mt32.sh <work-dir>     -> <work-dir>/hatari-mt32
set -euo pipefail

work="${1:?usage: build-hatari-mt32.sh <work-dir>}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/hatari-mt32"

HATARI=hatari-2.5.0
HATARI_URL="https://framagit.org/hatari/releases/-/raw/main/v2.5/$HATARI.tar.bz2"
HATARI_SHA=d76c22fc3de69fb1bb4af3e8ba500b7e40f5a2a45d07783f24cb7101e53c3457
MUNT=munt-libmt32emu_2_7_2
MUNT_URL="https://github.com/munt/munt/archive/refs/tags/libmt32emu_2_7_2.tar.gz"
MUNT_SHA=3b0beff64e83d2b4879baba2326eed1300edc9663b3dc52621fc74d196ca9a80

fetch() { # url file sha256
  if [ ! -f "$work/$2" ]; then
    curl -fsSL --retry 3 "$1" -o "$work/$2.part"
    mv "$work/$2.part" "$work/$2"
  fi
  printf '%s  %s\n' "$3" "$work/$2" | sha256sum -c - >/dev/null || {
    echo "build-hatari-mt32: $work/$2 is not the file this script was made for" >&2
    exit 1
  }
}

mkdir -p "$work"
work="$(cd "$work" && pwd)"
fetch "$HATARI_URL" "$HATARI.tar.bz2" "$HATARI_SHA"
fetch "$MUNT_URL" "$MUNT.tar.gz" "$MUNT_SHA"
rm -rf "${work:?}/$HATARI" "${work:?}/$MUNT" "${work:?}/inst"
tar -C "$work" -xf "$work/$HATARI.tar.bz2"
tar -C "$work" -xf "$work/$MUNT.tar.gz"
for change in "$here"/*.patch; do patch -d "$work/$HATARI" -p1 <"$change"; done
cp "$here/mt32.c" "$work/$HATARI/src/mt32.c"
cp "$here/mt32.h" "$work/$HATARI/src/includes/mt32.h"

launcher=()
if command -v ccache >/dev/null; then
  launcher=(-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache)
fi
jobs="${JOBS:-$(nproc)}"
cmake -S "$work/$MUNT/mt32emu" -B "$work/$MUNT/build" -DCMAKE_BUILD_TYPE=Release \
  -Dlibmt32emu_SHARED=OFF -DCMAKE_INSTALL_PREFIX="$work/inst" "${launcher[@]}"
cmake --build "$work/$MUNT/build" -j "$jobs"
cmake --install "$work/$MUNT/build"
cmake -S "$work/$HATARI" -B "$work/$HATARI/build" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$work/inst" -DCMAKE_DISABLE_FIND_PACKAGE_PortMidi=ON "${launcher[@]}"
cmake --build "$work/$HATARI/build" -j "$jobs" --target hatari
strip -o "$work/hatari-mt32" "$work/$HATARI/build/src/hatari"
sha256sum "$work/hatari-mt32"
