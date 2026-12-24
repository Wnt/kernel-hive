#!/usr/bin/env bash
# install-bridge.sh — put a freshly built bridge binary + unit + env live on the box.
#
# Runs ON labhost (root). Usage:
#   install-bridge.sh <path-to-new-binary> [<repo-root>]
#   install-bridge.sh --rollback <stamp>    the binary + unit a run backed up
#
# Install scripts/host/kh-media-egress.sh first: it writes networks.env, which
# this script and the unit read.
#
# What it does, in order, and stops at the first failure:
#   1. resolves the public address from registry/local.env SH_GALLERY_HOST
#      (falls back to an already-present /etc/osgallery-webrtc/bridge.env),
#      writes /etc/osgallery-webrtc/bridge.env (0640, root) — box state, never
#      committed (AGENTS.md rule 1);
#   2. backs up the live binary and unit with a timestamp, installs the new
#      binary;
#   3. installs the shared socket directory (tmpfiles.d), the unit and its
#      peers.conf drop-in, daemon-reload, restarts the bridge;
#   4. proves it: ss -lun must show the bridge's -udp-port, /healthz must
#      answer, and the station feeds must be back.
# The restart drops every open WebRTC peer (the fallback transport only);
# WebTransport stations are untouched, and the stations' input sockets stay.
set -euo pipefail
repo="${2:-/data/vms/streamhost}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
unit=osgallery-webrtc-bridge.service
unit_src="$here/$unit"
unit_live="/etc/systemd/system/$unit"
live_bin=/data/vms/streamhost/webrtc/bin/osgallery-webrtc-bridge
env_dir=/etc/osgallery-webrtc
env_file=$env_dir/bridge.env
net_file=$env_dir/networks.env
stamp="$(date -u +%Y%m%dT%H%M%SZ)"

if [ "${1:-}" = --rollback ]; then
  old="${2:?usage: install-bridge.sh --rollback <stamp>}"
  for f in "$live_bin.bak-$old" "$env_dir/$unit.bak-$old"; do
    [ -f "$f" ] || {
      echo "install-bridge: no backup $f" >&2
      exit 2
    }
  done
  systemctl stop "$unit"
  # The link is this version's; the previous bridge binds a socket there.
  rm -f /etc/tmpfiles.d/osgallery-webrtc.conf "$unit_live.d/peers.conf"
  [ ! -L /run/osgallery-webrtc/feeds.sock ] || rm -f /run/osgallery-webrtc/feeds.sock
  install -m 0755 "$live_bin.bak-$old" "$live_bin"
  install -m 0644 "$env_dir/$unit.bak-$old" "$unit_live"
  systemctl daemon-reload
  systemctl start "$unit"
  sleep 3
  curl -fsS http://127.0.0.1:18080/healthz >/dev/null
  echo "install-bridge: rolled back to $old"
  exit 0
fi

new_bin="${1:?usage: install-bridge.sh <new-binary> [repo-root]}"
[ -x "$new_bin" ] || {
  echo "install-bridge: $new_bin is not executable" >&2
  exit 2
}
udp_port="$(sed -n 's/^ *-udp-port \([0-9]*\).*/\1/p' "$unit_src")"
[ -n "$udp_port" ] || {
  echo "install-bridge: no -udp-port in $unit_src" >&2
  exit 2
}
[ -r "$net_file" ] || {
  echo "install-bridge: $net_file is missing; run scripts/host/kh-media-egress.sh install" >&2
  exit 2
}
LAN_NET="" TUNNEL_NET=""
# shellcheck disable=SC1090
. "$net_file"

# 1. the public address
public_ip=""
if [ -r "$repo/registry/local.env" ]; then
  host="$(sed -n 's/^SH_GALLERY_HOST=//p' "$repo/registry/local.env" | tail -1)"
  if [ -n "$host" ] && [ "$host" != "gallery.example.com" ]; then
    public_ip="$(getent ahostsv4 "$host" | awk 'NR==1{print $1}')"
  fi
fi
if [ -z "$public_ip" ] && [ -r "$env_file" ]; then
  public_ip="$(sed -n 's/^WEBRTC_PUBLIC_IP=//p' "$env_file" | tail -1)"
fi
[ -n "$public_ip" ] || {
  echo "install-bridge: cannot resolve the public address (SH_GALLERY_HOST in $repo/registry/local.env)" >&2
  exit 3
}
install -d -m 0755 "$env_dir"
umask 027
printf '# written by install-bridge.sh %s from SH_GALLERY_HOST; never commit\nWEBRTC_PUBLIC_IP=%s\n' "$stamp" "$public_ip" >"$env_file.tmp"
mv "$env_file.tmp" "$env_file"

# 2. binary, with a timestamped backup of what was live
if [ -f "$live_bin" ]; then
  cp -p "$live_bin" "$live_bin.bak-$stamp"
  echo "install-bridge: backed up $live_bin -> $live_bin.bak-$stamp"
fi
install -m 0755 "$new_bin" "$live_bin"

# 3. socket directory, unit, peers
if [ -f "$unit_live" ]; then
  cp -p "$unit_live" "$env_dir/$unit.bak-$stamp"
  echo "install-bridge: backed up $unit_live -> $env_dir/$unit.bak-$stamp"
fi
install -m 0644 "$unit_src" "$unit_live"
install -d -m 0755 "$unit_live.d"
printf '# written by install-bridge.sh; box state, never commit\n[Service]\nIPAddressAllow=%s %s\n' \
  "$LAN_NET" "$TUNNEL_NET" >"$unit_live.d/peers.conf"
chmod 0644 "$unit_live.d/peers.conf"
# Reload BEFORE the restart: the previous unit removed the shared directory,
# and every station's input socket in it, when it stopped.
systemctl daemon-reload
systemctl stop "$unit"
install -m 0644 "$here/tmpfiles-osgallery-webrtc.conf" /etc/tmpfiles.d/osgallery-webrtc.conf
systemd-tmpfiles --create /etc/tmpfiles.d/osgallery-webrtc.conf
systemctl start "$unit"

# 4. proof
sleep 3
# Read ss to its end: grep -q would end the pipe early, which pipefail reports as a failure.
if [ "$(ss -lun | grep -c ":$udp_port ")" -eq 0 ]; then
  echo "install-bridge: bridge is NOT listening on udp/$udp_port" >&2
  systemctl --no-pager status osgallery-webrtc-bridge.service | tail -15 >&2
  exit 4
fi
feeds="$(curl -fsS http://127.0.0.1:18080/healthz | { grep -o '"feed":true' || true; } | wc -l)"
[ "$feeds" -gt 0 ] || {
  echo "install-bridge: no station feed reached the bridge" >&2
  exit 4
}
inputs="$(find /run/osgallery-webrtc -name 'input-*.sock' | wc -l)"
echo "install-bridge: undo with: $0 --rollback $stamp"
echo "install-bridge: live on udp/$udp_port, public candidate from ${public_ip%.*.*}.x.x, $feeds station feeds, $inputs input sockets"
