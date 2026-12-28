#!/usr/bin/env bash
# enable-exec.sh: put the exec channel (sh_tcp, port 7788 on ne1) into the live
# netbsd14 station. The visitor's root xterm is the only root shell there is, so
# it is used, cleared, and its csh replaced: no text and no history stay.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md. How: ../common/bsd-exec/enable.sh.
STATION=netbsd14
HOST="${HOST:-10.99.0.32}"
PORT="${PORT:-7788}"
X_PORT="${X_PORT:-6076}"
# shellcheck source=scripts/build-guests/common/bsd-exec/enable.sh
. "$(dirname "$0")/../common/bsd-exec/enable.sh"

type_install() {
  local ptr was
  ptr="$ROOT/scripts/dev/x11ptr.py"
  was="$(python3 "$ptr" 127.0.0.1 "$X_PORT" q | sed -n 's/^pointer: (\([0-9]*\), \([0-9]*\),.*/\1,\2/p')"
  # Focus follows the pointer.
  python3 "$ptr" 127.0.0.1 "$X_PORT" 100,250 >/dev/null
  insert_cd
  type_text "$INSTALL;exec csh\n"
  eject_cd
  python3 "$ptr" 127.0.0.1 "$X_PORT" "$was" >/dev/null
}

enable_exec
