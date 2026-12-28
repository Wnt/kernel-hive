#!/bin/bash
# 86Box for the PS/2 Model 80 station: pinned source and our patch, which adds a front end without a window.
# Needs gcc, cmake, ninja and the dev packages of SDL2, freetype, libpng, libslirp and libsndfile, of the release
# the station runs on or an older one (the shipped binary is from Debian 12). Touches no live file.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="${BOX86_BUILD:?a scratch directory}"
DEST="${BOX86_DEST:?where bin/86Box goes}"
TAG=v6.0
SRC="$BUILD/86Box"
PATCH="$ROOT/streamhost/86box-patches/0001-kiosk-native-outputs.patch"
mkdir -p "$BUILD" "$DEST/bin"
[ -d "$SRC/.git" ] || git clone --depth 1 --branch "$TAG" https://github.com/86Box/86Box.git "$SRC"
if git -C "$SRC" apply --check "$PATCH" 2>/dev/null; then
  git -C "$SRC" apply "$PATCH"
else
  git -C "$SRC" apply --reverse --check "$PATCH"
fi
cmake -S "$SRC" -B "$SRC/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DKIOSK=ON -DNEW_DYNAREC=ON \
  -DOPENAL=OFF -DQT=OFF -DRTMIDI=OFF -DFLUIDSYNTH=OFF -DMUNT=OFF -DSOUNDCANVAS=OFF -DDISCORD=OFF -DVNC=OFF
cmake --build "$SRC/build" -j"${JOBS:-2}"
strip -o "$DEST/bin/86Box.new" "$(find "$SRC/build" -name 86Box -type f | head -1)"
mv "$DEST/bin/86Box.new" "$DEST/bin/86Box"
cp "$SRC/COPYING" "$DEST/LICENSE.86Box"
sha256sum "$DEST/bin/86Box"
