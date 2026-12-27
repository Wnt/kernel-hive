#!/bin/bash
# =============================================================================
# tiles/craystation.sh — the museum's Cray X-MP, behind the stations craystation
# and crayconsole (docs/lab/CRAY-MACHINE.md).
#
# Builds, on this host, everything assets/crayxmp holds:
#   bin/cray_sim   Andras Tantos' Cray X-MP simulator with scripts/cray/cray-sim.patch
#   lib/           its boost and ncurses libraries, which labhost does not have
#   python/        pyte and wcwidth, the terminal cray-machine.py reads the consoles with
#   media/         boot tape, expander disk with the museum's jobs, and the disks of a
#                  finished COS 1.17 installation, which this script performs
#   rootfs/        the terminals' Debian tree (--rootfs, on labhost)
#
# Needs: libboost-all-dev libncurses-dev libgpm-dev, about 4 minutes and 2 cores.
# usage: craystation.sh [--build] [--install] [--stage] [--rootfs]   (none: all)
# env:   WORK (the bench, default /data/vms/sandbox/crayxmp-build) · JOBS (2) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CRAY="$(cd "$HERE/../../cray" && pwd)"
WORK="${WORK:-/data/vms/sandbox/crayxmp-build}"
JOBS="${JOBS:-2}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/crayxmp
UIDBASE=2686976     # CRAY_UIDBASE of both fixtures
ROOTFS_FROM=multics # a minimal trixie with xvfb, xterm and perl
SIM_REPO=https://github.com/andrastantos/cray-sim
SIM_REV=139acc02f799c41ad103735c240fa9b1e93d05a1
TOOLS_REPO=https://github.com/kej715/COS-Tools
TOOLS_REV=6600331c4ceb878846c72a939da7472858e5dea5

do_build=0 do_install=0 do_stage=0 do_rootfs=0
[ $# -gt 0 ] || do_build=1 do_install=1 do_stage=1 do_rootfs=1
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --install) do_install=1 ;; --stage) do_stage=1 ;; --rootfs) do_rootfs=1 ;;
    *) sed -n '2,20p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
log() { printf '[build:crayxmp] %s\n' "$*" >&2; }

checkout() { # $1 dir $2 repo $3 revision
  [ -d "$1/.git" ] || git clone -q "$2" "$1"
  git -C "$1" checkout -q -f "$3"
}

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK" && cd "$WORK"
  checkout cray-sim "$SIM_REPO" "$SIM_REV"
  checkout COS-Tools "$TOOLS_REPO" "$TOOLS_REV"
  patch -s -d cray-sim -p1 --binary <"$CRAY/cray-sim.patch"
  log "simulator"
  make=(nice -n 19 make LINK_TYPE=dynamic AR=gcc-ar "CXX_BASE_FLAGS=-O3 -march=x86-64-v3 -flto=auto -DCRAY_TURBO")
  for d in sim_lib httpd cray_sim ds_edit tap_edit exp_disk_create; do
    "${make[@]}" -j"$JOBS" -C "cray-sim/simulator/$d" all
  done >"$WORK/sim.log" 2>&1 || {
    grep -m 20 -i error "$WORK/sim.log" >&2
    exit 1
  }
  log "cross assembler and the museum's jobs"
  make -s -C COS-Tools >"$WORK/tools.log" 2>&1
  rm -rf jobs && cp -r "$CRAY/jobs" jobs && cd jobs
  for p in mandel charges; do
    ../COS-Tools/cal -t ../COS-Tools/cos-interface/systxt "$p.cal" -o "$p.obj" -l "$p.lst"
    ../COS-Tools/ldr -m "$p.map" -o "$p.abs" "$p.obj" ../COS-Tools/cos-interface/libcos.lib
  done
  log "boot tape and expander disk"
  cd ../cray-sim/target/cos_117
  # Four more files on the disk, by the author's own script.
  awk -v J="$WORK/jobs" '
    /^exp_disk_create/ { print "cp " J "/mandel.abs _obj/mandel.ds\ncp " J "/charges.abs _obj/charges.ds"
      print "ds_edit c -aa " J "/jmandel.txt -o _obj/jmandel.job\nds_edit c -aa " J "/jaudit.txt -o _obj/jaudit.job" }
    { print }
    /^-f RECALL _obj\/recall.job/ { print "-f JMANDEL _obj/jmandel.job \\\n-f JAUDIT _obj/jaudit.job \\" }
    /^-f TEDI / { print "-f MANDEL _obj/mandel.ds \\\n-f CHARGES _obj/charges.ds \\" }' build_exp_disk >build_exp_disk_kh
  PATH="$WORK/cray-sim/simulator/_bin/linux_release:$PATH"
  export PATH
  rm -rf _obj
  sh ./build_boot_tape >"$WORK/tape.log" 2>&1
  sh ./build_exp_disk_kh >"$WORK/disk.log" 2>&1
fi

if [ "$do_install" = 1 ]; then
  cd "$WORK"
  rm -rf "$OUT" && mkdir -p "$OUT"/{bin,lib,python,install/target/cos_117}
  sim=cray-sim/simulator/_bin/linux_release/cray_sim
  install -m 755 "$sim" "$OUT/bin/"
  ldd "$sim" | awk '/boost|panel|ncurses|tinfo/ {print $3}' | xargs -I{} cp -L {} "$OUT/lib/"
  pip install -q --target "$OUT/python" --no-compile pyte==0.8.2 wcwidth==0.9.6 2>/dev/null ||
    cp -r ~/.local/lib/python3*/site-packages/{pyte,wcwidth} "$OUT/python/"
  cp cray-sim/LICENSE "$OUT/LICENSE.cray-sim"
  cp cray-sim/{boot_tape.tap,exp_disk.img} "$OUT/install/"
  cp cray-sim/target/cos_117/iop_kern.bin "$OUT/install/target/cos_117/"
  sed -E '/NewTerminalCommand|ConsoleCommand/d' cray-sim/cos_117.cfg >"$OUT/install/cos.cfg"
  log "installing COS 1.17 on empty disks"
  rm -rf run && mkdir run
  timeout 600 unshare -rn sh -c 'ip link set lo up; exec python3 -I "$@"' sh "$CRAY/cray-machine.py" \
    --assets "$OUT" --work "$WORK/disks" --run "$WORK/run" --mode INSTALL
  cp -r "$OUT/install" "$OUT/media"
  mkdir -p "$OUT/media/disk"
  cp --sparse=always "$WORK"/disks/disk/*.img "$OUT/media/disk/"
fi

if [ "$do_stage" = 1 ]; then
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -S --exclude=__pycache__ --exclude=./install -cf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf bin lib python media; tar -xf - --no-same-owner
      chmod -R a+rX bin lib python media; find bin lib media -type f -exec sha256sum {} + >MANIFEST.sha256; du -sh .
      getent passwd kh-cray >/dev/null || useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin kh-cray
      install -d -o kh-cray -g kh-cray /data/vms/streamhost/crayxmp"
fi

if [ "$do_rootfs" = 1 ]; then
  log "the terminals' rootfs, a copy of $ROOTFS_FROM's"
  "$HERE/../../dev/labrun" <<EOF
set -euo pipefail
R=$ASSETS/rootfs
[ -x "\$R/usr/bin/xterm" ] && { echo "rootfs already there"; exit 0; }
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
