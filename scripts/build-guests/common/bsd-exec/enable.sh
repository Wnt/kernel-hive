# shellcheck shell=bash
# enable.sh: host half of enable-exec for the BSD stations; sourced by
# scripts/build-guests/<station>/enable-exec.sh, which sets STATION, HOST and
# PORT (where the channel answers afterwards), defines type_install, and calls
# enable_exec. type_install gets a root shell, puts the CD in
# (insert_cd), types "$INSTALL", takes it out and puts the screen back.
#
# Runs on labhost as root, on the live station fresh from its golden, with
# nobody using it. Recapture afterwards. Nothing is written to the disk image
# from outside: the golden would bring the old disk back.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$KIT/../../../.." && pwd)"
# A rehearsal away from the lab puts its own two tools here.
GUEST_CD="${GUEST_CD:-$ROOT/scripts/dev/guest-cd.py}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
LOCAL_ENV="${LABCTL_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"

MEDIA="${MEDIA:-cd}"
# Lower case and no shifted character: some of these guests drop or latch shift.
# shellcheck disable=SC2034 # the station's script types it
INSTALL="mount -rt cd9660 ${CDDEV:-/dev/cd0a} /mnt;sh /mnt/i;umount /mnt;clear"

type_text() { "$QMP_TYPE" --station "$STATION" --out "$OUT" --wait "${WAIT:-3}" "$1" >/dev/null; }
type_keys() { "$QMP_TYPE" --station "$STATION" --out "$OUT" --wait "${WAIT:-3}" --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --station "$STATION" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

insert_cd() { "$GUEST_CD" insert --station "$STATION" "$STAGE" >/dev/null; }
eject_cd() { "$GUEST_CD" eject --station "$STATION" >/dev/null; }

# For a guest without a CD drive: type the two files, comments left out, with the
# echo off. They go to qmp-type through its stdin side, so that the token is in no
# picture and in no process list. About 1,300 keys, three minutes.
type_files() {
  local f
  type_text 'umask 077;stty -echo\n'
  for f in kh-exec i; do
    { echo "cat >/tmp/$f <<'KHEOF'" && sed '1!{/^ *#/d;}' "$STAGE/$f" && echo KHEOF; } |
      python3 -c 'import runpy, sys
tool, station, out = sys.argv[1:]
sys.argv = [tool, "--station", station, "--out", out, "--wait", "2", "--raw", sys.stdin.read()]
runpy.run_path(tool, run_name="__main__")' "$QMP_TYPE" "$STATION" "$OUT" >/dev/null
  done
  type_text 'stty echo\n'
}

# For a guest with spare text consoles the desktop is left alone: root logs in
# on the second console, installs, and logs out again.
# vt_install <key that brings the desktop back> [<before the CD> <after the CD>]
# savehist goes first, because root's csh saves its history on the way out.
vt_install() {
  [ -n "${ROOT_PW:-}" ] || {
    echo "enable-exec: put the guest's root password in ROOT_PW" >&2
    return 1
  }
  WAIT=6 type_keys ctrl-alt-f2
  WAIT=4 type_text 'root\n'
  WAIT=6 type_text "$ROOT_PW\n"
  WAIT=2 type_text "${NOHIST-unset savehist;}exec sh\n"
  [ -z "${2:-}" ] || type_text "$2\n"
  if [ "$MEDIA" = keyboard ]; then
    type_files
    WAIT=6 type_text 'sh /tmp/i;rm /tmp/i /tmp/kh-exec\n'
  else
    insert_cd
    WAIT=6 type_text "$INSTALL\n"
    eject_cd
  fi
  [ -z "${3:-}" ] || type_text "$3\n"
  WAIT=3 type_text 'clear;exit\n'
  WAIT=6 type_keys "$1"
}

cleanup() {
  [ "$MEDIA" = keyboard ] || "$GUEST_CD" eject --station "$STATION" >/dev/null 2>&1 || true
  rm -rf "${STAGE:?}"
  # The transfer CD holds the token.
  rm -f "/data/vms/sandbox/guest-cd/$STATION.iso"
}

enable_exec() {
  local key out
  key="EXEC_TOKEN_$(echo "$STATION" | tr '[:lower:]' '[:upper:]')"
  [ -n "${KH_EXEC_TOKEN:-}" ] || KH_EXEC_TOKEN="$(sed -n "s/^$key=//p" "$LOCAL_ENV" | tail -1 | tr -d "\"'")"
  [ -n "$KH_EXEC_TOKEN" ] || {
    echo "enable-exec: no $key in $LOCAL_ENV" >&2
    return 1
  }
  export KH_EXEC_TOKEN
  umask 077
  OUT="${OUT:-$(mktemp -d "/tmp/enable-exec-$STATION.XXXXXX")}"
  STAGE="$(mktemp -d)"
  trap cleanup EXIT

  "$KIT/mkcd.sh" "$STAGE"
  shot before
  type_install
  out="$(python3 "$ROOT/scripts/labctl.d/shexec.py" --timeout 30 "$HOST" "$PORT" 'uname -sr; id; mount | grep /mnt')" || true
  shot after
  echo "$out"
  case "$out" in
    *"uid=0(root)"*) ;;
    *)
      echo "enable-exec: $STATION does not answer on $HOST:$PORT; look at $OUT/after.png" >&2
      return 1
      ;;
  esac
  case "$out" in *" /mnt "*) echo "enable-exec: /mnt is still mounted" >&2 && return 1 ;; esac
  echo "enable-exec: $STATION answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
}
