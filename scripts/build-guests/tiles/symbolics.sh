#!/bin/bash
# Symbolics XL1200: puts the emulator, the boot ROM, the Genera disk and the checkpoint in place and checks them.
# The disk was made by hand with the files in symbolics-genera/; docs/guests/symbolics.md has the steps. Build the
# emulator with emulators/build-xl1200-emu.sh. Nothing here may go into the repo.
#
# usage: symbolics.sh [--from DIR]   DIR has bin/, media/ and state/. Without it the assets are only checked.
set -euo pipefail
DEST="${XL1200_ASSETS:-/data/vms/streamhost/assets/symbolics}"
SUMS="
rom.dump b4407feda1d6842d561e11a5e9e568bd30ff771fe044e78688a7a1d7f385bc84
fep8.raw 7615a549a9339bccaa0fe7313eca723b5b98d616b7c9becc8c7113d9aca2f28a
genera.vhd 4a8e7f4c0ab5fcdb1fd8c870db4abb57154111ee94798020f2fbbcd74c82d59e"

if [ "${1:-}" = --from ]; then
  FROM="${2:?--from needs a directory}"
  install -d -m 0755 "$DEST/bin" "$DEST/media" "$DEST/state"
  install -m 0755 "$FROM/bin/ivory-xl1200" "$FROM/bin/libivory_core.so" "$DEST/bin/"
  install -m 0444 "$FROM/media/rom.dump" "$FROM/media/fep8.raw" "$FROM/media/xl.nvram" "$DEST/media/"
  if [ ! -f "$DEST/media/genera.vhd" ]; then
    cp --sparse=always "$FROM/media/genera.vhd" "$DEST/media/genera.vhd.part"
    chmod 0444 "$DEST/media/genera.vhd.part"
    mv "$DEST/media/genera.vhd.part" "$DEST/media/genera.vhd"
  fi
  install -m 0444 "$FROM/state/golden.snap" "$DEST/state/golden.snap.new"
  mv "$DEST/state/golden.snap.new" "$DEST/state/golden.snap"
fi
while read -r name sum; do
  [ -n "$name" ] || continue
  printf '%s  %s\n' "$sum" "$DEST/media/$name" | sha256sum --check
done <<<"$SUMS"
[ -x "$DEST/bin/ivory-xl1200" ] && [ -f "$DEST/state/golden.snap" ]
echo "[build:symbolics] done: $DEST"
