#!/bin/bash
# build-museum-qemu.sh — build the one QEMU that all QEMU stations run: branch `museum` of
# github.com/Wnt/qemu. docs/lab/MUSEUM-QEMU.md says what is in the branch.
#
#   RUN ON labhost.
#   build-museum-qemu.sh build              -> $WORK/out/{bin,share,SHA256,BUILD-INFO}
#   build-museum-qemu.sh install <prefix>   -> a new directory, e.g. /opt/qemu-museum-1
#
# A checkpoint is tied to its binary, so `install` never writes into a directory that exists: a new
# build gets the next number, and each station moves to it on its own (AGENTS.md rule 6).
#
#   TARGETS="ppc sparc"   build some targets alone, for a quick try
#   SRC_DIR=<checkout>    build that tree in place of the pinned commit
#   JOBS=2                the server is shared with visitors: hold kh-raskas.lock, at most 2 jobs
set -euo pipefail

WORK="${WORK:-/data/vms/sandbox/museum-qemu-build}"
JOBS="${JOBS:-2}"
FORK_URL="${FORK_URL:-https://github.com/Wnt/qemu.git}"
COMMIT="${COMMIT:-0ff0e0b59e0f0dc88eea5c0d8f1cd49c8b540b9b}"
TARGETS="${TARGETS:-i386 x86_64 ppc ppc64 m68k hppa sparc sparc64 arm ia64}"
SLIRP_URL="${SLIRP_URL:-https://gitlab.freedesktop.org/slirp/libslirp.git}"
SLIRP_TAG=v4.9.9
# Sun's own OpenBoot of the Ultra 5 is not ours to publish; the stations that boot it have a copy here.
LOCAL_FIRMWARE="${LOCAL_FIRMWARE:-/data/vms/streamhost/assets/qemu-museum/firmware}"
# Source that follows the M477's own firmware (its delta-row codec); the branch builds without it too.
LOCAL_SOURCE="${LOCAL_SOURCE:-/data/vms/streamhost/assets/qemu-museum/source}"

# -ffp-contract=off: the inline PowerPC floating point needs plain host operations.
HARDEN_CFLAGS="-O2 -ffp-contract=off -fstack-protector-strong -fstack-clash-protection -fcf-protection -Wformat -Werror=format-security"
HARDEN_LDFLAGS="-Wl,-z,relro -Wl,-z,now"
FLAGS="--enable-kvm --enable-slirp --enable-dbus-display --enable-vnc --enable-png --enable-zstd
  --enable-linux-aio --enable-linux-io-uring --enable-seccomp --enable-tools --audio-drv-list=
  --disable-docs --disable-werror --disable-debug-info --disable-gtk --disable-sdl --disable-spice
  --disable-opengl --disable-xkbcommon --disable-guest-agent --disable-install-blobs --disable-curses
  --disable-libdw --disable-libudev --disable-blkio --disable-gnutls --disable-nettle --disable-gcrypt
  --disable-curl --disable-rbd --disable-libiscsi --disable-libnfs --disable-libssh
  --disable-smartcard --disable-usb-redir --disable-libusb --disable-virglrenderer --disable-capstone
  --disable-fuse --disable-rust --disable-aaruformat"

log() { printf '[museum-qemu] %s\n' "$*"; }
die() {
  log "ERROR: $*" >&2
  exit 1
}

build_slirp() {
  local src="$WORK/libslirp-src" pfx="$WORK/libslirp"
  [ -f "$pfx/lib/libslirp.a" ] && [ "$(cat "$pfx/tag" 2>/dev/null)" = "$SLIRP_TAG" ] && return 0
  log "libslirp $SLIRP_TAG (static)"
  rm -rf "$src" "$pfx"
  git clone -q --depth 1 --branch "$SLIRP_TAG" "$SLIRP_URL" "$src"
  (
    cd "$src"
    CFLAGS="$HARDEN_CFLAGS -fPIC" meson setup build --prefix="$pfx" --libdir=lib \
      --default-library=static --buildtype=plain
    nice -n 19 ninja -C build -j "$JOBS" install
  ) >"$WORK/libslirp.log" 2>&1 || die "libslirp failed; see $WORK/libslirp.log"
  echo "$SLIRP_TAG" >"$pfx/tag"
}

checkout() { # -> $SRC
  if [ -n "${SRC_DIR:-}" ]; then
    SRC="$SRC_DIR"
    return
  fi
  SRC="$WORK/src"
  [ -d "$SRC/.git" ] || git init -q "$SRC"
  git -C "$SRC" fetch -q --depth 1 "$FORK_URL" "$COMMIT"
  git -C "$SRC" checkout -q --force FETCH_HEAD
}

build() {
  local list bins out="$WORK/out" t
  mkdir -p "$WORK"
  build_slirp
  checkout
  read -ra list <<<"$TARGETS"
  bins=("${list[@]/#/qemu-system-}")
  mkdir -p "$SRC/build"
  [ ! -d "$LOCAL_SOURCE" ] || cp -r "$LOCAL_SOURCE/." "$SRC/"
  log "configure"
  (
    cd "$SRC/build"
    export CCACHE_BASEDIR="$SRC" CCACHE_NOHASHDIR=1
    if [ ! -f build.ninja ]; then
      # shellcheck disable=SC2086 # FLAGS is a list of switches
      PKG_CONFIG_PATH="$WORK/libslirp/lib/pkgconfig" CFLAGS="$HARDEN_CFLAGS" LDFLAGS="$HARDEN_LDFLAGS" \
        ../configure --cc="ccache gcc" --prefix=/opt/qemu-museum \
        --target-list="$(printf '%s-softmmu,' "${list[@]}" | sed 's/,$//')" \
        $FLAGS >"$WORK/configure.log" 2>&1 || exit 1
    fi
    log "build ${list[*]} (-j$JOBS)"
    nice -n 19 ninja -k "${KEEP_GOING:-1}" -j "$JOBS" "${bins[@]}" qemu-img >"$WORK/ninja.log" 2>&1
  ) || die "failed; see $WORK/configure.log and $WORK/ninja.log"
  rm -rf "$out"
  mkdir -p "$out/bin" "$out/share/qemu"
  for t in "${bins[@]}" qemu-img; do install -m 0755 -s "$SRC/build/$t" "$out/bin/$t"; done
  find "$SRC/pc-bios" -maxdepth 1 -type f ! -name '*.bz2' ! -name meson.build ! -name 'hexagon*' \
    -exec cp -t "$out/share/qemu" {} +
  cp -a "$SRC/pc-bios/keymaps" "$out/share/qemu/"
  [ ! -d "$LOCAL_FIRMWARE" ] || cp -a "$LOCAL_FIRMWARE/." "$out/share/qemu/"
  for t in "${bins[@]}"; do verify "$out/bin/$t"; done
  (cd "$out" && sha256sum bin/*) | tee "$out/SHA256"
  {
    echo "source  $(git -C "$SRC" rev-parse HEAD 2>/dev/null || echo "$SRC")"
    echo "slirp   $SLIRP_TAG"
    echo "cflags  $HARDEN_CFLAGS"
    echo "gcc     $(gcc -dumpfullversion)"
  } >"$out/BUILD-INFO"
}

verify() {
  local text
  text="$(strings "$1")"
  grep -q SH_DBUS_UPDATE_MS <<<"$text" || die "no fast-poll knob in $1"
  ! ldd "$1" | grep -q libslirp || die "$1 loads the system libslirp"
  ! ldd "$1" | grep -q 'not found' || die "$1 has unresolved libraries"
  readelf -dW "$1" | grep -qE 'BIND_NOW|Flags:.*NOW' || die "$1 is not full RELRO"
  "$1" --version | head -1
}

install_build() {
  local dst="$1"
  [ ! -e "$dst" ] || die "$dst exists; checkpoints may depend on it. Take the next number."
  [ -f "$WORK/out/SHA256" ] || die "nothing built in $WORK/out"
  (cd "$WORK/out" && sha256sum --quiet -c SHA256)
  cp -a "$WORK/out" "$dst.new"
  mv "$dst.new" "$dst"
  log "installed $dst"
}

case "${1:-}" in
  build) build ;;
  install)
    [ $# -eq 2 ] || die "usage: $0 install <prefix>"
    install_build "$2"
    ;;
  *)
    sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
