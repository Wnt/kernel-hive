#!/bin/bash
# rn-tapnet.sh — the w2kalpha station's link onto the retronet bridge vmbr-rn.
#
# es40 opens a tap, w2kalpha-g, in a network namespace of its own; kh-emu-netns
# makes that namespace and the veth pair out of it. w2kalpha-h is labhost's end of
# the pair, and the one thing this script handles:
#
#   guest - w2kalpha-g - (bridge) - up0  ==veth==  w2kalpha-h - vmbr-rn
#           '--- namespace w2kalpha-rn ---'
#
# So the guest is on real L2 with the gateway CT (10.99.0.2) and nothing of its
# emulator is in labhost's own network.
#
# BEFORE the retronet swap this NIC was HOST-ONLY: x11-runtime.sh put a
# 172.31.64.1/30 address on w2kalpha-h and the guest held the static 172.31.64.2,
# reachable only from this box (the telnet exec channel rode it). The swap drops
# that host-only /30 and re-homes w2kalpha-h onto vmbr-rn — the guest is now a
# retronet host on DHCP (reserved 10.99.0.17), and the telnet exec channel rides
# the new address. `up` tears down the old /30 so a relaunch converges cleanly.
#
# Containment is layered and does NOT depend on any one thing:
#
#   1. TOPOLOGY. w2kalpha-h is enslaved ONLY to vmbr-rn, a bridge with
#      `bridge-ports none` and NO uplink. The guest is never on the LAN's L2.
#   2. ROUTING. The guest's DHCP lease carries NO option 3 (router), so the
#      guest gets no default route and its own stack cannot form a packet to
#      anything off 10.99.0.0/24. labhost's `retronet-fw` FORWARD chain drops
#      any vmbr-rn traffic that tries to route THROUGH the box regardless.
#   3. FILTER. This station's own fail-closed INPUT chain (below), scoped to the
#      guest's source IP, drops every NEW connection the guest starts toward
#      labhost — the gallery on 10.99.0.1:8443, sshd, anything bound to the
#      bridge address 10.99.0.1 — while letting ESTABLISHED,RELATED replies
#      through. w2kalpha's exec channel is telnet that LABHOST opens to the
#      guest (labhost -> 10.99.0.17:23), so the guest only ever REPLIES toward
#      labhost (ESTABLISHED, allowed); every NEW flow it initiates is dropped.
#      Intra-bridge traffic (guest -> CT 10.99.0.2 for DHCP/DNS/web) is pure L2
#      with bridge-nf-call-iptables=0, so it never touches these chains and is
#      always allowed — the retronet reaching the retronet.
#
# `up` runs from x11-runtime.sh on EVERY launch, after kh-emu-netns and before
# es40, so the link survives a station relaunch and a host reboot without a
# separate systemd unit. It stays when es40 stops (the guard chain then simply
# contains a guest that is not there). `down` is for teardown by hand.
#
#   rn-tapnet.sh up          enslave w2kalpha-h to vmbr-rn + guard
#   rn-tapnet.sh down        remove guard + delete the veth
#   rn-tapnet.sh show        current state
set -u

NIC_H="${RN_TAP_IF_H:-w2kalpha-h}" # bridge-port end, enslaved to vmbr-rn
BRIDGE="${RN_TAP_BRIDGE:-vmbr-rn}"
# The guest's reserved DHCP address on vmbr-rn. The guard chain is scoped to it,
# so the filter follows the guest, never the whole bridge.
GUEST_IP="${RN_TAP_GUEST_IP:-10.99.0.17}"
IN_CHAIN="W2KALPHARN-IN"
# The pre-swap HOST-ONLY wiring this station used to install, torn down by `up`:
# a /30 address on the host end (never a NAT rule — w2kalpha was host-only, never
# had a WAN path).
OLD_HOSTONLY_ADDR="172.31.64.1/30"
# Seconds to wait for the xtables lock: a lost race would bring the link up with
# NO fail-closed rules while every message still says "up", which is why
# install_rules is read back by verify_rules.
IPT_WAIT="${RN_TAP_IPT_WAIT:-15}"

msg() { echo "rn-tapnet: $*"; }
die() {
  echo "rn-tapnet: $*" >&2
  exit 1
}

# Fail-closed filter: the guest may talk to labhost ONLY as the reply side of a
# connection labhost opened (the telnet exec channel labhost dials on :23). Every
# NEW flow the guest itself initiates toward labhost is dropped. Rebuilt from
# empty each call.
install_rules() {
  iptables -w "$IPT_WAIT" -N "$IN_CHAIN" 2>/dev/null || true
  iptables -w "$IPT_WAIT" -F "$IN_CHAIN"
  iptables -w "$IPT_WAIT" -A "$IN_CHAIN" -m conntrack --ctstate ESTABLISHED,RELATED -j RETURN
  # everything else the guest initiates toward labhost — gallery :8443, ssh :22,
  # any 0.0.0.0 listener reachable via the bridge address — is refused.
  iptables -w "$IPT_WAIT" -A "$IN_CHAIN" -j DROP
  # Hook the guest's source IP into INPUT, ABOVE retronet-fw's RETRONET-IN so the
  # scoped DROP wins over its blanket `-d 10.99.0.1 -j RETURN`. Re-inserted at 1
  # on every launch, which keeps it above the boot-time RETRONET-IN.
  while iptables -w "$IPT_WAIT" -D INPUT -i "$BRIDGE" -s "$GUEST_IP" -j "$IN_CHAIN" 2>/dev/null; do :; done
  iptables -w "$IPT_WAIT" -I INPUT 1 -i "$BRIDGE" -s "$GUEST_IP" -j "$IN_CHAIN"
}

# Read the isolation back out of the kernel: install_rules cannot be trusted to
# have worked just because it ran (lock contention, a ruleset reload underneath).
verify_rules() {
  local s
  s="$(iptables -w "$IPT_WAIT" -S 2>/dev/null)" || return 1
  grep -qx -- "-A INPUT -s $GUEST_IP/32 -i $BRIDGE -j $IN_CHAIN" <<<"$s" || return 1
  grep -qx -- "-A $IN_CHAIN -m conntrack --ctstate RELATED,ESTABLISHED -j RETURN" <<<"$s" || return 1
  grep -qx -- "-A $IN_CHAIN -j DROP" <<<"$s" || return 1
}

remove_rules() {
  while iptables -w "$IPT_WAIT" -D INPUT -i "$BRIDGE" -s "$GUEST_IP" -j "$IN_CHAIN" 2>/dev/null; do :; done
  iptables -w "$IPT_WAIT" -F "$IN_CHAIN" 2>/dev/null || true
  iptables -w "$IPT_WAIT" -X "$IN_CHAIN" 2>/dev/null || true
}

# Tear down the pre-retronet HOST-ONLY path: the /30 address on the host end.
# Idempotent, and safe to run when it was never there. w2kalpha never had a
# MASQUERADE/WAN rule (it was host-only, not NAT'd), so there is none to remove.
remove_old_hostonly() {
  ip addr flush dev "$NIC_H" 2>/dev/null || true
}

# Turn off IPv6 and router discovery on one interface, and read both back. A
# kernel without IPv6 has nothing to turn off.
no_ipv6() {
  local d="/proc/sys/net/ipv6/conf/$1"
  [ -d /proc/sys/net/ipv6 ] || return 0
  sysctl -qw "net.ipv6.conf.$1.accept_ra=0" "net.ipv6.conf.$1.disable_ipv6=1" || return 1
  [ "$(cat "$d/accept_ra")" = 0 ] && [ "$(cat "$d/disable_ipv6")" = 1 ]
}

do_up() {
  [ "$(id -u)" = 0 ] || die "must run as root"
  case "$NIC_H" in
    *[!a-zA-Z0-9_-]* | '') die "invalid interface name: $NIC_H" ;;
  esac
  [ "${#NIC_H}" -le 15 ] || die "interface name longer than 15 chars: $NIC_H"
  ip link show "$BRIDGE" >/dev/null 2>&1 || die "bridge $BRIDGE is absent (Stream B provisions it)"
  ip link show "$NIC_H" >/dev/null 2>&1 || die "$NIC_H is absent (kh-emu-netns up makes it)"
  # Drop the old host-only address if this host is converging from the pre-swap
  # config; w2kalpha-h is a pure bridge port now, with no L3 of its own.
  remove_old_hostonly
  # No IPv6 on labhost's end, set before the link comes up: labhost must have no
  # address there and learn no route from it.
  no_ipv6 "$NIC_H" || die "could not turn IPv6 off on $NIC_H — refusing to bring it up"
  # Enslave the host end to the retronet bridge — the whole point of this swap.
  # Idempotent: `master` is a no-op if already set, and re-homes if it drifted.
  local cur
  cur="$(cat "/sys/class/net/$NIC_H/master/ifindex" 2>/dev/null || echo '')"
  if [ "$(cat "/sys/class/net/$BRIDGE/ifindex" 2>/dev/null || echo x)" != "$cur" ]; then
    ip link set dev "$NIC_H" master "$BRIDGE" || die "could not enslave $NIC_H to $BRIDGE"
  fi
  ip link set "$NIC_H" up
  install_rules
  if ! verify_rules; then
    install_rules # one retry: the usual cause is a lost xtables race, not a bad rule
    verify_rules || die "guest containment rules for $NIC_H did not verify — refusing to report up"
  fi
  msg "up: $NIC_H enslaved to $BRIDGE; guest $GUEST_IP contained (NEW->labhost dropped)"
}

do_down() {
  [ "$(id -u)" = 0 ] || die "must run as root"
  remove_rules
  remove_old_hostonly
  ip link del dev "$NIC_H" 2>/dev/null || true # its peer goes with it
  msg "down: $NIC_H removed"
}

do_show() {
  ip -br addr show "$NIC_H" 2>/dev/null || echo "$NIC_H: absent"
  echo "master=$(basename "$(readlink "/sys/class/net/$NIC_H/master" 2>/dev/null || echo none)")"
  echo "$NIC_H disable_ipv6=$(cat "/proc/sys/net/ipv6/conf/$NIC_H/disable_ipv6" 2>/dev/null || echo '?')"
  iptables -w "$IPT_WAIT" -S "$IN_CHAIN" 2>/dev/null || echo "(no $IN_CHAIN)"
  iptables -w "$IPT_WAIT" -S INPUT | grep -- "$IN_CHAIN" || echo "(INPUT not hooked)"
}

case "${1:-}" in
  up) do_up ;;
  down) do_down ;;
  show) do_show ;;
  *)
    sed -n '2,40p' "$0" >&2
    exit 2
    ;;
esac
