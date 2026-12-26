#!/bin/bash
# TRS-80 Model III: fetches the ROM and the software, checks them, and makes the station's two diskettes by
# typing at the machine (assets/trs80m3/build-disks.sh, five minutes). Build the emulator first with
# emulators/build-sdl2trs.sh. Nothing fetched or made here goes into the repo.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
STAGING="${TRS80_STAGING:?a scratch directory}"
DEST="${TRS80_ASSETS:?where bin/ and media/ go}"
SDL2TRS_SRC="${SDL2TRS_SRC:?the source tree of build-sdl2trs.sh, for its utility.dsk}"
mkdir -p "$STAGING/zip" "$STAGING/sources/imp" "$DEST/media"
fetch() { # <name> <url> <sha256>
  [ -s "$STAGING/zip/$1" ] || curl -fsSL -o "$STAGING/zip/$1" "$2"
  printf '%s  %s\n' "$3" "$STAGING/zip/$1" | sha256sum --check --status
}
MANN=https://www.tim-mann.org/trs80
fetch model3.rom https://raw.githubusercontent.com/lkesteloot/trs80/master/packages/trs80-emulator/roms/model3.rom \
  beeb3741175a8b8706cc384d5b2534ebf32e383662864054e5a0ce4d861a43bb
fetch ld3-531.zip $MANN/ld3-531.zip 9d2fe0cc4e8d5f32fbbafa422e0df6fffbb9e9e837efc6fdb45a0a476f84651b
fetch Cornsoft.zip $MANN/Cornsoft.zip 60ff7a7c603b6cb9b930ea95bb2b703ab78326b3a28867585fbeeb9b13632c2e
fetch Lance.zip $MANN/Lance.zip 4d4d18eea77460876fc0fd7f65d1afcb459979e9270a09abfe5048f115f84bd1
fetch led.zip $MANN/led.zip 61aacef9cd6c72c584de7764fd5cc9fc4daa4c17ce8ce0bf407e4245c2734c94

S="$STAGING/sources"
unzip -qoj "$STAGING/zip/ld3-531.zip" ld3-531.dsk -d "$S"
unzip -qoj "$STAGING/zip/led.zip" led.dsk -d "$S"
unzip -qoj "$STAGING/zip/Lance.zip" '*.BAS' '*.CMD' '*.TXT' -d "$S/imp"
# Not FROGGER.CMD: its title screen names SEGA, whom Mr Soltoff's permission does not cover
unzip -qoj "$STAGING/zip/Cornsoft.zip" '*.CMD' -x FROGGER.CMD -d "$S/imp"
cp "$SDL2TRS_SRC/diskimages/utility.dsk" "$S/"
cp "$STAGING/zip/model3.rom" "$DEST/media/"

TRS_BIN="$DEST/bin/sdl2trs" TRS_ROM="$DEST/media/model3.rom" \
  "$HERE/assets/trs80m3/build-disks.sh" "$S" "$STAGING/work" "$STAGING/disks"
# The disks carry the dates of the day, so there is no hash to compare them with: look at the pictures
echo "look at $STAGING/work/*.png, then: install -m 444 $STAGING/disks/* $DEST/media/"
