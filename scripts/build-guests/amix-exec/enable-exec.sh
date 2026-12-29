#!/usr/bin/env bash
# enable-exec.sh: puts `labctl exec` (exec_kind sh_tcp) into Amiga UNIX, station amix.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a rig: FS-UAE on a copy of the golden disk, with its own Xvfb and
# network namespace, a second `--uae_slirp_redir=tcp:$PORT:7788:10.0.2.15`, and the desktop just
# up, so that the xterm's root shell has the keyboard. Never the station's own launcher
# (docs/guests/amix.md, BAKE RULE). It types the guest half and an inetd line, asks the channel
# for an answer, and halts the guest. When the screen is empty, end FS-UAE and keep the disk.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
: "${DISPLAY:?the Xvfb of the rig}"
PORT="${PORT:?the forward to port 7788 of the guest}"
LOCAL_ENV="${LABCTL_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
KH_EXEC_TOKEN="$(sed -n 's/^EXEC_TOKEN_AMIX=//p' "$LOCAL_ENV" | head -1)"
[ -n "$KH_EXEC_TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_AMIX in $LOCAL_ENV" >&2
  exit 1
}
export KH_EXEC_TOKEN

type_lines() {
  local line
  while IFS= read -r line; do
    xdotool type --delay 90 -- "$line"
    xdotool key Return
    sleep 0.6
  done
}

{
  echo "cat >/etc/kh-exec <<'EOT'"
  grep -v '^#[^!]' "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh" | sed "s/@TOKEN@/$KH_EXEC_TOKEN/"
  cat <<'EOF'
EOT
chown root /etc/kh-exec; chmod 700 /etc/kh-exec
echo 'khexec 7788/tcp' >>/etc/inet/services
echo 'khexec stream tcp nowait root /etc/kh-exec kh-exec' >>/etc/inet/inetd.conf
clear
kill -1 `ps -ef | grep sbin/inetd | grep -v grep | awk '{print $2}'`
EOF
} | type_lines
sleep 4
python3 "$ROOT/scripts/labctl.d/shexec.py" --timeout 30 127.0.0.1 "$PORT" 'uname -a; ls -l /etc/kh-exec'
echo '/sbin/shutdown -y -g0 -i0' | type_lines
echo "enable-exec: amix answers and is halting"
