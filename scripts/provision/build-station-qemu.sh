#!/bin/bash
# build-station-qemu.sh — build one of the QEMU binaries the stations run, from
# pinned sources, into a staging directory; `install` puts it in place.
#
#   RUN ON labhost.
#   build-station-qemu.sh list
#   build-station-qemu.sh build <name>      -> $WORK/out/<name>/{bin,share}
#   build-station-qemu.sh install <name>    -> /opt/qemu-<name>, old binary kept
#
# WHAT THE BUILDS ARE
#   station   the Proxmox package's source (same commit, same quilt series, same
#             configure switches) plus our patches, installed beside the package
#             in /opt/qemu-station with its own copy of the package's firmware.
#             The package itself serves other projects' VMs and is not touched;
#             a package upgrade no longer reaches the museum's checkpoints.
#   the rest  the kernel-hive fork at the commit each binary was first built
#             from, plus the numbered patches of streamhost/qemu-patches.
#
# Every build carries 0019 and 0020 (VGA) and links libslirp statically at the
# pinned version below, so a binary is one file: rolling back is moving the old
# file back. libslirp's vmstate version is 4 in both 4.8.0 and the pin.
#
# A checkpoint is tied to binary + device set, so prove one restore per binary on
# a clone before `install` (AGENTS.md rule 6).
set -euo pipefail

WORK="${WORK:-/data/vms/sandbox/station-qemu-build}"
JOBS="${JOBS:-2}"
NICE_LEVEL="${NICE_LEVEL:-19}"
OPT="${OPT:-/opt}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCHES="$(cd "$HERE/../../streamhost/qemu-patches" && pwd)"

FORK_URL="${FORK_URL:-https://github.com/Wnt/qemu.git}"
PVE_URL="${PVE_URL:-https://git.proxmox.com/git/pve-qemu.git}"
PVE_COMMIT=f17b668feb67097891a5f7012a99bcc1687c2584 # 11.0.2-1
PVE_VERSION=11.0.2-1
PVE_FIRMWARE="${PVE_FIRMWARE:-/usr/share/kvm}"
SLIRP_URL="${SLIRP_URL:-https://gitlab.freedesktop.org/slirp/libslirp.git}"
SLIRP_TAG=v4.9.9

SCREAMER_OPENBIOS="${SCREAMER_OPENBIOS:-https://raw.githubusercontent.com/mcayland/qemu/a3a5fd7967/pc-bios/openbios-ppc}"
SCREAMER_OPENBIOS_SHA256=51e6d5e98985db5c7523dfea817cbacc2cdc883e6fc20e39567ba5ab101cda98

HARDEN_CFLAGS="-O2 -fstack-protector-strong -fstack-clash-protection -fcf-protection -Wformat -Werror=format-security"
HARDEN_LDFLAGS="-Wl,-z,relro -Wl,-z,now"

FORK_FLAGS="--enable-slirp --enable-dbus-display --disable-docs --disable-werror --disable-tools"
SMALL_FLAGS="$FORK_FLAGS --disable-gtk --disable-sdl --disable-vnc --disable-spice --disable-opengl --disable-xkbcommon"

NAMES="station rhapsody beos oberon os213 cirrusfix cirrusfix2 ppc-fast g4cube-24 ppc-s3 m68k hppa sparc"
SOURCE="" COMMIT="" TARGET="" EXTRA="" FLAGS=""
recipe() {
  case "$1" in
    station) SOURCE=pve TARGET=x86_64 EXTRA="0001 0002 0003 0025" ;;
    rhapsody) SOURCE=fork COMMIT=c5449c80f228befd48de08df7dc7ea598730d2fb TARGET=i386 EXTRA="0006" FLAGS="$SMALL_FLAGS --enable-kvm" ;;
    beos) SOURCE=fork COMMIT=c5449c80f228befd48de08df7dc7ea598730d2fb TARGET=x86_64 EXTRA="0025" FLAGS="$FORK_FLAGS --disable-opengl" ;;
    oberon) SOURCE=fork COMMIT=72825889f8b1aaafecf2f1e4bb30188776cf031a TARGET=x86_64 EXTRA="0021" FLAGS="$FORK_FLAGS --disable-opengl" ;;
    os213) SOURCE=fork COMMIT=72825889f8b1aaafecf2f1e4bb30188776cf031a TARGET=x86_64 FLAGS="$SMALL_FLAGS" ;;
    # The package's source once more; nt4's ISA Cirrus checkpoint needs 0005, nt351's must not have it.
    cirrusfix) SOURCE=pve TARGET=x86_64 EXTRA="0001 0002 0003 0004" ;;
    # nt4's checkpoint was captured by the 32-bit target, whose CPU state differs.
    cirrusfix2) SOURCE=pve TARGET=i386 EXTRA="0001 0002 0003 0004 0005" ;;
    ppc-fast) SOURCE=fork COMMIT=67f7e8b1e9f1b036cffaf50e3fc15271c21972dd TARGET=ppc EXTRA="0013 0015 0016 0017 0018 0024" FLAGS="$SMALL_FLAGS" ;;
    # The Cube's own directory: xserve stays on /opt/qemu-g4cube (tiles/g4cube.sh, without 0024). The fork has an older 0007, see prepare_source.
    g4cube-24) SOURCE=fork COMMIT=67f7e8b1e9f1b036cffaf50e3fc15271c21972dd TARGET=ppc EXTRA="0013 0015 0016 0017 0018 0021 0022 0023 0024" FLAGS="$SMALL_FLAGS --enable-png" ;;
    ppc-s3) SOURCE=fork COMMIT=00e0220301b08042c385959c5f3e07fff885cbe4 TARGET=ppc FLAGS="$FORK_FLAGS --disable-opengl" ;;
    m68k) SOURCE=fork COMMIT=72825889f8b1aaafecf2f1e4bb30188776cf031a TARGET=m68k EXTRA="0013 0014" FLAGS="$SMALL_FLAGS" ;;
    hppa) SOURCE=fork COMMIT=1686b93f5ee23030198f4d7ed343b295deda15f4 TARGET=hppa FLAGS="$SMALL_FLAGS" ;;
    sparc) SOURCE=fork COMMIT=c5449c80f228befd48de08df7dc7ea598730d2fb TARGET=sparc FLAGS="$SMALL_FLAGS" ;;
    *) die "unknown build '$1' (know: $NAMES)" ;;
  esac
  EXTRA="$EXTRA 0019 0020"
}

log() { printf '[station-qemu] %s\n' "$*"; }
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
    nice -n "$NICE_LEVEL" ninja -C build -j "$JOBS" install
  ) >"$WORK/libslirp.log" 2>&1 || die "libslirp failed; see $WORK/libslirp.log"
  echo "$SLIRP_TAG" >"$pfx/tag"
}

fetch_commit() { # <url> <commit> <dir>
  git init -q "$3"
  git -C "$3" fetch -q --depth 1 "$1" "$2"
  git -C "$3" checkout -q FETCH_HEAD
}

prepare_source() { # <name> <src>
  local name="$1" src="$2" n p
  rm -rf "$src"
  if [ "$SOURCE" = pve ]; then
    local pkg="$WORK/pve-qemu"
    if [ ! -f "$pkg/qemu/configure" ]; then
      rm -rf "$pkg"
      git clone -q "$PVE_URL" "$pkg"
      git -C "$pkg" checkout -q "$PVE_COMMIT"
      git -C "$pkg" submodule --quiet update --init --depth 1 qemu
    fi
    cp -a "$pkg/qemu" "$src"
    rm -rf "$src/.git"
    (cd "$src" && while read -r p; do
      case "$p" in '' | '#'*) continue ;; esac
      patch -s -p1 --no-backup-if-mismatch <"$pkg/debian/patches/$p"
    done <"$pkg/debian/patches/series") || die "the package's own patch series does not apply"
  else
    fetch_commit "$FORK_URL" "$COMMIT" "$src"
    rm -rf "$src/.git"
  fi
  if [ "$name" = g4cube-24 ]; then
    # The maintained 0007 (layout=point16be), and the OpenBIOS that announces the sound chip of 0022.
    rm "$src/hw/misc/kh-ramabs.c"
    (cd "$src" && git apply --include='hw/misc/kh-ramabs.c' "$PATCHES"/0007-*.patch) || die "0007 does not apply"
    curl -fsSL "$SCREAMER_OPENBIOS" -o "$src/pc-bios/openbios-ppc"
    echo "$SCREAMER_OPENBIOS_SHA256  $src/pc-bios/openbios-ppc" | sha256sum -c --quiet || die "unexpected OpenBIOS"
  fi
  for n in $EXTRA; do
    p="$(ls "$PATCHES/$n"-*.patch)"
    log "$name: apply $(basename "$p")"
    (cd "$src" && patch -s -p1 -F0 --no-backup-if-mismatch <"$p") || die "$(basename "$p") does not apply"
  done
  grep -q last_text_width "$src/hw/display/vga_int.h" || die "0020 is missing from the source"
  (cd "$src" && meson subprojects download keycodemapdb berkeley-softfloat-3 berkeley-testfloat-3) \
    >"$WORK/$name-subprojects.log" 2>&1 || die "meson subprojects failed"
}

build() {
  local name="$1" src out bin prefix
  recipe "$name"
  src="$WORK/src-$name" out="$WORK/out/$name" bin="qemu-system-$TARGET"
  mkdir -p "$WORK"
  build_slirp
  prepare_source "$name" "$src"
  if [ "$SOURCE" = pve ]; then
    # debian/rules' own switches; only the prefix, the docs and the second
    # target differ.
    FLAGS="--sysconfdir=/etc --localstatedir=/var --with-suffix=kvm --audio-drv-list=alsa"
    FLAGS="$FLAGS --with-pkgversion=pve-qemu-kvm_$PVE_VERSION+kh1 --disable-docs"
    FLAGS="$FLAGS $(sed -n '/\.\/configure/,/^$/p' "$WORK/pve-qemu/debian/rules" |
      grep -oE -- '--(en|dis)able-[a-z0-9-]+' | grep -vE 'enable-docs|disable-download' | tr '\n' ' ')"
  fi
  # One prefix per source, so that ccache shares objects between the builds. QEMU
  # finds its firmware relative to the binary, wherever that is installed.
  prefix="$OPT/qemu-fork"
  [ "$SOURCE" != pve ] || prefix="$OPT/qemu-station"
  mkdir -p "$src/build"
  log "$name: configure + build (-j$JOBS, nice $NICE_LEVEL)"
  (
    cd "$src/build"
    export CCACHE_BASEDIR="$src" CCACHE_NOHASHDIR=1
    # shellcheck disable=SC2086 # FLAGS is a list of switches
    PKG_CONFIG_PATH="$WORK/libslirp/lib/pkgconfig" CFLAGS="$HARDEN_CFLAGS" LDFLAGS="$HARDEN_LDFLAGS" \
      ../configure --cc="ccache gcc" --prefix="$prefix" --target-list="$TARGET-softmmu" \
      --disable-debug-info $FLAGS >"$WORK/$name-configure.log" 2>&1 || exit 1
    nice -n "$NICE_LEVEL" ninja -j "$JOBS" "$bin" >"$WORK/$name-ninja.log" 2>&1
  ) || die "$name failed; see $WORK/$name-configure.log and $WORK/$name-ninja.log"
  rm -rf "$out"
  mkdir -p "$out/bin" "$out/share"
  install -m 0755 -s "$src/build/$bin" "$out/bin/$bin"
  if [ "$SOURCE" = pve ]; then
    cp -a "$PVE_FIRMWARE" "$out/share/kvm"
    [ "$TARGET" = i386 ] || ln -s "$bin" "$out/bin/qemu-system-i386"
  else
    mkdir -p "$out/share/qemu"
    find "$src/pc-bios" -maxdepth 1 -type f ! -name '*.bz2' ! -name meson.build -exec cp -t "$out/share/qemu" {} +
    cp -a "$src/pc-bios/keymaps" "$out/share/qemu/"
  fi
  verify "$out/bin/$bin"
  (cd "$out" && sha256sum "bin/$bin") | tee "$out/SHA256"
}

verify() {
  local text
  text="$(strings "$1")"
  grep -q SH_DBUS_UPDATE_MS <<<"$text" || die "no fast-poll knob in $1"
  ldd "$1" | grep -q libslirp && die "$1 still loads the system libslirp"
  ldd "$1" | grep -q 'not found' && die "$1 has unresolved libraries"
  readelf -dW "$1" | grep -q BIND_NOW || readelf -dW "$1" | grep -q 'Flags:.*NOW' || die "$1 is not full RELRO"
  "$1" --version | head -1
}

install_build() {
  local name="$1" out dst bin
  recipe "$name"
  out="$WORK/out/$name" dst="$OPT/qemu-$name" bin="qemu-system-$TARGET"
  verify "$out/bin/$bin"
  mkdir -p "$dst/bin"
  # Running guests keep the file they started from; a rename never touches it.
  [ ! -e "$dst/bin/$bin" ] || cp -a "$dst/bin/$bin" "$dst/bin/$bin.pre-$STAMP"
  install -m 0755 "$out/bin/$bin" "$dst/bin/$bin.new"
  mv "$dst/bin/$bin.new" "$dst/bin/$bin"
  # Firmware is part of what a checkpoint was captured with: never replace it.
  [ -d "$dst/share" ] || cp -a "$out/share" "$dst/share"
  [ "$SOURCE:$TARGET" != pve:x86_64 ] || ln -sfn "$bin" "$dst/bin/qemu-system-i386"
  log "installed $dst/bin/$bin; previous file: $bin.pre-$STAMP (if there was one)"
}

case "${1:-}" in
  list) tr ' ' '\n' <<<"$NAMES" ;;
  build | install)
    [ $# -eq 2 ] || die "usage: $0 $1 <name>"
    if [ "$1" = build ]; then build "$2"; else install_build "$2"; fi
    ;;
  *)
    sed -n '2,26p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
