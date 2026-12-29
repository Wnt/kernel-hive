#!/usr/bin/env bash
# enable-exec.sh — exec_kind sh_tcp for the live debian22 station (labhost, root).
# One line is typed at text console 3 (console 2 has no getty: the desktop took its
# inittab line) and the rest goes through the channel. The distribution's inetd
# stays off: ours reads /etc/kh-exec.conf only. Needs EXEC_TOKEN_DEBIAN22 and
# DEBIAN22_ROOT_PASS in registry/local.env.
# Rehearsal clone: add --qmp SOCK --host 127.0.0.1 --port N.
set -euo pipefail
exec python3 "$(dirname "$0")/../common/enable_exec_linux.py" \
  --station debian22 --host 10.99.0.36 --vt 3 --x-vt 2 --inetd own --boot /etc/init.d/rcS "$@"
