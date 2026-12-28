#!/bin/bash
# sources.sh DOWNLOADS OUT : the sources of what is built in the Indigo2's IRIX 4.0.5, unpacked and patched into
# OUT/{jpeg,mosaic,micq,museum}. DOWNLOADS holds the three archives below. In the guest, as root in /usr/people/guest/src:
#   (cd jpeg; ./configure CC=cc; make libjpeg.a); (cd mosaic; make); (cd micq; make); cd museum; sh museum.sh
# museum/account.sh, with UIN= and PASS=, is written by hand: it never enters the repo.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
IN=$(cd "$1" && pwd)
OUT=$2
mkdir "$OUT"
cd "$OUT"
sha256sum -c - <<SUMS
75c3ec241e9996504fe02a9ed4d12f16b74ade713972f3db9e65ce95cd27e35d  $IN/jpegsrc.v6b.tar.gz
4ef54c098458ae0683bd6ecc89ae8041ce2e138b4d66328a4bc3ca5b0a0021f9  $IN/mosaic_2.6.release.level.tar.gz
8f752aa2864daef063d7390db35ca19ebf169b466aee218560b224e12fa8ac46  $IN/micq_0.4.3.orig.tar.gz
SUMS
# www.ijg.org/files
tar xzf "$IN/jpegsrc.v6b.tar.gz"
mv jpeg-6b jpeg
# mirrors.nic.funet.fi/pub/unix/bsdi/bsdi.com/contrib/networking/infosystems/Mosaic
mkdir mosaic
tar xzf "$IN/mosaic_2.6.release.level.tar.gz" -C mosaic
find mosaic -name CVS -prune -exec rm -r {} +
patch -s -p1 -d mosaic <"$HERE/mosaic-2.6-irix4.patch"
# snapshot.debian.org
mkdir micq
tar xzf "$IN/micq_0.4.3.orig.tar.gz" -C micq --strip-components 1
patch -s -p1 -d micq <"$HERE/../../build-guests/patches/micq-0.4.3-quiet-retronet-chatter.patch"
# IRIX 4's char is unsigned, and its cc will not mix char and unsigned char
for f in micq/*; do
  tr -d '\r' <"$f" | LC_ALL=C sed 's/unsigned char/char/g' >x
  mv x "$f"
done
patch -s -p1 -d micq <"$HERE/micq-0.4.3-irix4.patch"
mkdir museum
cp "$HERE"/{museum.sh,icq-session,icq-window,internet.menu,aiff.menu} museum/
cp mosaic/app-defaults.color-sgi museum/Mosaic.ad
