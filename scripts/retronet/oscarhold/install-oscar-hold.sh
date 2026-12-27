#!/usr/bin/env bash
# install-oscar-hold.sh — put the relay for sleeping stations into the gateway CT and
# (re)start it. Idempotent; run as root on labhost. A restart ends the ICQ connections
# it holds: those stations need a reset, or OK and Connect in their messenger.
#   ssh lab '/data/kernel-hive/scripts/retronet/oscarhold/install-oscar-hold.sh'
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CT="${RN_VMID:-951}"
UNIT=retronet-oscar-hold.service
pct push "$CT" "$HERE/oscar_hold.py" /opt/ras/oscar_hold.py --perms 755
pct push "$CT" "$HERE/$UNIT" "/etc/systemd/system/$UNIT" --perms 644
pct exec "$CT" -- systemctl daemon-reload
pct exec "$CT" -- systemctl enable "$UNIT"
pct exec "$CT" -- systemctl restart "$UNIT"
sleep 1
pct exec "$CT" -- systemctl is-active "$UNIT"
pct exec "$CT" -- nft list table ip oscar_hold
