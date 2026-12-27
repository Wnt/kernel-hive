#!/bin/bash
# xserve: puts the finished disk into the station folder. Mac OS X Server was installed by hand
# (docs/guests/xserve.md). The disk is licensed and private to the box: root's alone, and no second copy.
# The emulator is the package of g4cube: tiles/g4cube.sh.
set -euo pipefail
DISK="${XSERVE_DISK:?the finished disk with its checkpoint}"
DEST="${XSERVE_STATION:-/data/vms/streamhost/stations/xserve}"
[ "$(id -u)" = 0 ] || {
  echo "run as root: the disk must not be readable by others" >&2
  exit 1
}
umask 077
mkdir -p "$DEST"
chmod 700 "$DEST"
install -m 600 "$DISK" "$DEST/disk.qcow2"
