#!/bin/bash
# =============================================================================
# tiles/cdc6600.sh — the museum's CDC 6600 (docs/guests/cdc6600.md).
#
# Builds, on this host, everything assets/cdc6600 holds:
#   bin/dtcyber   Tom Hunter's DtCyber (kej715's repository) with scripts/cdc/dtcyber.patch
#                 and scripts/cdc/window_tubes.c, the console's two round tubes
#   tapes/        ds.tap, the Chippewa Operating System of 1965 with the museum's
#                 TUB added to its library, and one tape a job of scripts/cdc/jobs
#   cyber.ini     the machine's setting
#   rootfs/       the container's Debian tree (--rootfs, on labhost)
#
# Needs: libx11-dev libxft-dev, half a minute and 2 cores.
# usage: cdc6600.sh [--build] [--stage] [--rootfs]   (none: all)
# env:   WORK (the bench, default /data/vms/sandbox/cdc6600-build) · JOBS (2) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CDC="$(cd "$HERE/../../cdc" && pwd)"
WORK="${WORK:-/data/vms/sandbox/cdc6600-build}"
JOBS="${JOBS:-2}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/cdc6600
UIDBASE=2752512     # CDC_UIDBASE of the fixture
ROOTFS_FROM=multics # a minimal trixie with xvfb and libxft
REPO=https://github.com/kej715/DtCyber
REV=8966917f7174f4df2ec2ff5382891a5153c796b1
# The tape is in Git LFS, which a plain clone leaves out.
TAPE=https://media.githubusercontent.com/media/kej715/DtCyber/$REV/COS/tapes/ds.tap.bz2
TAPE_SHA=3f234a4f740d689b96aa7069ecf2fcddf369fdb0b4edff999688a734d448a0cf

do_build=0 do_stage=0 do_rootfs=0
[ $# -gt 0 ] || do_build=1 do_stage=1 do_rootfs=1
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --stage) do_stage=1 ;; --rootfs) do_rootfs=1 ;;
    *) sed -n '2,18p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
log() { printf '[build:cdc6600] %s\n' "$*" >&2; }

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK" && cd "$WORK"
  [ -d dtcyber/.git ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --filter=blob:limit=1m "$REPO" dtcyber
  git -C dtcyber checkout -q -f "$REV"
  git -C dtcyber apply "$CDC/dtcyber.patch"
  cp "$CDC/window_tubes.c" dtcyber/window_x11.c
  log "emulator"
  nice -n 19 make -C dtcyber -j"$JOBS" -f Makefile.linux64 CC="${CC:-gcc}" \
    CFLAGS="-O3 -march=x86-64-v3 -I. -std=gnu11 -I/usr/include/freetype2" >"$WORK/make.log" 2>&1 || {
    grep -m 20 -i error "$WORK/make.log" >&2
    exit 1
  }
  log "tapes"
  [ -f ds.tap.bz2 ] || curl -fsSL -o ds.tap.bz2 "$TAPE"
  echo "$TAPE_SHA  ds.tap.bz2" | sha256sum -c --quiet
  bunzip2 -kf ds.tap.bz2
  rm -rf "$OUT" && mkdir -p "$OUT"/{bin,tapes}
  python3 -I "$CDC/cdc.py" ds.tap "$OUT/tapes"
  install -m 755 dtcyber/dtcyber "$OUT/bin/"
  cp "$CDC/cyber.ini" "$OUT/"
  cp dtcyber/license-gpl-3.0.txt "$OUT/LICENSE.dtcyber"
fi

if [ "$do_stage" = 1 ]; then
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -cf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf .new; mkdir .new; tar -xf - -C .new --no-same-owner
      rm -rf bin tapes; mv .new/* .; rmdir .new; chmod -R a+rX bin tapes cyber.ini
      sha256sum bin/* tapes/* cyber.ini >MANIFEST.sha256; cat MANIFEST.sha256"
fi

if [ "$do_rootfs" = 1 ]; then
  log "the container's rootfs, a copy of $ROOTFS_FROM's"
  "$HERE/../../dev/labrun" <<EOF
set -euo pipefail
R=$ASSETS/rootfs
[ -x "\$R/usr/bin/Xvfb" ] && { echo "rootfs already there"; exit 0; }
rm -rf "\$R.new"
cp -a --reflink=auto "/data/vms/streamhost/assets/$ROOTFS_FROM/rootfs" "\$R.new"
python3 - "\$R.new" $UIDBASE <<'PY'
import os, stat, sys
root, base = sys.argv[1], int(sys.argv[2])
for d, dirs, files in os.walk(root):
    for p in [d] + [os.path.join(d, n) for n in files + [n for n in dirs if os.path.islink(os.path.join(d, n))]]:
        s = os.lstat(p)
        os.lchown(p, base + s.st_uid % 65536, base + s.st_gid % 65536)
        if not stat.S_ISLNK(s.st_mode):
            os.chmod(p, stat.S_IMODE(s.st_mode))
PY
mv "\$R.new" "\$R"
echo "rootfs at \$R, uid \$(stat -c %u "\$R")"
EOF
fi
