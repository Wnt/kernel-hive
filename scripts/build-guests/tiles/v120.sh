#!/bin/bash
# v120: check the hand-carried Solaris 9 disk and put it where the station's overlay looks for it.
# There is no download here: the site it came from asks robots to stay away (docs/guests/v120.md).
#   V120_DISK=<v120-base.qcow2> [V120_ASSETS=/data/vms/streamhost/assets/v120] v120.sh
set -euo pipefail
SHA=d6a473eac029e667d8a1cf9c3e3bd7bae868cc90ab5936a99dcc3ef6052ef948
ASSETS="${V120_ASSETS:-/data/vms/streamhost/assets/v120}"
DISK="${V120_DISK:-$ASSETS/v120-base.qcow2}"
[ -f "$DISK" ] || {
  echo "v120: no $DISK; the disk is carried in by hand, see docs/guests/v120.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/v120-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/v120-base.qcow2"
echo "v120: base ready; the checkpoint is taken as docs/guests/v120.md says"
