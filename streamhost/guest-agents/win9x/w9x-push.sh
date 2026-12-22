#!/bin/bash
# w9x-push.sh — copy host files into a RUNNING Windows 95/98 guest over its
# warpnet exec channel, with no dialog, no reboot and no disk change.
#
#   w9x-push.sh <exec-host> <exec-port> <serve> <guest-dir> <file>...
#
#   <serve>  where the guest fetches from, one of:
#     ct:<vmid>:<ip>:<port>       serve from a container on the guest's LAN —
#                                 live retronet stations: ct:951:10.99.0.2:8099
#                                 (the gateway CT; the server and the files are
#                                 removed again when the push ends)
#     local:<bind>:<guest-ip>:<guest-port>
#                                 serve on labhost at <bind> (host:port); the
#                                 guest reaches it as <guest-ip>:<guest-port>,
#                                 i.e. a slirp `guestfwd=tcp:<guest-ip>:<guest-port>-cmd:nc <host> <port>`
#                                 on a sandbox clone
#
# How: Win9x has no command-line HTTP/TFTP client, its ftp.exe is active mode
# only, and the exec channel cannot write a file: warpnet runs every command as
# `COMSPEC /c <cmd> >C:\WNEXEC.OUT`, and COMMAND.COM honours only the LAST
# stdout redirection, so a caller's own `echo x >> F` lands in WNEXEC.OUT. So
# the first push into a guest bootstraps KFETCH.EXE (kfetch.c, 5 KB, no C
# runtime): it serves KF.HTA, runs `C:\WINDOWS\SYSTEM\MSHTA.EXE http://.../KF.HTA`
# (IE5's HTA host runs it with full trust, no prompt), whose FileSystemObject
# writes a DEBUG.EXE script C:\WINDOWS\KF.SCR; `debug < KF.SCR` writes
# KFETCH.BIN, renamed to C:\WINDOWS\KFETCH.EXE (DEBUG refuses to write .EXE).
# Every file after that is one `KFETCH ip port /NAME dest` over HTTP. KFETCH
# stays in C:\WINDOWS so the next push skips the bootstrap: delete it before
# a recapture if the checkpoint should not carry it.
#
# Runs on labhost (needs /root/gexec.py, i686-w64-mingw32-gcc, python3, pct for
# ct:). Guest paths must be 8.3 (no spaces); a file named PRN.*, CON.*, AUX.*,
# NUL.*, LPTn.* or COMn.* never lands (DOS sends it to the device). Each exec
# ends with warpnet's display reset (docs/lab/retronet/EXEC-CHANNEL.md), so the
# screen flickers once per command; the bootstrap is about 10 commands, each
# file one more. Proven: win98se (10 files, about 30 s).
set -euo pipefail
[ $# -ge 5 ] || {
  sed -n '2,36p' "$0"
  exit 1
}
H=$1 P=$2 SERVE=$3 GDIR=$4
shift 4
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
STOP=""
# shellcheck disable=SC2317,SC2329  # called via trap
cleanup() {
  [ -n "$STOP" ] && eval "$STOP" || true
  rm -rf "$TMP"
}
trap cleanup EXIT

gx() { # gx <cmd> — run one COMMAND.COM line in the guest, print its stdout
  GEXEC_HOST=$H timeout 120 python3 /root/gexec.py "$P" "$1"
}

# ---- 1. serve the files -----------------------------------------------------
mkdir -p "$TMP/www"
for f in "$@"; do cp "$f" "$TMP/www/$(basename "$f" | tr '[:lower:]' '[:upper:]')"; done

# ---- 2. KFETCH.EXE in the guest (bootstrap once) ----------------------------
NEED_KF=0
gx 'dir C:\WINDOWS\KFETCH.EXE' | grep -qi 'KFETCH  *EXE' || NEED_KF=1
if [ $NEED_KF = 1 ]; then
  i686-w64-mingw32-gcc -Os -s -march=pentium -mtune=pentium -fno-builtin \
    -fno-stack-protector -mconsole -nostdlib -Wl,-e,_kmain -Wl,--no-insert-timestamp \
    -o "$TMP/KFETCH.EXE" "$HERE/kfetch.c" -lwsock32 -luser32 -lkernel32
  # The exec channel cannot write a file itself: warpnet appends its own
  # `>WNEXEC.OUT`, and COMMAND.COM honours only the LAST stdout redirection, so
  # `echo x>>F` never reaches F. `<` works. So an HTA (mshta.exe, IE5, runs
  # with full trust, no prompt) writes a DEBUG.EXE script with the Scripting
  # FileSystemObject; `debug < script` then writes the binary. DEBUG will not
  # write a .EXE, so it writes .BIN and we rename.
  python3 - "$TMP/KFETCH.EXE" >"$TMP/www/KF.HTA" <<'PY'
import sys
b = open(sys.argv[1], "rb").read()
lines = ["n C:\\WINDOWS\\KFETCH.BIN", "f 100 L%X 0" % len(b)]
for o in range(0, len(b), 16):
    row = b[o:o + 16]
    if any(row):
        lines.append("e %X %s" % (0x100 + o, " ".join("%02X" % c for c in row)))
lines += ["r cx", "%X" % len(b), "w", "q"]
print('<html><head><hta:application showintaskbar="no" windowstate="minimize"/></head><body><script>')
print('var f=new ActiveXObject("Scripting.FileSystemObject").CreateTextFile("C:\\\\WINDOWS\\\\KF.SCR",true);')
for l in lines:
    print('f.WriteLine("%s");' % l.replace("\\", "\\\\"))
print('f.Close();window.close();</script></body></html>')
PY
fi
case "$SERVE" in
  ct:*)
    IFS=: read -r _ CT IP PORT <<<"$SERVE"
    D=/tmp/w9x-push.$$
    pct exec "$CT" -- mkdir -p "$D"
    for f in "$TMP"/www/*; do pct push "$CT" "$f" "$D/$(basename "$f")"; done
    pct exec "$CT" -- sh -c "cd $D && nohup python3 -m http.server $PORT --bind $IP >/dev/null 2>&1 & echo \$! > $D.pid"
    STOP="pct exec $CT -- sh -c 'kill \$(cat $D.pid); rm -rf $D $D.pid'"
    ;;
  local:*)
    IFS=: read -r _ BH BP IP PORT <<<"$SERVE"
    (cd "$TMP/www" && exec python3 -m http.server "$BP" --bind "$BH" >/dev/null 2>&1) &
    STOP="kill $!"
    ;;
  *)
    echo "w9x-push: bad <serve> $SERVE" >&2
    exit 1
    ;;
esac
sleep 1
if [ $NEED_KF = 1 ]; then
  echo "w9x-push: bootstrapping KFETCH.EXE ($(stat -c %s "$TMP/KFETCH.EXE") bytes) via mshta + DEBUG"
  gx 'del C:\WINDOWS\KF.SCR' >/dev/null || true
  gx "C:\WINDOWS\SYSTEM\MSHTA.EXE http://$IP:$PORT/KF.HTA" >/dev/null
  # mshta is a GUI app: COMMAND.COM does not wait for it
  for _ in $(seq 1 30); do
    gx 'dir C:\WINDOWS\KF.SCR' | grep -qi 'KF  *SCR' && break
    sleep 1
  done
  sleep 2 # let the HTA finish writing and close
  gx 'debug < C:\WINDOWS\KF.SCR' >/dev/null
  gx 'del C:\WINDOWS\KF.SCR' >/dev/null
  gx 'ren C:\WINDOWS\KFETCH.BIN KFETCH.EXE' >/dev/null
  want=$(stat -c %s "$TMP/KFETCH.EXE")
  gx 'dir C:\WINDOWS\KFETCH.EXE' | tr -d , | grep -q "KFETCH  *EXE  *$want " ||
    {
      echo "w9x-push: KFETCH.EXE bootstrap failed (size mismatch)" >&2
      exit 1
    }
  rm -f "$TMP/www/KF.HTA"
fi

# ---- 3. fetch ---------------------------------------------------------------
gx "mkdir $GDIR" >/dev/null || true
rc=0
for f in "$TMP"/www/*; do
  n=$(basename "$f")
  out=$(gx "C:\\WINDOWS\\KFETCH.EXE $IP $PORT /$n $GDIR\\$n")
  echo "$out" | tr -d '\r'
  echo "$out" | grep -q "kfetch: $(stat -c %s "$f") bytes" || {
    echo "w9x-push: $n FAILED" >&2
    rc=1
  }
done
exit $rc
