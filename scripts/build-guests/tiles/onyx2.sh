#!/usr/bin/env bash
# =============================================================================
# build-guests/tiles/onyx2.sh — stage the SGI Onyx2 station (IRIX 6.5.30 under Iris).
#
#   $OUT/iris, iris.md5   the emulator, at the path the container sees it at too
#   $OUT/{flash,controller}.raw, {kona-flash,nvram}.bin  PROMs and settings for a cold boot
#   $OUT/rootfs           mount points for systemd-nspawn; the host's /usr is
#                         bound in read-only, see tiles/indyr4400.sh
#   $DISK                 the IRIX disk, checked against its sum. It is made once
#                         with scripts/onyx2/guest (docs/guests/onyx2.md) and copied here.
#
# usage: onyx2.sh [--from DIR]   DIR holds iris, the four files above and, the
#                             first time, irix6530-onyx2.raw
# =============================================================================
set -euo pipefail

TILE=onyx2
OUT="${OUT:-/data/vms/streamhost/assets/$TILE}"
STATION="${STATION:-/data/vms/streamhost/stations/$TILE}"
DISK="${IRIS_DISK:-/data/vms/streamhost/assets/onyx2/disk/irix6530-onyx2.raw}"
DISK_SHA256=ab3cb0bd3c807f8aea4925e4832ba9c503eda522d37790fa32fe33af96c397d9
FROM=""
case "${1:-}" in
  --from) FROM="${2:?--from needs a directory}" ;;
  "") ;;
  *)
    sed -n '2,16p' "$0"
    exit 2
    ;;
esac

die() {
  echo "[build:$TILE] $*" >&2
  exit 1
}

install -d -m 0755 "$OUT" "$STATION" "$(dirname "$DISK")"
if [ -n "$FROM" ]; then
  install -m 0755 "$FROM/iris" "$OUT/iris"
  install -m 0644 "$FROM"/{flash.raw,controller.raw,kona-flash.bin,nvram.bin} "$OUT/"
  md5sum "$OUT/iris" | cut -d' ' -f1 >"$OUT/iris.md5"
  [ -f "$DISK" ] || {
    cp --sparse=always "$FROM/$(basename "$DISK")" "$DISK.part"
    chmod 0444 "$DISK.part"
    mv "$DISK.part" "$DISK"
  }
fi
[ -x "$OUT/iris" ] || die "no $OUT/iris: build it with emulators/build-iris-onyx2.sh and give its folder with --from"
[ -f "$DISK" ] || die "no $DISK: see docs/guests/onyx2.md, The disk"
echo "$DISK_SHA256  $DISK" | sha256sum -c - || die "$DISK is not the station's disk"

RF="$OUT/rootfs"
mkdir -p "$RF"/{usr,etc/fonts,etc/alternatives,tmp,var/tmp,run,proc,sys,dev,root,work,state} \
  "$RF$OUT" "$RF$STATION/run" "$RF$(dirname "$DISK")"
for l in bin sbin lib lib64; do [ -L "$RF/$l" ] || ln -s "usr/$l" "$RF/$l"; done
# Files that are bound over files need a file to be there: the root is read-only.
for f in /etc/ld.so.cache /etc/localtime "$DISK" "$OUT/iris"; do : >"$RF$f"; done
[ -f "$RF/etc/os-release" ] || cp /etc/os-release "$RF/etc/os-release"
printf 'root:x:0:0:root:/root:/bin/bash\nnobody:x:65534:65534:nobody:/nonexistent:/usr/sbin/nologin\n' >"$RF/etc/passwd"
printf 'root:x:0:\nnogroup:x:65534:\n' >"$RF/etc/group"
# The container's root is an ordinary uid outside, so modes never come from the umask.
find "$RF" -type d -exec chmod 0755 {} +
find "$RF" -type f -exec chmod 0644 {} +
chmod 1777 "$RF/tmp" "$RF/var/tmp"
echo "[build:$TILE] done: $OUT, $DISK"
