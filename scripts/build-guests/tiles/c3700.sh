#!/bin/bash
# c3700: check the hand-carried HP-UX 11i v2 disk and put it where the station's overlay looks for it.
# There is no download here: the site it came from asks robots to stay away (docs/guests/c3700.md).
#   C3700_DISK=<c3700-base.qcow2> [C3700_ASSETS=/data/vms/streamhost/assets/c3700] c3700.sh
set -euo pipefail
SHA=765eb25cb6245551ea1763eb22c581535867011e0a89af2b4f5454db505da6f5
ASSETS="${C3700_ASSETS:-/data/vms/streamhost/assets/c3700}"
DISK="${C3700_DISK:-$ASSETS/c3700-base.qcow2}"
[ -f "$DISK" ] || {
  echo "c3700: no $DISK; the disk is carried in by hand, see docs/guests/c3700.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/c3700-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/c3700-base.qcow2"
echo "c3700: base ready; the checkpoint is taken as docs/guests/c3700.md says"
