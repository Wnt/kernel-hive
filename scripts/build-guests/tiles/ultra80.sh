#!/bin/bash
# ultra80: check the hand-carried Solaris 7 disk and put it where the station's overlay looks for it.
# It is an installation made by hand from Sun's CDs; docs/guests/ultra80.md tells how.
#   ULTRA80_DISK=<ultra80-base.qcow2> [ULTRA80_ASSETS=/data/vms/streamhost/assets/ultra80] ultra80.sh
set -euo pipefail
SHA=25970c63325c6250071637145f2ccd28f487f1484ec16437701e71b61d2d727e
ASSETS="${ULTRA80_ASSETS:-/data/vms/streamhost/assets/ultra80}"
DISK="${ULTRA80_DISK:-$ASSETS/ultra80-base.qcow2}"
[ -f "$DISK" ] || {
  echo "ultra80: no $DISK; the disk is carried in by hand, see docs/guests/ultra80.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/ultra80-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/ultra80-base.qcow2"
echo "ultra80: base ready; the checkpoint is taken as docs/guests/ultra80.md says"
