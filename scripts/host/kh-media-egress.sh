#!/usr/bin/env bash
# kh-media-egress.sh — the box's media ports answer, they never call.
#
# Every visitor stream uses one UDP port range on labhost (54080-54511: the
# streamhost QUIC listeners and the WebRTC bridge). The browser always sends
# first, so labhost only ever has replies to send from these ports, and only
# to the edge tunnel or the box's own LAN. This installs that as an nftables
# output rule in its own table; nothing else on the box is touched.
#
# RUNS ON labhost, AS ROOT.
#   kh-media-egress.sh install   write the config, install + start the unit
#   kh-media-egress.sh apply     (re)load the table; what the unit runs
#   kh-media-egress.sh rules     print the table apply would load
#   kh-media-egress.sh status    the live table with its drop counter
#   kh-media-egress.sh remove    unload the table
#
# The two networks are box state, read from the box's interfaces at install
# time into /etc/osgallery-webrtc/networks.env (never committed). The WebRTC
# bridge's installer reads the same file.
set -euo pipefail

# MUST equal ports.publicRelayLow-publicRelayHigh in registry/registry-v1.json;
# scripts/stations-registry.py checks it.
MEDIA_RANGE_DEFAULT="54080-54511"
RANGE="$MEDIA_RANGE_DEFAULT"
TABLE=kh_media_egress
CONF="${KH_MEDIA_NETWORKS:-/etc/osgallery-webrtc/networks.env}"
BIN=/usr/local/sbin/kh-media-egress
UNIT=kh-media-egress.service
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

die() {
  echo "kh-media-egress: $*" >&2
  exit 1
}

# The network directly attached to an interface, e.g. 192.0.2.0/24.
attached_net() {
  ip -4 route show dev "$1" proto kernel scope link | awk 'NR == 1 { print $1 }'
}

write_config() {
  local lan_if tunnel_if="${TUNNEL_IF:-wg0}" lan_net tunnel_net
  lan_if="${LAN_IF:-$(ip -4 route show default | awk 'NR == 1 { for (i = 1; i < NF; i++) if ($i == "dev") print $(i + 1) }')}"
  [ -n "$lan_if" ] || die "no default route; set LAN_IF"
  lan_net="$(attached_net "$lan_if")"
  tunnel_net="$(attached_net "$tunnel_if")"
  [ -n "$lan_net" ] || die "no IPv4 network on $lan_if"
  [ -n "$tunnel_net" ] || die "no IPv4 network on $tunnel_if"
  install -d -m 0755 "$(dirname "$CONF")"
  (
    umask 027
    printf '# written by kh-media-egress.sh install; box state, never commit\nLAN_IF=%s\nLAN_NET=%s\nTUNNEL_IF=%s\nTUNNEL_NET=%s\n' \
      "$lan_if" "$lan_net" "$tunnel_if" "$tunnel_net" >"$CONF.tmp"
  )
  mv "$CONF.tmp" "$CONF"
}

rules() {
  [ -r "$CONF" ] || die "$CONF is missing; run: kh-media-egress.sh install"
  # shellcheck disable=SC1090
  . "$CONF"
  # The first two lines make the load idempotent; nft applies it all at once.
  cat <<RULES
table inet $TABLE
delete table inet $TABLE
table inet $TABLE {
  chain output {
    type filter hook output priority filter; policy accept;
    udp sport $RANGE jump media
  }
  chain media {
    oifname "lo" ct direction reply accept
    oifname "${TUNNEL_IF:?}" ip daddr ${TUNNEL_NET:?} ct direction reply accept
    oifname "${LAN_IF:?}" ip daddr ${LAN_NET:?} ct direction reply accept
    counter drop
  }
}
RULES
}

# Keep the kernel from handing a media port to some other program's outgoing
# socket (DNS, NTP), which the table would then silence.
reserve_ports() {
  local key=net.ipv4.ip_local_reserved_ports current
  current="$(sysctl -n "$key")"
  case ",$current," in
    *",$RANGE,"*) ;;
    *) sysctl -qw "$key=${current:+$current,}$RANGE" ;;
  esac
}

apply() {
  local text
  text="$(rules)"
  reserve_ports
  nft -f - <<<"$text"
}

case "${1:-}" in
  install)
    write_config
    rules | nft -c -f -
    install -m 0755 "$HERE/kh-media-egress.sh" "$BIN"
    install -m 0644 "$HERE/$UNIT" "/etc/systemd/system/$UNIT"
    systemctl daemon-reload
    systemctl enable "$UNIT"
    systemctl reload-or-restart "$UNIT"
    "$BIN" status
    ;;
  apply) apply ;;
  rules) rules ;;
  status) nft list table inet "$TABLE" ;;
  remove) nft delete table inet "$TABLE" ;;
  *)
    sed -n '2,20p' "$0"
    exit 2
    ;;
esac
