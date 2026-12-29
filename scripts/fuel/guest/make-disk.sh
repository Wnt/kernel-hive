#!/bin/bash
# make-disk.sh CHD OUT.raw : the public IP35 disk (LAHTEET.md) as a sparse raw image.
#
# Raw, not CHD: Iris snapshots carry a raw disk's overlay but not a CHD's
# .diff.chd, so on a CHD a restored guest runs over a disk from its future and
# IRIX's root filesystem breaks ("PANIC: vfs_mountroot: no root found").
#
# Then, once, with the disk in a rig that has a serial console:
#   1. cold boot, log in as root on the console, run guest-setup.sh, init 6
#   2. after the demos desktop is up, run guest-setup-2.sh (it halts)
#   3. with the network on (docs/lab/retronet/STATION-fuel.md), run retronet-bake.sh and icq-bake.sh,
#      restart, start Mozilla once and quit it: that makes its profile. Then init 0
#   4. in Iris's monitor: stop, cow commit
#   5. cold boot, park the pointer, SAVEST golden (on the x86-64 host)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SUM=10531f8c1274fd16e8d2eff3399e679a4dbcd462b426ce38a1ec04f1d26d6c5d
[ "$(shasum -a 256 "$1" | cut -d' ' -f1)" = $SUM ] || {
  echo "not the pinned CHD: $1" >&2
  exit 1
}
"${CHD_EXTRACT:-$HERE/../bin/chd-extract}" "$1" /dev/fd/3 3>&1 >/dev/null 2>/dev/null | python3 "$HERE/sparse.py" "$2"
