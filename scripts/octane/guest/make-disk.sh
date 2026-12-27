#!/bin/bash
# make-disk.sh CHD OUT.raw : the public Octane disk as a sparse raw image.
#
# Raw, not CHD: Iris snapshots carry a raw disk's overlay but not a CHD's
# .diff.chd, so on a CHD a restored guest runs over a disk from its future and
# IRIX's root filesystem breaks ("PANIC: vfs_mountroot: no root found").
#
# Then, once, with the disk in a rig that has a serial console:
#   1. cold boot, install OCTANE Demos 1.3 from its CD, run guest-setup.sh, init 6
#   2. after the demos desktop is up, run guest-setup-2.sh (it halts)
#   3. in Iris's monitor: stop, cow commit
#   4. cold boot, park the pointer, SAVEST golden (on the x86-64 host)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SUM=e8fcdfb333981351ed26991e90665fc31b546944ec158b47d0563a816f6c6700
[ "$(shasum -a 256 "$1" | cut -d' ' -f1)" = $SUM ] || {
  echo "not the pinned CHD: $1" >&2
  exit 1
}
"${CHD_EXTRACT:-$HERE/../bin/chd-extract}" "$1" /dev/fd/3 3>&1 >/dev/null 2>/dev/null | python3 "$HERE/sparse.py" "$2"
