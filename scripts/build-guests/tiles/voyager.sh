#!/bin/bash
# voyager: check the hand-carried Solaris 2.6 disk and put it where the station's overlay looks for it.
# It is an installation made by hand from Sun's CD; docs/guests/voyager.md tells how.
#   VOYAGER_DISK=<voyager-base.qcow2> [VOYAGER_ASSETS=/data/vms/streamhost/assets/voyager] voyager.sh
set -euo pipefail
SHA=14b25dc82b65fc0f4018a6004dfcac796feaea9d597b91118656cb6105e921f9
ASSETS="${VOYAGER_ASSETS:-/data/vms/streamhost/assets/voyager}"
DISK="${VOYAGER_DISK:-$ASSETS/voyager-base.qcow2}"
[ -f "$DISK" ] || {
  echo "voyager: no $DISK; the disk is carried in by hand, see docs/guests/voyager.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/voyager-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/voyager-base.qcow2"
echo "voyager: base ready; the checkpoint is taken as docs/guests/voyager.md says"
