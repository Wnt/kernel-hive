#!/bin/bash
# rn-netns.sh — the network namespace the hpm477 unit runs in.
#
# The printer's QEMU and its front end need two things from a network: the printer's own
# segment (vmbr-rn), and a loopback port the gallery server can ask. This gives them just
# that: a namespace of their own, so labhost's loopback, the LAN and every route labhost
# has are not there at all.
#
#   vmbr-rn ── $UPLINK ═veth═ up0 ┐
#                                 ├─ br0 ($FRONT_IP: the front end, the phone book)
#              the printer ─ tap0 ┘
#
# `tap0` belongs to the unit's user, which attaches to it without a capability. In here the
# printer's hardware address is fixed: a permanent neighbour entry on br0 and a static
# forwarding entry on tap0, so what the front end asks the printer only the printer answers.
#
# The root end `$UPLINK` keeps the name the persistent tap had. rn-tapnet.sh (called next by
# the launcher) enslaves it to vmbr-rn and installs the guard chains; a launcher from before
# this file finds a link that is no tap of the user's and makes the tap again.
#
# Everything is made anew on every launch, so nothing drifts and nothing has to be repaired.
# RN_NS_UPLINK= (empty) makes the namespace without an uplink: a rig on the station's own
# address that the retronet never sees.
#
#   rn-netns.sh up | down | show
set -euo pipefail

NS="${RN_NS:-kh-hpm477}"
UPLINK="${RN_NS_UPLINK-hpm477rn0}"
TAP="${RN_NS_TAP:-tap0}"
TAP_USER="${RN_TAP_USER:-hpemu}"
FRONT_IP="${RN_NS_FRONT_IP:-10.99.0.250}"
FRONT_MAC="${RN_NS_FRONT_MAC:-02:00:00:00:00:fa}" # locally administered, made up; no guest has it
UNIT_IP="${RN_TAP_GUEST_IP:-10.99.0.50}"
# The printer's MAC, from the same line of the box's local.env rn-tapnet.sh reads.
UNIT_MAC="${RN_TAP_GUEST_MAC:-$(sed -n 's/^[[:space:]]*RN_HPM477_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1 | tr -d '\042\047')}"

die() {
  echo "rn-netns: $*" >&2
  exit 1
}
[ "$(id -u)" = 0 ] || die "must run as root"
case "$NS$UPLINK$TAP" in *[!a-zA-Z0-9_-]*) die "bad name" ;; esac

inside() { ip netns exec "$NS" "$@"; }

down() {
  [ -z "$UPLINK" ] || ip link del dev "$UPLINK" 2>/dev/null || true
  ip netns del "$NS" 2>/dev/null || true
}

up() {
  down
  ip netns add "$NS"
  inside sysctl -qw net.ipv4.ip_forward=0 \
    net.ipv6.conf.all.disable_ipv6=1 net.ipv6.conf.default.disable_ipv6=1
  ip -n "$NS" link set lo up
  ip -n "$NS" link add br0 address "$FRONT_MAC" type bridge stp_state 0 forward_delay 0 mcast_snooping 0
  inside ip tuntap add dev "$TAP" mode tap user "$TAP_USER"
  ip -n "$NS" link set "$TAP" master br0 up
  if [ -n "$UPLINK" ]; then
    ip link add "$UPLINK" type veth peer name up0 netns "$NS"
    ip -n "$NS" link set up0 master br0 up
  fi
  ip -n "$NS" addr add "$FRONT_IP/24" dev br0
  ip -n "$NS" link set br0 up
  if [ -n "$UNIT_MAC" ]; then
    bridge -n "$NS" fdb replace "$UNIT_MAC" dev "$TAP" master static
    ip -n "$NS" neigh replace "$UNIT_IP" lladdr "$UNIT_MAC" dev br0 nud permanent
  else
    echo "rn-netns: no RN_HPM477_MAC in local.env: the printer's address is not fixed" >&2
  fi
  # Read back: the only route is the segment itself.
  [ "$(ip -n "$NS" -4 route show | wc -l)" = 1 ] && [ -z "$(ip -n "$NS" route show default)" ] ||
    die "$NS has a route besides its own segment"
  echo "rn-netns: up: $NS, front end $FRONT_IP, uplink ${UPLINK:-none}"
}

show() {
  ip -n "$NS" -br addr
  ip -n "$NS" route
  ip -n "$NS" neigh
  bridge -n "$NS" fdb show br br0
}

case "${1:-}" in
  up) up ;;
  down) down ;;
  show) show ;;
  *)
    echo "usage: $0 up|down|show" >&2
    exit 2
    ;;
esac
