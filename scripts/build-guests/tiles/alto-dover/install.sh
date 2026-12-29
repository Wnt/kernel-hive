#!/usr/bin/env bash
# Puts the print server and its Dover into the Alto's running kiosk, and the Alto on a wire to it:
#   install.sh <folder with server/ and the two packs> <ssh command...>
# ContrAlto reads its settings only when it starts, so restart the kiosk afterwards.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILT="$1"
shift
"$@" 'rm -rf /opt/bridge/alto/dover && mkdir -p /opt/bridge/alto/dover'
tar -C "$BUILT" -cf - server spruce-server-dp0.dsk spruce-server-dp1.dsk |
  "$@" 'tar -C /opt/bridge/alto/dover --no-same-owner -xf -'
tar -C "$HERE" -cf - spruce.cfg start.script dover.service 60-dover.rules |
  "$@" 'tar -C /opt/bridge/alto/dover --no-same-owner -xf -'
"$@" 'bash -s' <<'REMOTE'
set -e
cd /opt/bridge/alto/dover
getent passwd dover >/dev/null || useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin dover
chown -R root:root .
chmod -R u=rwX,go=rX .
chmod 755 server/DoverServer
mv dover.service /etc/systemd/system/
mv 60-dover.rules /etc/udev/rules.d/
grep -qx virtio_console /etc/modules || echo virtio_console >>/etc/modules
modprobe virtio_console
udevadm control --reload
udevadm trigger --subsystem-match=virtio-ports --action=add
systemctl daemon-reload
systemctl enable dover
systemctl restart dover
REMOTE
echo "installed"
