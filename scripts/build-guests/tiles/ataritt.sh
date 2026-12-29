#!/bin/bash
# ataritt: check the hand-carried files and put them where the station looks for them.
# docs/guests/ataritt.md tells where they come from.
#   ATARITT_MEDIA=<directory> [ATARITT_ASSETS=/data/vms/streamhost/assets/ataritt] ataritt.sh
set -euo pipefail
ASSETS="${ATARITT_ASSETS:-/data/vms/streamhost/assets/ataritt}"
MEDIA="${ATARITT_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "ataritt: no $MEDIA/$file; it is carried in by hand, see docs/guests/ataritt.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
740aae3d9cc03d7761aae2bbe6b28bd215485432ac89702bd86d34f15c7eeb1a ataritt-base.qcow2
d0737fd61d42dbc00a8f2cad1f1580f6c350fa732ef860c0905790a532a705fd tos306us.img
EOF
echo "ataritt: files ready"
