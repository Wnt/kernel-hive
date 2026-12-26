#!/bin/bash
# The two diskettes of the TRS-80 station, made by typing at the machine itself: LDOS 5.3.1 that starts
# the menu, and a game disk. usage: build-disks.sh <sources> <work> <out>
#   <sources>  ld3-531.dsk led.dsk utility.dsk and imp/ with the games' files (tiles/trs80m3.sh lays it out)
#   env        TRS_BIN and TRS_ROM: the emulator and model3.rom
# Five minutes. Look at <work>/*.png afterwards: only the picture tells whether a command was taken.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$1" && pwd)"
mkdir -p "$2" "$3"
W="$(cd "$2" && pwd)"
OUT="$(cd "$3" && pwd)"
export TRS_WORK="$W" TRS_SHOTS="$W" TRS_CTL="${TRS_CTL:-$W/ctl.sock}" BUILD=1
trs() { python3 "$HERE/trs.py" "$@"; }

rm -rf "$W/imp"
cp -R "$SRC/imp" "$W/imp"
cp "$HERE/menu.bas" "$HERE/editor.jcl" "$W/imp/"
python3 "$HERE/edit-cmd.py" "$W/imp/EDIT.CMD"
cp "$SRC/ld3-531.dsk" "$W/boot.dsk"
cp "$SRC/utility.dsk" "$SRC/led.dsk" "$W/"
# an unformatted diskette in Vavasour's DMK format: 40 tracks, two sides
python3 -c "open('$W/games.dmk','wb').write(bytes([0,40,0,0x19,0])+bytes(11)+bytes(40*2*0x1900))"
chmod u+w "$W"/*.dsk # LDOS sees a read-only file as a write-protected diskette

trs start "$W/boot.dsk" "$W/games.dmk" "$W/utility.dsk"
trs sleep 6 line 12/26/80 sleep 4 key enter sleep 3 \
  line 'SYSTEM (DATE=NO,TIME=NO)' sleep 3 line 'AUTO BASIC RUN"MENU/BAS"' sleep 3 \
  key f6 line 'SYSTEM (SYSGEN)' sleep 5 shot 1-system \
  line 'FORMAT :1' sleep 5 line GAMES sleep 1 key enter sleep 1 line D sleep 1 line 2 sleep 1 \
  line 40 sleep 1 key enter sleep 40 shot 2-format
for f in "$W"/imp/*.CMD "$W"/imp/*.BAS "$W"/imp/*.TXT; do
  f="$(basename "$f")"
  trs line "IMPORT:2 imp/$f ${f%.*}/${f##*.}:1" sleep 2.5
done
trs line 'IMPORT:2 -n imp/editor.jcl EDITOR/JCL:1' sleep 2 \
  line 'IMPORT:2 -n imp/menu.bas MENU/ASC:0' sleep 2 shot 3-import \
  line BASIC sleep 4 line 'LOAD"MENU/ASC"' sleep 3 line 'SAVE"MENU/BAS:0"' sleep 3 \
  line 'CMD"S"' sleep 3 line 'REMOVE MENU/ASC:0' sleep 3 shot 4-menu
trs stop
trs start "$W/boot.dsk" "$W/games.dmk" "$W/led.dsk"
trs sleep 5 line 16 sleep 3 line 'CMD"S"' sleep 3 line 'BACKUP LED/CMD:2 :1' sleep 6 shot 5-editor \
  line 'DIR :1' sleep 4 shot 6-games
trs stop
cp "$W/boot.dsk" "$OUT/trs80m3-boot.dsk"
cp "$W/games.dmk" "$OUT/trs80m3-games.dmk"
