#!/bin/bash
# blade1000: check the hand-carried Solaris 8 disk and put it where the station's overlay looks for it.
# It is an installation made by hand from Sun's CDs; docs/guests/blade1000.md tells how.
#   BLADE1000_DISK=<blade1000-base.qcow2> [BLADE1000_ASSETS=/data/vms/streamhost/assets/blade1000] blade1000.sh
set -euo pipefail
SHA=4cc4ebe9256b92f5733c7e47b46227c9c10e732be14e917b24f2ade76ecf6dec
ASSETS="${BLADE1000_ASSETS:-/data/vms/streamhost/assets/blade1000}"
DISK="${BLADE1000_DISK:-$ASSETS/blade1000-base.qcow2}"
[ -f "$DISK" ] || {
  echo "blade1000: no $DISK; the disk is carried in by hand, see docs/guests/blade1000.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/blade1000-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/blade1000-base.qcow2"
echo "blade1000: base ready; the checkpoint is taken as docs/guests/blade1000.md says"
