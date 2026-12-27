#!/bin/bash
# =============================================================================
# build-lisaem.sh — the lisa station's LisaEm, built from pinned source with the
# patches in emulators/lisaem/. Run on CT950 (it has the GTK 3 headers; the
# result runs on labhost with the GTK closure tiles/lisa.sh bundles).
#
# WHY NOT THE UPSTREAM APPIMAGE. LisaEm paces the 68000 against a host
# stopwatch and replays every millisecond it missed. The daemon SIGSTOPs an idle
# station, so after an hour's pause the emulator ran flat out for many minutes,
# and GTK delivered no pointer motion and painted no frame until it had caught
# up: a visitor saw an arrow that did not follow (2026-12-26).
#
# usage: build-lisaem.sh <output binary>        env: LISAEM_BUILD, JOBS
# wxWidgets is linked statically (upstream's recommendation); both compiles go
# through ccache.
# =============================================================================
set -euo pipefail
OUT="${1:?usage: build-lisaem.sh <output binary>}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD="${LISAEM_BUILD:-/data/vms/sandbox/lisa/build}"
JOBS="${JOBS:-2}" # the box also wakes stations for visitors; its load guard counts this build
WX_TAG=v3.2.8
WX_PIN=8aef5f40b93958719771331ca03866b7b6fff6bf
LISAEM_TAG=2.0.0
LISAEM_PIN=e3a300c5f0f33b368f6e19b69cef7580009f04dd

log() { printf '[build-lisaem] %s\n' "$*" >&2; }
checkout() { # url tag pin dir [clone args]
  local url="$1" tag="$2" pin="$3" dir="$4"
  shift 4
  [ -d "$dir/.git" ] || git clone -q --depth 1 --branch "$tag" "$@" "$url" "$dir"
  [ "$(git -C "$dir" rev-parse HEAD)" = "$pin" ] || {
    log "$dir is not at $pin"
    exit 1
  }
}

mkdir -p "$BUILD"
checkout https://github.com/wxWidgets/wxWidgets.git "$WX_TAG" "$WX_PIN" "$BUILD/wx" \
  --recurse-submodules --shallow-submodules
checkout https://github.com/arcanebyte/lisaem.git "$LISAEM_TAG" "$LISAEM_PIN" "$BUILD/lisaem"

if [ ! -x "$BUILD/wxinst/bin/wx-config" ]; then
  log "wxWidgets $WX_TAG (static, GTK 3)"
  mkdir -p "$BUILD/wx/b"
  (
    cd "$BUILD/wx/b"
    export CC="ccache gcc" CXX="ccache g++" CFLAGS="-O2 -fPIC" CXXFLAGS="-O2 -fPIC"
    nice -n 19 ../configure --with-gtk=3 --enable-unicode --disable-debug --disable-shared \
      --without-expat --disable-richtext --disable-webview --disable-mediactrl \
      --with-libpng=builtin --with-libjpeg=sys --with-libtiff=no --without-libnotify \
      --without-gtkprint --disable-tests --prefix="$BUILD/wxinst"
    nice -n 19 make -j"$JOBS"
    nice -n 19 make install
  ) >"$BUILD/wx.log" 2>&1 || {
    tail -20 "$BUILD/wx.log" >&2
    exit 1
  }
fi

git -C "$BUILD/lisaem" checkout -q -- src
for p in "$HERE"/lisaem/*.patch; do
  log "patch $(basename "$p")"
  git -C "$BUILD/lisaem" apply "$p"
done

log "LisaEm $LISAEM_TAG"
(
  cd "$BUILD/lisaem"
  # ccache's masquerade directory: build.sh wants a plain compiler name.
  export PATH="$BUILD/wxinst/bin:/usr/lib/ccache:$PATH" VER="$LISAEM_TAG" RELEASEDATE=2026.01.25
  nice -n 19 ./build.sh clean build --without-debug --no-upx
) >"$BUILD/lisaem.log" 2>&1 || {
  tail -20 "$BUILD/lisaem.log" >&2
  exit 1
}
BIN="$(find "$BUILD/lisaem/bin" -maxdepth 1 -type f -name 'lisaem*' -perm -u+x | head -1)"
[ -n "$BIN" ] || {
  log "no binary under $BUILD/lisaem/bin — see $BUILD/lisaem.log"
  exit 1
}
# Replace by rename: a running station keeps its old inode.
install -m 755 "$BIN" "$OUT.new"
mv "$OUT.new" "$OUT"
sha256sum "$OUT"
