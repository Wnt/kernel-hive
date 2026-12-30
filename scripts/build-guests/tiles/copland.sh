#!/bin/bash
# copland: check the hand-carried files and put them where the station looks for them.
# docs/guests/copland.md tells where they come from.
#   COPLAND_MEDIA=<directory> [COPLAND_ASSETS=/data/vms/streamhost/assets/copland] copland.sh
set -euo pipefail
ASSETS="${COPLAND_ASSETS:-/data/vms/streamhost/assets/copland}"
MEDIA="${COPLAND_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "copland: no $MEDIA/$file; it is carried in by hand, see docs/guests/copland.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
8bacabb4e27d9ac68bba4fa01a0be3f6c17292d7c2f2c477f02719f5078b3aac copland-base.qcow2
098b588dbe12fdfa3d388636e431ccae69cd1c6e984801267b9b2602babbfd22 pm9500.rom
82f6dc3562f69e55138a50c0f0cd93da9ca1f658006453320801c90ebb10119c ati_mach_gt.rom
410a4feacbe9a88f946aed9ad7548b43be781efe78e64718ac0f32641b5bd12d nvram.bin
EOF
echo "copland: files ready"
