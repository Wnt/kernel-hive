#!/usr/bin/env bash
# enable-exec.sh — exec_kind sh_tcp for the live ubuntu station (labhost, root).
# A live CD without inetd: kh-listen.py takes its place, and like the X forwarder it
# lives in the checkpoint's memory only. After a cold boot, run this again before the
# recapture. Console 3 of the live CD is a root shell, so there is no login.
# Needs EXEC_TOKEN_UBUNTU in registry/local.env.
# Rehearsal clone: add --qmp SOCK --host 127.0.0.1 --port N.
set -euo pipefail
exec python3 "$(dirname "$0")/../common/enable_exec_linux.py" \
  --station ubuntu --host 10.99.0.30 --vt 3 --no-login --x-vt 7 --inetd python "$@"
