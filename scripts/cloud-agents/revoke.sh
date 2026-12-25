#!/bin/bash
# revoke.sh — cut every cloud agent off, and leave the public gallery up.
#
# Both share one forwarder-agent, so stopping that unit is NOT a revocation: it
# takes the gallery off the internet. And stopping the ssh endpoint alone leaves
# open sessions running, because an ssh session outlives its listener. So:
#   1. no key opens a new session            (authorized_keys emptied)
#   2. the sessions that are open end        (only those that came in on :2222)
#   3. the public port closes                (its entry leaves FORWARDER_TUNNELS;
#                                             the agent restarts, the gallery is
#                                             away for a few seconds)
#   4. the endpoint stays off after a reboot
#
# RUN IT (from CT950 or a workstation on the LAN, never through the tunnel):
#   ssh lab 'bash -s' < scripts/cloud-agents/revoke.sh
# Undo: run install-box-endpoint.sh again, with a new key.
set -euo pipefail

SSH_DIR="${CA_SSH_DIR:-/etc/cloud-agent-ssh}"
AGENT_ENV="${CA_AGENT_ENV:-/etc/forwarder-agent/agent.env}"
AGENT_UNIT_FILE="${CA_AGENT_UNIT_FILE:-/etc/systemd/system/forwarder-agent.service}"
SSHD_PORT="${CA_SSHD_PORT:-2222}"
TUNNEL_ID="${CA_TUNNEL_ID:-labssh}"

case "${SSH_CONNECTION:-}" in
  *" 127.0.0.1 $SSHD_PORT")
    echo "revoke: this session came in through the tunnel and would end itself; run it from the LAN" >&2
    exit 1
    ;;
esac

echo "== 1. keys"
: >"$SSH_DIR/authorized_keys"
echo "   none left in $SSH_DIR/authorized_keys"

echo "== 2. open sessions on :$SSHD_PORT"
session_pids() {
  ss -Htnp state established "( sport = :$SSHD_PORT )" | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -un || true
}
for pid in $(session_pids); do
  # A login has a scope of its own, with everything it started inside.
  scope="$(grep -o 'session-[a-z0-9]*\.scope' "/proc/$pid/cgroup" 2>/dev/null | head -n 1 || true)"
  if [ -n "$scope" ]; then
    echo "   ending $scope"
    systemctl stop "$scope"
  elif [ -d "/proc/$pid" ]; then
    echo "   ending pid $pid"
    kill "$pid" || true
  fi
done

echo "== 3. public port"
tunnels="$(sed -n 's/^FORWARDER_TUNNELS=//p' "$AGENT_ENV")"
kept="$(tr ',' '\n' <<<"$tunnels" | grep -v "^$TUNNEL_ID:" | paste -sd, - || true)"
# The agent must neither stop with the endpoint (an older install said Requires=)
# nor start it again at boot (Wants=). The installer writes the line back.
sed -i -e '/^Requires=sshd-cloud-agent\.service$/d' \
  -e 's/^\(Wants=.*\) sshd-cloud-agent\.service$/\1/' "$AGENT_UNIT_FILE"
if [ -n "$kept" ]; then
  sed -i "s|^FORWARDER_TUNNELS=.*|FORWARDER_TUNNELS=$kept|" "$AGENT_ENV"
  echo "   kept: $kept"
  systemctl daemon-reload
  systemctl restart forwarder-agent
else
  echo "   no other tunnel here; the agent is stopped"
  systemctl daemon-reload
  systemctl disable --now forwarder-agent
fi

echo "== 4. endpoint"
systemctl disable --now sshd-cloud-agent

echo "== check"
rc=0
if ss -Hltn "( sport = :$SSHD_PORT )" | grep -q .; then
  echo "   FAIL: something still listens on :$SSHD_PORT"
  rc=1
fi
if [ -n "$(session_pids)" ]; then
  echo "   FAIL: a session on :$SSHD_PORT is still open"
  rc=1
fi
if [ -n "$kept" ] && ! systemctl is-active --quiet forwarder-agent; then
  echo "   FAIL: forwarder-agent is not running, the gallery is not public"
  rc=1
fi
[ "$rc" = 0 ] && echo "   done. Now open the public gallery once in a browser."
exit "$rc"
