#!/bin/bash
# install.sh <station> — make what a visitor clicks on a RUNNING NT-family guest open
# something: browser home pages, Opera Speed Dials, the ICQ installer's AOL shortcuts, the
# desktop README. visitor.vbs does the work, in the guest; this carries it over the exec
# channel (`labctl exec`), one echo per line. Proven on win2000.
#
# Runs on labhost, holding a wake lease, right after `labctl reset <station>`. Recapture
# afterwards (the station's guest doc has the CPG_ settings).
set -euo pipefail
[ $# -eq 1 ] || {
  sed -n '2,9p' "$0"
  exit 1
}
HERE="$(cd "$(dirname "$0")" && pwd)"
V='C:\visitor.vbs'
gx() { labctl exec "$STATION" "$1"; }
STATION=$1

# cmd eats these outside quotes and the exec channel cannot tell: keep them out of the VBS.
if grep -nE '[&<>|^%]' "$HERE/visitor.vbs"; then
  echo "install.sh: visitor.vbs has a character that cmd's echo does not carry" >&2
  exit 1
fi
gx "if exist $V del $V" >/dev/null
# warpnet appends its own redirect: one's own counts only inside parentheses. A closing
# parenthesis outside quotes would end that group, so it is escaped.
while IFS= read -r line; do
  gx "(echo.$line >> $V)" >/dev/null </dev/null
done < <(python3 -c '
import re, sys
for l in open(sys.argv[1]):
    print(re.sub(r"\"[^\"]*\"|\)", lambda m: "^)" if m[0] == ")" else m[0], l.rstrip("\n")))
' "$HERE/visitor.vbs")
gx "cscript //nologo $V"
gx "del $V"
