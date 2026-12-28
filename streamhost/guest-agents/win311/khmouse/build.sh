#!/usr/bin/env bash
# build.sh <output.drv> — build the Windows 3.1x absolute mouse driver (Open Watcom 1.9).
set -euo pipefail
out="$(readlink -f "$(dirname "${1:?output file}")")/$(basename "$1")"
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export WATCOM="${WATCOM:-/opt/watcom}"
export PATH="$WATCOM/binl:$PATH"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp "$src/khmouse.asm" "$src/khmouse.lnk" "$work/"
cd "$work"
wasm -q -bt=windows -fo=khmouse.obj khmouse.asm
wlink option quiet @khmouse.lnk
cp khmouse.drv "$out"
