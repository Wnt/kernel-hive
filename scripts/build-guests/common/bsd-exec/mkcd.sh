#!/usr/bin/env bash
# mkcd.sh <dir>: put the transfer files of the BSD exec channel into <dir>.
# The token comes from the environment (KH_EXEC_TOKEN), never from an argument.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
python3 - "$here/../../../../streamhost/guest-agents/unix-inetd/kh-exec.sh" "$1/kh-exec" <<'PY'
import os, re, sys
token = os.environ["KH_EXEC_TOKEN"]
if not re.fullmatch(r"[A-Za-z0-9_]+", token):
    sys.exit("mkcd: the token must be letters, digits and _ only")
with open(sys.argv[1]) as f:
    text = f.read()
fd = os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as f:
    f.write(re.sub(r"(?m)^  @TOKEN@\)", f"  {token})", text))
PY
cp "$here/i" "$1/i"
