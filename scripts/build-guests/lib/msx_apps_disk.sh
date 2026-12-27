#!/bin/bash
# msx_apps_disk.sh COMPOR.dsk AACKODRAW.dsk OUT.dsk — the MSX2 station's disk: the Philips Compor disk
# with Aackodraw & Paint on it, and without AUTOEXEC.BAS, so the machine still starts at Ok.
set -euo pipefail
export MTOOLS_SKIP_CHECK=1
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp "$1" "$tmp/out.dsk"
chmod u+w "$tmp/out.dsk"
mcopy -m -i "$2" '::DRAWPAIN.*' "$tmp/"
mdel -i "$tmp/out.dsk" ::AUTOEXEC.BAS
mcopy -m -i "$tmp/out.dsk" "$tmp"/DRAWPAIN.* ::
install -m 644 "$tmp/out.dsk" "$3"
