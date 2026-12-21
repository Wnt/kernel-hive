#!/usr/bin/env bash
# w9x-agent-swap.sh — put the current build of the warpnet exec agent into a RUNNING
# Windows 95/98/NT4/2000 guest, in place of the one its golden carries. No reboot, so the
# curated scene (ICQ signed in, windows placed) survives and a recapture can follow.
#
#   w9x-agent-swap.sh 'GUEST PATH OF THE RUNNING AGENT' TARGET...
#       TARGET is w9x-ui.py's: --station ID | --rig DIR
#   e.g. w9x-agent-swap.sh 'C:\WINDOWS\Start Menu\Programs\StartUp\WARPNET.EXE' --station win98se
#
# How: the helper and the new build ride in on a CD image (the guest's empty CD drive),
# are copied to C:\ through the OLD agent, and one last call through it runs
# wswap.exe (streamhost/guest-agents/win9x/wswap.c), which ends the old process, copies
# the new build over its file and starts it. Proof is the first call the NEW agent
# answers: C:\WSWAP.LOG ends in OK and C:\WNEXEC.000 exists (the per-call output slot
# only the fixed build makes). Then the files are removed and the CD is ejected.
#
# Find the path with:  w9x-ui.py TARGET exec 'dir /s /b c:\warp*.exe'
# Afterwards, on a station:  ssh lab 'checkpoint-guard recapture <station>'
# Run it from a checkout under /data. docs/lab/retronet/EXEC-CHANNEL.md has the rest.
set -euo pipefail

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
case "$REPO" in /data/*) ;; *)
  echo "w9x-agent-swap: run from a checkout under /data (this one is $REPO)" >&2
  exit 2
  ;;
esac
[[ $# -ge 3 ]] || {
  sed -n '2,19p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  exit 2
}
OLD=$1
shift
TARGET=("$@")
AG="$REPO/streamhost/guest-agents"
STAGE=/var/cache/w9x-ui/agent-swap

box() { if [[ -x /usr/sbin/qm ]]; then bash -c "$1"; else ssh -n lab "$1"; fi; }
W() { "$REPO/scripts/dev/w9x-ui.py" "${TARGET[@]}" "$@"; }
# One command through the exec agent; a guest that stops answering must not hang the run.
x() { timeout 150 "$REPO/scripts/dev/w9x-ui.py" "${TARGET[@]}" exec "$1" 2>&1 | tr -d '\r' || true; }

box "set -e; make -C $AG win9x-exec win9x-swap >/dev/null; mkdir -p $STAGE
  cp $AG/win9x/wswap.exe $STAGE/WSWAP.EXE; cp $AG/win9x/warpnet7788.exe $STAGE/WARPNEW.EXE"

x 'ver' | grep -qi 'windows' || {
  echo "w9x-agent-swap: the exec agent does not answer; nothing was changed" >&2
  exit 1
}
if x 'dir C:\WNEXEC.000' | grep -qi 'WNEXEC *\.\{0,1\}000'; then
  echo "the running agent already makes per-call slots (C:\\WNEXEC.000): nothing to do"
  exit 0
fi

W cd "$STAGE/WSWAP.EXE" "$STAGE/WARPNEW.EXE" >/dev/null
sleep 3
CD=""
for L in D E F G; do
  if x "dir $L:\\WSWAP.EXE" | grep -qi 'WSWAP'; then
    CD=$L
    break
  fi
done
[[ -n $CD ]] || {
  W eject >/dev/null || true
  echo "w9x-agent-swap: the guest shows the CD on none of D: to G:; nothing was changed" >&2
  exit 1
}
x "copy $CD:\\WSWAP.EXE C:\\WSWAP.EXE" >/dev/null
x "copy $CD:\\WARPNEW.EXE C:\\WARPNEW.EXE" >/dev/null
x 'dir C:\WARPNEW.EXE' | grep -qi 'WARPNEW' || {
  W eject >/dev/null || true
  echo "w9x-agent-swap: the copy to C:\\ did not land; nothing was changed" >&2
  exit 1
}

# This call's agent is the process being replaced: it ends without a reply.
timeout 40 "$REPO/scripts/dev/w9x-ui.py" "${TARGET[@]}" exec "C:\\WSWAP.EXE \"$OLD\" C:\\WARPNEW.EXE" >/dev/null 2>&1 || true
sleep 4

LOG=$(x 'type C:\WSWAP.LOG')
echo "$LOG" | grep -v '^$'
echo "$LOG" | grep -q '^OK:' || {
  echo "w9x-agent-swap: FAILED, see the log above; the CD is still in the drive" >&2
  exit 1
}
x 'dir C:\WNEXEC.000' | grep -qi 'WNEXEC' || {
  echo "w9x-agent-swap: the agent that answers makes no output slot: it is not the new build" >&2
  exit 1
}
for f in WSWAP.EXE WARPNEW.EXE WSWAP.LOG WNEXEC.OUT; do x "del C:\\$f" >/dev/null; done
W eject >/dev/null
LEFT=$(x 'dir C:\W*.*' | grep -io 'WSWAP *[A-Z]*\|WARPNEW *EXE\|WNEXEC *OUT' | tr -s ' ' '.' | tr '\n' ' ')
echo "new agent running from $OLD"
# WNEXEC.OUT can stay: a program the OLD agent once started still holds it. Nothing uses it now.
[[ -z $LEFT ]] || echo "still in C:\: $LEFT"
