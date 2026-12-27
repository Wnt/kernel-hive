#!/bin/bash
# p5550q: check the hand-carried AIX 5.3 disk and put it where the station's overlay looks for it.
# There is no download here: the site it came from asks robots to stay away (docs/guests/p5550q.md).
#   P5550Q_DISK=<p5550q-base.qcow2> [P5550Q_ASSETS=/data/vms/streamhost/assets/p5550q] p5550q.sh
set -euo pipefail
SHA=67acdc5e619f6f6ca207c49d109a42c47f19cdbb658eab0532603689f3b0a4b1
ASSETS="${P5550Q_ASSETS:-/data/vms/streamhost/assets/p5550q}"
DISK="${P5550Q_DISK:-$ASSETS/p5550q-base.qcow2}"
[ -f "$DISK" ] || {
  echo "p5550q: no $DISK; the disk is carried in by hand, see docs/guests/p5550q.md" >&2
  exit 1
}
echo "$SHA  $DISK" | sha256sum -c -
[ "$DISK" -ef "$ASSETS/p5550q-base.qcow2" ] || install -D -m644 "$DISK" "$ASSETS/p5550q-base.qcow2"
echo "p5550q: base ready; the checkpoint is taken as docs/guests/p5550q.md says"
