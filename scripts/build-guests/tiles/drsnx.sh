#!/bin/bash
# drsnx: check the hand-carried files and put them where the station looks for them.
# docs/guests/drsnx.md tells where they come from.
#   DRSNX_MEDIA=<directory> [DRSNX_ASSETS=/data/vms/streamhost/assets/drsnx] drsnx.sh
set -euo pipefail
ASSETS="${DRSNX_ASSETS:-/data/vms/streamhost/assets/drsnx}"
MEDIA="${DRSNX_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "drsnx: no $MEDIA/$file; it is carried in by hand, see docs/guests/drsnx.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
8ead7b1f3a8a238aadde8b7ddf467b9ec062df0fc8ec94c1967347fb58818507 drsnx-base.qcow2
EOF
echo "drsnx: files ready"
