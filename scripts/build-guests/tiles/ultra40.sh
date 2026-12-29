#!/bin/bash
# ultra40: check the hand-carried Solaris 10 disk and put it where the station's overlay looks for it.
# It is our own installation from Sun's DVD: scripts/build-guests/ultra40/install.sh, then docs/guests/ultra40.md.
#   ULTRA40_DISK=<ultra40-base.qcow2> [ULTRA40_ASSETS=/data/vms/streamhost/assets/ultra40] ultra40.sh
set -euo pipefail
SHA=87e2ee13788bdb07e86ecdb3f35a1fd95eb4d38a255c753fdd18ce94e1a40c72
ASSETS="${ULTRA40_ASSETS:-/data/vms/streamhost/assets/ultra40}"
DISK="${ULTRA40_DISK:-$ASSETS/ultra40-base.qcow2}"
[ -f "$DISK" ] || {
  echo "ultra40: no $DISK; the disk is carried in by hand, see docs/guests/ultra40.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/ultra40-base.qcow2" ] || install -D -m444 "$DISK" "$ASSETS/ultra40-base.qcow2"
echo "ultra40: base ready; the checkpoint is taken as docs/guests/ultra40.md says"
