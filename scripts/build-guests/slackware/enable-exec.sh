#!/usr/bin/env bash
# enable-exec.sh — exec_kind sh_tcp for the live slackware station (labhost, root).
# Its inetd runs already, so the way in is its own telnetd and the channel is one
# more inetd line. Nothing is typed on the desktop. Rehearsal clone: add
# --qmp SOCK --host 127.0.0.1 --port N --telnet-port N.
set -euo pipefail
exec python3 "$(dirname "$0")/../common/enable_exec_linux.py" \
  --station slackware --host 10.99.0.31 --via telnet --inetd shared "$@"
