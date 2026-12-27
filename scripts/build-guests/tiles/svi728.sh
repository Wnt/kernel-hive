#!/bin/bash
# Fetch the International SVI-728 BIOS and the word processor on its cassette; native MAME is built separately.
set -euo pipefail
STAGING="${SVI_STAGING:-/data/assets-staging/svi728/roms}"
mkdir -p "$STAGING"
URL='https://archive.org/download/mame-0.264-roms-non-merged/MAME%200.264%20ROMs%20%28non-merged%29/svi728.zip'
SHA=caa87ceeb46257de910e7ca66b16a352d6e43cad8a849af7890b8328ea460eea
if [ ! -f "$STAGING/svi728.zip" ]; then
  curl -fL --retry 3 -A 'Mozilla/5.0' "$URL" -o "$STAGING/svi728.zip"
fi
printf '%s  %s\n' "$SHA" "$STAGING/svi728.zip" | sha256sum -c -
unzip -oq "$STAGING/svi728.zip" -d "$STAGING"
ASSETS="${SVI_ASSETS:-/data/vms/streamhost/assets/svi728}"
CAS_URL="https://archive.org/download/MSX_MSX_TOSEC_2012_04_23/MSX_MSX_TOSEC_2012_04_23.zip/MSX%20MSX%20%5BTOSEC%5D/MSX%20MSX%20-%20Applications%20-%20%5BCAS%5D%20%28TOSEC-v2012-04-15_CM%29/Compor%20-%20procesador%20de%20textos%20%2819xx%29%28Philips%20Spain%29%28ES%29%28en%29%5BBLOAD%27CAS-%27%2CR%5D%5BMartos%5D.zip"
CAS_SHA=74bacab7f8128444a2d1348d8aa2b516b5a6ed747738929ec75a390ce2d7ce21
if [ ! -f "$STAGING/compor-cas.zip" ]; then
  curl -fL --retry 3 -A 'Mozilla/5.0' "$CAS_URL" -o "$STAGING/compor-cas.zip"
fi
printf '%s  %s\n' "$CAS_SHA" "$STAGING/compor-cas.zip" | sha256sum -c -
mkdir -p "$ASSETS/media"
# MAME opens tapes for writing, so the launcher copies this one per start.
unzip -p "$STAGING/compor-cas.zip" '*.cas' >"$ASSETS/media/compor.cas.new"
printf '%s  %s\n' 870131ff43b8bf3c30221f6df8a034bac9d50a6ad51d2bdbd42ba972fa1bb6c3 "$ASSETS/media/compor.cas.new" | sha256sum -c -
chmod 444 "$ASSETS/media/compor.cas.new"
mv -f "$ASSETS/media/compor.cas.new" "$ASSETS/media/compor.cas"
echo 'SVI-728 International ROM staged; build-mame-native.sh svi728 builds the emulator.'
