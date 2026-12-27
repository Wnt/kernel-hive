#!/bin/bash
# Hash-pinned offline Spectravideo assets. ROMs/media stay outside Git.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAGING="${SVI_STAGING:-/data/assets-staging/svi328}"
ASSETS="${SVI_ASSETS:-/data/vms/streamhost/assets/svi328}"
mkdir -p "$STAGING/roms" "$ASSETS/media"
fetch() {
  local dest="$1" url="$2" sha="$3"
  if [ ! -f "$dest" ] || [ "$(sha256sum "$dest" | cut -d' ' -f1)" != "$sha" ]; then
    curl --fail --location --retry 3 --output "$dest.tmp" "$url"
    mv "$dest.tmp" "$dest"
  fi
  echo "$sha  $dest" | sha256sum --check --status
}
fetch "$STAGING/svi328.zip" \
  'https://archive.org/download/mame-0.264-roms-non-merged/MAME%200.264%20ROMs%20%28non-merged%29/svi328.zip' \
  c04e51b23da6b13f30541f5fe8cdf45e79b114350c2b5e541efa54921308378e
unzip -oq "$STAGING/svi328.zip" -d "$STAGING/roms"
# The word processor on the cassette. MAME opens tapes for writing, so the launcher copies it per start.
fetch "$STAGING/justwrit.zip" 'https://archive.org/download/MAME_0.228_Software_List_ROMs_merged/MAME_0.228_Software_List_ROMs_merged.zip/svi318_cass%2Fjustwrit.zip' f740762c9ff23e6b6ce39506fd66f76750d6e5526f0fb33e8012f92befc45083
unzip -p "$STAGING/justwrit.zip" '*.cas' >"$ASSETS/media/justwrit.cas.tmp"
echo "bc3d894c708c50f5a2733c5187309d67536cecdeee96ffdbeab6992c18b0921f  $ASSETS/media/justwrit.cas.tmp" | sha256sum --check --status
chmod 444 "$ASSETS/media/justwrit.cas.tmp"
mv -f "$ASSETS/media/justwrit.cas.tmp" "$ASSETS/media/justwrit.cas"
echo "svi328: media verified; build-mame-native.sh svi328 builds the cached native emulator."
