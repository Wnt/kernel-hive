#!/bin/bash
# =============================================================================
# Builds everything assets/pdp7 holds, from sources that are already here:
#   simh/       Open SIMH 87eb7d5e        + patches/simh-graphic2.patch, simh-lamps.patch
#   pdp7-unix/  DoctorWkt/pdp7-unix 555eb30
#   glass/      the window (Xlib), machine/ the disk's layout and SIMH's script
# Needs: gcc, make, perl with DateTime, libx11-dev. Half a minute, one core.
# usage: build.sh OUTDIR   (run in the directory that holds the sources)
# =============================================================================
set -euo pipefail
OUT="${1:?output directory}"
HERE="$PWD"
JOBS="${JOBS:-2}"
mkdir -p "$OUT/bin"

cd "$HERE/simh"
patch -s -p1 --binary <"$HERE/patches/simh-graphic2.patch"
patch -s -p1 --binary <"$HERE/patches/simh-lamps.patch"
# No SDL, no network: the display goes out through shared memory.
gcc -std=gnu99 -O2 -fno-strict-overflow -w -D_GNU_SOURCE -DPDP7 -DHAVE_GLOB -I. -IPDP18B -o "$OUT/bin/pdp7" \
  PDP18B/pdp18b_{dt,drm,cpu,lp,mt,rf,rp,stddev,sys,rb,tt1,fpp,g2tty,dr15,dpy}.c \
  scp.c sim_console.c sim_fio.c sim_timer.c sim_sock.c sim_tmxr.c sim_ether.c \
  sim_tape.c sim_disk.c sim_serial.c sim_video.c sim_imd.c sim_card.c -lm -lrt -lpthread -ldl

gcc -std=gnu99 -O2 -Wall -Wextra -o "$OUT/bin/pdp7-glass" "$HERE/glass/glass.c" -lX11 -lutil -lm

cd "$HERE/pdp7-unix"
make -j"$JOBS" CCARGS="-std=gnu89 -w" >"$HERE/unix.log" 2>&1 || {
  tail -n 20 "$HERE/unix.log" >&2
  exit 1
}
cd build
sed "s|\.\./\.\./\.\./machine/|$HERE/machine/|" "$HERE/machine/proto" >proto.museum
../tools/mkfs7 -o "$OUT/image.fs" -k a.out -c chrtbl.out proto.museum >"$HERE/mkfs.log"
../tools/fsck7 "$OUT/image.fs" >"$HERE/fsck.log"
cp boot.rim "$OUT/"
cp "$HERE/machine/unixv0.simh" "$OUT/"
cp "$HERE/simh/LICENSE.txt" "$OUT/LICENSE.simh"
cp "$HERE/pdp7-unix/LICENSE" "$OUT/LICENSE.pdp7-unix"
