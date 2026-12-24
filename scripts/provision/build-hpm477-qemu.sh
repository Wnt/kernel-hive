#!/bin/bash
# build-hpm477-qemu.sh — build the hp-neptune qemu-system-arm (the HP M477
# printer model, emulator build "main25") on labhost, for station hpm477.
#
# WHY a rebuild: the emulator project's binary is built on Ubuntu 24.04 in CT950.
# On labhost (Debian 13) it does not load — libcapstone.so.4, libjpeg.so.8,
# libgtk-3.so.0 and libgdk-3.so.0 are "not found" (ldd, 2026-12-20) — and it is
# configured without seccomp, so `-sandbox on` would be refused. This builds the
# SAME source (pristine QEMU 11.1.4 tarball + the project's patch series,
# whose concatenated sha256 is pinned below) headless, with seccomp
# and the dbus display, against labhost's own libraries. Guest execution is the
# same source; only host code generation differs (the emulator project calls
# such builds "equivalent", hw-emu/qemu/binaries.json).
#
#   INPUTS (box-local, never in this repo — copied from the CT950 mirror ~/hp-emu):
#     $IN/qemu-11.1.4.tar.xz            tools/out/qemu-dl/
#     $IN/patches/*.patch               hw-emu/qemu/patches/, and 0141-0143 from hpm477/ here
#     $IN/wheel-0.45.1-py3-none-any.whl the `wheel` QEMU's offline configure wants
#   RUN ON labhost:
#     IN=/data/vms/sandbox/<s>/pkg/inputs WORK=/data/vms/sandbox/<s>/pkg/build \
#       PREFIX=/data/vms/sandbox/<s>/pkg/inst scripts/provision/build-hpm477-qemu.sh
#   Output: $PREFIX/bin/qemu-system-arm  (+ qemu-system-arm.source.json beside it)
#
# Not in this build, on purpose: capstone (disassembly for -d in_asm and the
# project's debug tooling only; Debian 13 has no libcapstone-dev installed),
# GTK/SDL/VNC/spice/opengl (the station is headless; streamhost reads the
# console over `-display dbus,p2p=on`, which needs gio only).
set -euo pipefail

IN="${IN:?IN=<dir with tarball, patches/, wheel>}"
WORK="${WORK:?WORK=<build dir>}"
PREFIX="${PREFIX:?PREFIX=<install prefix>}"
JOBS="${JOBS:-8}"
NICE_LEVEL="${NICE_LEVEL:-19}"
TARBALL_SHA256=2ec793f6eb71425797906837e05f7539df2ba580810d5bcfcbb06f2dc9b07458
WHEEL_SHA256=708e7481cc80179af0e556bbf0cc00b8444c7321e2700b8d8580231d13017248
# patches 0001-0143 (main25 0001-0136 + E3 0137-0139, delivery station-2, + E4 0140,
# delivery station-5, 2026-12-20, + 0141-0143 of this repo, scripts/provision/hpm477/); sha256 of `cat patches/*.patch` (the project's patches_sha256)
PATCHES_SHA256="${PATCHES_SHA256:-5ab383fbd86c922b6fedc2b1ebdcfaf635662a08bc95d6e922e3d314c324fd8c}"

echo "$TARBALL_SHA256  $IN/qemu-11.1.4.tar.xz" | sha256sum -c -
echo "$WHEEL_SHA256  $IN/wheel-0.45.1-py3-none-any.whl" | sha256sum -c -
got=$(cat "$IN"/patches/*.patch | sha256sum | cut -d' ' -f1)
[ "$got" = "$PATCHES_SHA256" ] || {
  echo "patch series digest $got != pinned $PATCHES_SHA256 (re-pin deliberately)" >&2
  exit 1
}

rm -rf "$WORK"
mkdir -p "$WORK/build"
tar -xJf "$IN/qemu-11.1.4.tar.xz" -C "$WORK"
SRC="$WORK/qemu-11.1.4"
for p in "$IN"/patches/*.patch; do
  patch -d "$SRC" -p1 -N -s <"$p"
done
cp "$IN/wheel-0.45.1-py3-none-any.whl" "$SRC/python/wheels/"

cd "$WORK/build"
nice -n "$NICE_LEVEL" "$SRC/configure" --python=python3 --target-list=arm-softmmu \
  --enable-plugins --disable-capstone --disable-docs --disable-werror --disable-download \
  --enable-seccomp --enable-dbus-display --disable-gtk --disable-sdl --disable-vnc \
  --disable-spice --disable-opengl --disable-tools --prefix="$PREFIX" >configure.log 2>&1 ||
  {
    tail -40 configure.log >&2
    exit 1
  }
nice -n "$NICE_LEVEL" ninja -j"$JOBS" qemu-system-arm >ninja.log 2>&1 ||
  {
    grep -n -A12 'error:' ninja.log | head -60 >&2
    exit 1
  }
./qemu-system-arm -machine help | grep -q '^hp-neptune ' || {
  echo "machine hp-neptune missing" >&2
  exit 1
}
# World-readable: the station runs it as its own unprivileged user (umask-proof).
install -d -m 0755 "$PREFIX" "$PREFIX/bin"
install -m 0755 qemu-system-arm "$PREFIX/bin/qemu-system-arm"
printf '{"qemu_version": "11.1.4", "patches": "0001-%04d", "patches_sha256": "%s", "host": "labhost (Debian 13)", "sha256": "%s"}\n' \
  "$(find -L "$IN/patches/" -maxdepth 1 -name '*.patch' | wc -l)" "$PATCHES_SHA256" \
  "$(sha256sum "$PREFIX/bin/qemu-system-arm" | cut -d' ' -f1)" >"$PREFIX/bin/qemu-system-arm.source.json"
chmod 0644 "$PREFIX/bin/qemu-system-arm.source.json"
cat "$PREFIX/bin/qemu-system-arm.source.json"
