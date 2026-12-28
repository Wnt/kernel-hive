#!/usr/bin/env bash
# enable-exec.sh — exec_kind sh_tcp for the live redhat62 station (labhost, root).
# No CD drive and no telnetd here, so one line is typed at text console 2 and the
# rest goes through the channel. The guest's own inetd stays off: ours reads
# /etc/kh-exec.conf only. Needs EXEC_TOKEN_REDHAT62 in
# registry/local.env and root's password in the environment (KH_ROOT_PASS).
# Rehearsal clone: add --qmp SOCK --host 127.0.0.1 --port N.
set -euo pipefail
exec python3 "$(dirname "$0")/../common/enable_exec_linux.py" \
  --station redhat62 --host 10.99.0.33 --vt 2 --x-vt 7 --inetd own --boot /etc/rc.d/rc.local "$@"
