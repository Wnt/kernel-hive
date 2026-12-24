#!/bin/bash
# =============================================================================
# stations/mame-native/cell.sh — run the emulator without the server's root.
#
# x11-runtime.sh starts this (inside `unshare --mount --net --ipc --uts`) when the
# station sets MAME_NATIVE_UID. A guest that breaks out of MAME then finds:
#   * a user id of its own, no capability, no way to gain one (no_new_privs)
#   * a root directory with /usr, the emulator, its ROMs and its savestates, all
#     read-only, and ONE writable directory, <station>/cell, new at every start
#   * no network, not even loopback; no /proc; four harmless device nodes
#
# Every step is an exec, so the emulator keeps the pid that the launcher wrote to
# the pidfile, and /proc/<pid>/exe is still its path in assets/: the freezer, the
# reaper and reset work as for every other station.
#
# usage: cell.sh <uid> <cell dir> <read-only path>... -- <command>...
# =============================================================================
set -euo pipefail

uid="$1" cell="$2"
shift 2
[[ "$uid" =~ ^[0-9]+$ ]] && [ "$uid" -ge 100000 ] || {
  echo "cell: MAME_NATIVE_UID has to be a number of 100000 or more, got '$uid'" >&2
  exit 1
}
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || {
  echo "cell: not in a mount namespace of its own; start me with unshare --mount" >&2
  exit 1
}

umask 022
mount --make-rprivate /
root="$cell/.root"
mkdir -p "$root"
mount -t tmpfs -o mode=755,size=4m,nosuid,nodev cell "$root"

ro() { # the same path inside, read-only
  mkdir -p "$root$1"
  mount --rbind "$1" "$root$1"
  mount -o remount,bind,ro,nosuid,nodev "$root$1"
}
ro /usr
for l in bin sbin lib lib64; do ln -s "usr/$l" "$root/$l"; done
mkdir -p "$root/etc" "$root/dev" "$root/tmp" "$root/old"
cp /etc/ld.so.cache "$root/etc/"
for d in null zero full urandom; do
  : >"$root/dev/$d"
  mount --bind "/dev/$d" "$root/dev/$d"
done
while [ "$1" != -- ]; do
  ro "$(readlink -f "$1")"
  shift
done
shift
mkdir -p "$root$cell"
mount --bind "$cell" "$root$cell"
mount -o remount,bind,nosuid,nodev,noexec "$root$cell"

cd "$root"
pivot_root . old
ln -s old/proc /proc # umount reads the mount table there
umount -l /old
rm /proc
rmdir /old
mount -o remount,ro,nosuid,nodev /
cd "$cell"
# HOME and /tmp: the emulator looks for both.
export HOME="$cell" TMPDIR="$cell"
exec setpriv --reuid "$uid" --regid "$uid" --clear-groups \
  --bounding-set=-all --inh-caps=-all --ambient-caps=-all --no-new-privs -- "$@"
