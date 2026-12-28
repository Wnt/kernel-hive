#!/usr/bin/env bash
# enable-exec.sh — exec_kind sh_tcp for the live suse64 station (labhost, root).
# One line is typed at text console 2 and the rest goes through the channel. Our
# inetd reads /etc/kh-exec.conf only and is separate from the distribution's.
# Needs EXEC_TOKEN_SUSE64 in registry/local.env and root's password in the
# environment (KH_ROOT_PASS).
# Rehearsal clone: add --qmp SOCK --host 127.0.0.1 --port N.
set -euo pipefail
exec python3 "$(dirname "$0")/../common/enable_exec_linux.py" \
  --station suse64 --host 10.99.0.37 --vt 2 --x-vt 7 --inetd own --boot /sbin/init.d/boot.local "$@"
