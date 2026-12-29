#!/usr/bin/env bash
# make-cd.sh <macosx|g5> [out-dir]: puts khinst.sh and kh-exec, with the station's
# token in it, on a CD in the station's own drive. Runs on labhost as root.
# Guide, and what has not been tried: docs/lab/EXEC-MACOSX.md.
# With out-dir it only writes the files there (a rehearsal: KH_EXEC_TOKEN=...).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
id="${1:?usage: make-cd.sh <macosx|g5> [out-dir]}"
case "$id" in macosx | g5) ;; *)
  echo "make-cd: no plan for '$id'" >&2
  exit 1
  ;;
esac
key="EXEC_TOKEN_$(tr '[:lower:]' '[:upper:]' <<<"$id")"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n "s/^$key=//p" /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "make-cd: no $key" >&2
  exit 1
}
if [ $# -ge 2 ]; then
  dir="$2"
  mkdir -p "$dir"
else
  dir="$(mktemp -d)"
  trap 'rm -rf "$dir"' EXIT
fi
umask 077
cp "$ROOT/scripts/build-guests/macosx-exec/khinst.sh" "$dir/khinst.sh"
sed "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh" >"$dir/kh-exec"
[ $# -ge 2 ] || "$ROOT/scripts/dev/guest-cd.py" insert --station "$id" --label KH "$dir"
