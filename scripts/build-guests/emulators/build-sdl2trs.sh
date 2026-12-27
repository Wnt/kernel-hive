#!/bin/bash
# sdl2trs for the TRS-80 Model III station: pinned source, our patch, no debugger, no readline.
# Needs gcc, cmake and libsdl2-dev of the release the station runs on (Debian 13). Touches no live file.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="${SDL2TRS_BUILD:?a scratch directory}"
DEST="${SDL2TRS_DEST:?where bin/sdl2trs goes}"
PIN=dc27c824c8854be2eaae562ca889d07de349c6a1
SRC="$BUILD/sdl2trs"
PATCH="$ROOT/streamhost/sdl2trs-patches/0001-kiosk-native-outputs.patch"
mkdir -p "$BUILD" "$DEST/bin"
[ -d "$SRC/.git" ] || git clone --branch sdl2 https://gitlab.com/jengun/sdltrs.git "$SRC"
git -C "$SRC" checkout -q --detach "$PIN"
if git -C "$SRC" apply --check "$PATCH" 2>/dev/null; then
  git -C "$SRC" apply "$PATCH"
else
  git -C "$SRC" apply --reverse --check "$PATCH"
fi
cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DZBX=OFF -DREADLINE=OFF
cmake --build "$SRC/build" -j"${JOBS:-2}"
strip -o "$DEST/bin/sdl2trs.new" "$SRC/build/sdl2trs"
mv "$DEST/bin/sdl2trs.new" "$DEST/bin/sdl2trs"
cp "$SRC/LICENSE" "$DEST/LICENSE.sdl2trs"
sha256sum "$DEST/bin/sdl2trs"
