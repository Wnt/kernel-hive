#!/usr/bin/env bash
# Puts the Star's network into its running kiosk: install.sh <build.sh's folder> <ssh command...>
#   e.g. install.sh /data/vms/sandbox/x/xns ssh -i <key> -p 5840 root@127.0.0.1
# The kiosk needs openjdk-17-jre-headless and ghostscript (tiles/star.sh installs them).
# Darkstar reads its settings only when it starts, so restart it afterwards.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILT="$1"
shift
tar -C "$BUILT" -cf - dodo.jar res | "$@" 'mkdir -p /opt/star/xns && tar -C /opt/star/xns --no-same-owner -xf -'
tar -C "$HERE" -cf - chs dodo.properties machines.cfg run laser xns@.service |
  "$@" 'rm -rf /opt/star/xns/chs && tar -C /opt/star/xns --no-same-owner -xf -'
"$@" 'bash -s' <<'REMOTE'
set -e
getent passwd xns >/dev/null || useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin xns
usermod -aG lp xns
chown -R root:root /opt/star/xns
chmod -R u=rwX,go=rX /opt/star/xns
chmod 755 /opt/star/xns/run /opt/star/xns/laser
mv /opt/star/xns/xns@.service /etc/systemd/system/
grep -qx virtio_console /etc/modules || echo virtio_console >>/etc/modules
modprobe virtio_console
echo 'SUBSYSTEM=="virtio-ports", ATTR{name}=="printer", GROUP="lp", MODE="0660"' >/etc/udev/rules.d/60-star-printer.rules
udevadm control --reload
udevadm trigger --subsystem-match=virtio-ports --action=add
# The wire to the emulated Star: Darkstar speaks Dodo's hub protocol itself.
C=/opt/star/run/star.cfg
sed -i '/^HostPacketInterfaceName/d;/^NetHub/d' "$C"
printf '%s\n' 'HostPacketInterfaceName = [[ Dodo-Nethub ]]' 'NetHubHost = 127.0.0.1' 'NetHubPort = 3333' >>"$C"
systemctl daemon-reload
systemctl enable xns@hub xns@dodo
systemctl restart xns@hub xns@dodo
REMOTE
echo "installed"
