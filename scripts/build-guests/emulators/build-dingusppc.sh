#!/bin/bash
# DingusPPC for the Power Macintosh G3 All-in-One station: pinned source and our patch.
# Needs g++ 14, cmake, ninja and libsdl2-dev of the release the station runs on (Debian 13). Touches no live file.
#
# The interpreter gains a lot from a measured profile, so this is a build in two rounds:
#   build-dingusppc.sh gen     makes $DINGUSPPC_BUILD/p/bin/dingusppc that counts what it does; start the machine
#                              with it (the environment of stations/g3aio/x11-runtime.sh), use some programs,
#                              then `kill -INT` it: starting again writes the counts to $DINGUSPPC_BUILD/prof
#   build-dingusppc.sh use     the same source with that profile, into $DINGUSPPC_DEST/bin
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="${DINGUSPPC_BUILD:?a scratch directory}"
PIN=82aa59be4a51fd1c891925433d8afe2f6477fb49
SRC="$BUILD/dingusppc"
PATCH="$ROOT/streamhost/dingusppc-patches/0001-kernel-hive-kiosk.patch"
mkdir -p "$BUILD"
[ -d "$SRC/.git" ] || git clone --recurse-submodules https://github.com/dingusdev/dingusppc.git "$SRC"
if [ "$(git -C "$SRC" rev-parse HEAD)" != "$PIN" ]; then
  git -C "$SRC" checkout -q --detach "$PIN"
  git -C "$SRC" submodule update --init --recursive
fi
if git -C "$SRC" apply --check "$PATCH" 2>/dev/null; then
  git -C "$SRC" apply "$PATCH"
else
  git -C "$SRC" apply --reverse --check "$PATCH"
fi
common=(-G Ninja -S "$SRC" -B "$BUILD/p" -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5)
rm -rf "$BUILD/p" # both rounds build in one place: the profile goes by the name of the object
case "${1:-}" in
  gen)
    rm -rf "$BUILD/prof"
    cmake "${common[@]}" \
      "-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG -fsigned-char -fprofile-generate -fprofile-dir=$BUILD/prof"
    cmake --build "$BUILD/p" -j"${JOBS:-2}"
    ;;
  use)
    DEST="${DINGUSPPC_DEST:?where bin/dingusppc goes}"
    cmake "${common[@]}" -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON -DCMAKE_POLICY_DEFAULT_CMP0069=NEW \
      "-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG -march=x86-64-v3 -fno-semantic-interposition -fprofile-use=$BUILD/prof -fprofile-partial-training -Wno-coverage-mismatch -Wno-missing-profile"
    cmake --build "$BUILD/p" -j"${JOBS:-2}"
    mkdir -p "$DEST/bin"
    strip -o "$DEST/bin/dingusppc.new" "$BUILD/p/bin/dingusppc"
    mv "$DEST/bin/dingusppc.new" "$DEST/bin/dingusppc"
    cp "$SRC/LICENSE" "$DEST/LICENSE.dingusppc"
    sha256sum "$DEST/bin/dingusppc"
    ;;
  *)
    echo "usage: $0 gen|use" >&2
    exit 2
    ;;
esac
