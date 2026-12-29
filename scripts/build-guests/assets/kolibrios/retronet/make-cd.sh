#!/usr/bin/env bash
# make-cd.sh kolibri.iso OUT.iso — the KolibriOS live CD for the retronet station:
#   * NetSurf with its four faults mended and the museum's web as its home page (netsurf-fix.py)
#   * "ICQ client for Kolibri" 0.1.30, taken from KolibriOS' own history and moved to today's sockets (ki-port.py)
#   * its icon and shortcut on the desktop; a ';' before the App+ and Game Center lines whose programs are not on the CD
#
# usage: ICQ_UIN=n ICQ_PASSWORD_FILE=file [ICQ_SERVER=10.99.0.2] make-cd.sh kolibri.iso OUT.iso
# needs: xorriso, mtools, fasm, optipng, curl, python3 with Pillow and ziglang (pip); an x86 Linux for fasm.
# The CD holds the station's ICQ password: never publish it. The program does not stand a 9, q or z in the
# password: its scrambling makes a zero byte of them at some positions.
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"
[ $# = 2 ] && [ -s "$1" ] && [ -s "${ICQ_PASSWORD_FILE:-}" ] && [ -n "${ICQ_UIN:-}" ] || {
  sed -n '7p' "$0"
  exit 2
}
in="$(readlink -f "$1")" out="$(readlink -m "$2")"
W="$(mktemp -d)"
trap 'rm -rf "$W"' EXIT
cd "$W"

# The client left KolibriOS' tree in 2014 (commit d48e37c330); this is the commit before.
KI=7dce54fc55dd9b700d3ebb4691d778de8f954d1e
mkdir ki-src t
if [ -n "${KI_SRC:-}" ]; then cp -r "$KI_SRC"/. ki-src/; else
  curl -fsSL --retry 3 "https://github.com/KolibriOS/kolibrios/archive/$KI.tar.gz" |
    tar xzf - -C ki-src --strip-components=5 "kolibrios-$KI/programs/network_old/icq/trunk"
fi
python3 "$H/ki-port.py" ki-src ki
(cd ki && fasm ki.asm ../ki.bin) | tail -1

xorriso -osirrox on -indev "$in" -extract / t 2>/dev/null
chmod -R u+w t
VOL="$(xorriso -indev "$in" -pvd_info 2>/dev/null | sed -n 's/^Volume Id *: //p')"

python3 "$H/unkpck.py" t/kolibrios/netsurf/netsurf ns.bin
python3 "$H/netsurf-fix.py" ns.bin ns-fixed.bin

img() { mtype -i t/kolibri.img "::$1"; }
put() { mcopy -o -i t/kolibri.img "$1" "::$2"; }
img /ICONS32.PNG >icons.png
python3 "$H/icon.py" icons.png icons2.png
optipng -quiet -o5 icons2.png
{
  img /SETTINGS/ICON.INI
  printf '\n[24]\nname=ICQ\npath=/kolibrios/network/ki\nparam=\nico=130\nx=204\ny=-67\n'
} >icon.ini
img /SETTINGS/APP_PLUS.INI | sed -E 's/^(FPlay|Cubeline|Guide)=/;&/' >app.ini
img /SETTINGS/GAMES.INI | sed -E 's/^(Dungeons|Klavisha|Millioneer)=/;&/' >games.ini
[ "$(cat app.ini games.ini | grep -cE '^;(FPlay|Cubeline|Guide|Dungeons|Klavisha|Millioneer)=')" = 6 ]
put icon.ini /SETTINGS/ICON.INI
put app.ini /SETTINGS/APP_PLUS.INI
put games.ini /SETTINGS/GAMES.INI
put icons2.png /ICONS32.PNG

mkdir -p t/kolibrios/network
install -m 644 ns-fixed.bin t/kolibrios/netsurf/netsurf
install -m 644 ki.bin t/kolibrios/network/ki
printf 'UIN="%s"\nPASS="%s"\nICQIP="%s"\n' "$ICQ_UIN" "$(cat "$ICQ_PASSWORD_FILE")" "${ICQ_SERVER:-10.99.0.2}" \
  >t/kolibrios/network/ki.cfg
xorriso -as mkisofs -quiet -V "$VOL" -J -joliet-long -r -b kolibri.img -c boot.cat -o "$out" t
ls -l "$out"
