#!/bin/bash
# win2008: check the hand-carried files and put them where the station looks for them.
# docs/guests/win2008.md tells where they come from.
#   WIN2008_MEDIA=<directory> [WIN2008_ASSETS=/data/vms/streamhost/assets/win2008] win2008.sh
set -euo pipefail
ASSETS="${WIN2008_ASSETS:-/data/vms/streamhost/assets/win2008}"
MEDIA="${WIN2008_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "win2008: no $MEDIA/$file; it is carried in by hand, see docs/guests/win2008.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
42cd2868481685b1abd489352ab44fd2282e458e5a7ee132f36d4a32127193b5 win2008-base.qcow2
1f34bdd80cd275574268ca6670b29327f683d78b47ddfe2b467b66b58150b67e nvram.bin
EOF
echo "win2008: files ready"
