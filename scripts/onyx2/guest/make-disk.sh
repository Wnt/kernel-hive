#!/bin/bash
# make-disk.sh CHD OUT.raw : the public IP27 disk (docs/guests/onyx2.md) as a sparse raw image.
#
# Raw, not CHD: a snapshot carries a raw disk's overlay but not a CHD's .diff.chd.
#
# Then, once, with the disk in a rig that has a serial console and the bench's
# retronet, as root on the console:
#   1. cold boot, guest-setup.sh, init 6; guest-setup-2.sh
#   2. launchers.sh, retronet-bake.sh, print-apps.sh, icq-bake.sh UIN NAME PASSWORDFILE GAIM.tar
#   3. restart, open Mozilla and OpenOffice once (Never register), quit them
#   4. finish.sh, which halts to the PROM; in Iris's monitor: stop, cow commit
#   5. cold boot on the x86-64 host with the tap down, SAVEST golden
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SUM=ae3f5bdf1fcf33f965d226c15b211d89cad47aaa550e647a009cb04dda58a328
[ "$(shasum -a 256 "$1" | cut -d' ' -f1)" = $SUM ] || {
  echo "not the pinned CHD: $1" >&2
  exit 1
}
"${CHD_EXTRACT:-$HERE/../bin/chd-extract}" "$1" /dev/fd/3 3>&1 >/dev/null 2>/dev/null | python3 "$HERE/sparse.py" "$2"
