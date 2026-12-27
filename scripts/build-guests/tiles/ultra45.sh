#!/bin/bash
# ultra45: check the hand-carried Solaris 10 disk and put it where the station's overlay looks for it.
# It is an installation made by hand from Sun's DVD; docs/guests/ultra45.md tells how.
#   ULTRA45_DISK=<ultra45-base.qcow2> [ULTRA45_ASSETS=/data/vms/streamhost/assets/ultra45] ultra45.sh
set -euo pipefail
SHA=0cea3010d8ce1a0ae121f294dd6886bcfff7be14a6da3b0dee11afdd0c957f57
ASSETS="${ULTRA45_ASSETS:-/data/vms/streamhost/assets/ultra45}"
DISK="${ULTRA45_DISK:-$ASSETS/ultra45-base.qcow2}"
[ -f "$DISK" ] || {
  echo "ultra45: no $DISK; the disk is carried in by hand, see docs/guests/ultra45.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/ultra45-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/ultra45-base.qcow2"
echo "ultra45: base ready; the checkpoint is taken as docs/guests/ultra45.md says"
