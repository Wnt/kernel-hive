#!/bin/bash
# hp370: check the hand-carried files and put them where the station looks for them.
# docs/guests/hp370.md tells where they come from.
#   HP370_MEDIA=<directory> [HP370_ASSETS=/data/vms/streamhost/assets/hp370] hp370.sh
set -euo pipefail
ASSETS="${HP370_ASSETS:-/data/vms/streamhost/assets/hp370}"
MEDIA="${HP370_MEDIA:-$ASSETS}"
while read -r sha file; do
  [ -f "$MEDIA/$file" ] || {
    echo "hp370: no $MEDIA/$file; it is carried in by hand, see docs/guests/hp370.md" >&2
    exit 1
  }
  echo "$sha  $MEDIA/$file" | sha256sum -c -
  [ "$MEDIA/$file" -ef "$ASSETS/$file" ] || install -D -m644 "$MEDIA/$file" "$ASSETS/$file"
done <<'EOF'
03693c5472fd3df50e16e7ed074fb648bac46326c5d1e67d46d60e411addc5c0 hp370-base.qcow2
a076f0e2d1d878bb156af6c55b24b64ca316d0cee36d7d4186521f7094820407 rom/1818-3907.bin
79235a1d1d50cac81d14b44ac99302b3cb3e28b6a12b8cc54c24a04150fdec81 rom/1820-4784.bin
f3745425af5ef7adc96265292f155973ec4df97f0fa3dddd7b261db1ebcb9ffa rom/98544_1818-1999.bin
da1739c2f646c06792ad7d32219e2c39544d2cf9f67f5cb82b8f6041aa17ba87 rom/98550a.bin
2dfb1e86dd5d1eb3278b08cac158a497c36f779a8ef9c123e6e7a2d9a0eeda5e rom/hp9k370.rom
f67786c939f74c57b629b47ea843b577228e903030013885f8c2b6c0d57c05c9 rom/hp9k380.rom
EOF
echo "hp370: files ready"
