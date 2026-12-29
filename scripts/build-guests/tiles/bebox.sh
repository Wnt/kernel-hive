#!/bin/bash
# bebox: check the hand-carried files and put them where the station looks for them.
# docs/guests/bebox.md tells where they come from.
#   BEBOX_MEDIA=<directory> [BEBOX_ASSETS=/data/vms/streamhost/assets/bebox] bebox.sh
set -euo pipefail
ASSETS="${BEBOX_ASSETS:-/data/vms/streamhost/assets/bebox}"
MEDIA="${BEBOX_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "bebox: no $MEDIA/$file; it is carried in by hand, see docs/guests/bebox.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
493fb3c0cd8c3bf6661bfbed284759fb2e9c7ee0ab6a0238ad7cbb04f4be609d bebox-base.qcow2
a0f752c7e6fd8a0321d219dc86089dbb52925511a6407675740dce97f1512125 flash.bin
EOF
echo "bebox: files ready"
