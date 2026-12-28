#!/bin/bash
# Builds the museum's IBM 7094 for the browser: build.sh <s709-2.4.4 as unpacked> [spa/src/museum/ibm7094]
# Needs zig 0.13 (ZIG="python3 -m ziglang" after pip install ziglang==0.13.0), patch and python3.
# The source is http://www.cozx.com/dpitts/tarballs/ibm709x/s709-2.4.4.tar.gz, SHA-256
# 86d3f896b4b5cfe5f78200a89717902dfb826131c2fbdb32bbb5bddd69526096. See docs/lab/IBM7094.md.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$1" && pwd)"
OUT="$(cd "${2:-$HERE/../../spa/src/museum/ibm7094}" && pwd)"
read -ra zig <<<"${ZIG:-zig}"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
parts=(arith binloader chan7607 chan7909 console io lights negop parity posop s709 screen sense)
for part in "${parts[@]}"; do cp "$SRC/$part.c" "$T/"; done
cp -r "$SRC/include" "$T/"
cp "$HERE"/src/*.[ch] "$T/"
patch -s -d "$T" -p1 <"$HERE/src/s709-museum.patch"
cd "$T"
"${zig[@]}" cc -target wasm32-wasi -O2 -DUSE64 -DUNIX -DDARWIN -DANSICRT -D_WASI_EMULATED_SIGNAL -Iinclude -I. -Wno-everything \
  ./*.c -lwasi-emulated-signal -Wl,--export=kh_state -Wl,--export=kh_step -Wl,--export=kh_switches -Wl,-s -o s709.wasm
# The licence goes along with every copy, in a section of its own; then the emulator and the two tapes are packed.
python3 - "$HERE/LICENSE.s709" s709.wasm "$OUT/s709.gz.bin" "$SRC/ASYS1.BIN" "$OUT/tapes/asys1.gz.bin" "$SRC/ASYS8.BIN" "$OUT/tapes/asys8.gz.bin" <<'PY'
import gzip
import sys
from pathlib import Path


def leb(n: int) -> bytes:
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    return bytes([*out, n])


licence, *files = map(Path, sys.argv[1:])
body = leb(7) + b"license" + licence.read_bytes()
section = b"\0" + leb(len(body)) + body
for source, packed in zip(files[::2], files[1::2], strict=True):
    data = source.read_bytes() + (section if source.suffix == ".wasm" else b"")
    packed.write_bytes(gzip.compress(data, 9, mtime=0))
PY
ls -l "$OUT/s709.gz.bin" "$OUT/tapes"
