#!/usr/bin/env bash
# host-fw-selftest.sh — the packet rules, proven in network namespaces.
#
# Builds a stand-in for labhost with interfaces of the same NAMES (vmbr0,
# vmbr-impair, vmbr-rn, vmbr-wi, wg0, both es40 links and one interface nobody
# named), runs the real retronet-fw, walkin-fw, rn-tapnet.sh and host-fw in it,
# and connects from each side. Touches nothing outside its own namespaces, so it
# runs on CT950 or a workstation, never needed on labhost.
#
#   sudo scripts/host/host-fw-selftest.sh          exit 0 = every check passed
#
# It uses the legacy iptables, as labhost does. systemd-run and systemctl are
# replaced by a plain background timer, and rule sets with a LOG target are
# refused, so host-fw's fallback without one is what gets tested.
set -euo pipefail

REPO="$(cd "$(dirname "$(readlink -f "$0")")/../.." && pwd)"
if [ "${1:-}" != --inside ]; then
  [ "$(id -u)" = 0 ] || {
    echo "run as root" >&2
    exit 2
  }
  exec unshare --net --mount --pid --fork --kill-child --mount-proc "$0" --inside
fi

mount -t tmpfs tmpfs /run
mount -t sysfs sysfs /sys # /sys/class/net of this namespace
BIN=/run/bin
mkdir -p "$BIN" /run/netns
for t in iptables ip6tables iptables-save ip6tables-save; do
  ln -s "$(command -v xtables-legacy-multi)" "$BIN/$t"
done
for t in iptables-restore ip6tables-restore; do
  ln -s "$(command -v xtables-legacy-multi)" "$BIN/real-$t"
  cat >"$BIN/$t" <<STUB
#!/bin/bash
in="\$(cat)"
case "\$in" in *"-j LOG"*) exit 1 ;; esac
exec -a $t $BIN/real-$t "\$@" <<<"\$in"
STUB
done
cat >"$BIN/systemd-run" <<'STUB'
#!/bin/bash
# --on-active=Nmin becomes N seconds.
while [ $# -gt 0 ]; do
  case "$1" in
    --on-active=*) n="${1#*=}"; n="${n%min}" ;;
    --*) ;;
    *) break ;;
  esac
  shift
done
(sleep "$n"; [ -e /run/timer ] && "$@" >/run/undo.log 2>&1) >/dev/null 2>&1 &
echo $! >/run/timer
STUB
cat >"$BIN/systemctl" <<'STUB'
#!/bin/bash
case "$1" in
  stop) rm -f /run/timer ;;
  is-active) [ -e /run/timer ] ;;
esac
STUB
chmod +x "$BIN"/{iptables-restore,ip6tables-restore,systemd-run,systemctl}
export PATH="$BIN:$PATH" HOST_FW_STATE=/run/state HOST_FW_CONF=/run/none

FAIL=0
ok() { echo "ok    $*"; }
bad() {
  echo "FAIL  $*"
  FAIL=1
}
check() { # check WHAT yes|no CMD...
  local what="$1" want="$2" got=no
  shift 2
  if "$@" >/dev/null 2>&1; then got=yes; fi
  if [ "$got" = "$want" ]; then ok "$what: $got"; else bad "$what: $got, expected $want"; fi
}

# --- the stand-in -------------------------------------------------------------
sysctl -qw net.ipv4.ip_forward=1
ip link set lo up
leg() { # leg NETNS HOST_IF BRIDGE|- PEER_ADDR
  ip netns add "$1"
  ip link add "$2" type veth peer name eth0 netns "$1"
  if [ "$3" != - ]; then ip link set "$2" master "$3"; fi
  ip link set "$2" up
  ip netns exec "$1" ip link set lo up
  ip netns exec "$1" ip link set eth0 up
  ip netns exec "$1" ip addr add "$4" dev eth0
}
for b in vmbr0 vmbr-impair vmbr-rn vmbr-wi; do
  ip link add "$b" type bridge
  ip link set "$b" up
done
ip addr add 192.0.2.10/24 dev vmbr0
ip addr add 10.99.0.1/24 dev vmbr-rn
leg lan lanport vmbr0 192.0.2.50/24
leg other impport vmbr-impair 198.51.100.2/24
leg museum rnport vmbr-rn 10.99.0.2/24
leg edge wg0 - 10.66.0.1/24
ip addr add 10.66.0.3/24 dev wg0
leg stray newif0 - 203.0.113.2/24
ip addr add 203.0.113.1/24 dev newif0
# Everybody routes through "labhost", as a guest with such a route would.
ip netns exec lan ip route add default via 192.0.2.10
ip netns exec museum ip route add default via 10.99.0.1
ip netns exec edge ip route add default via 10.66.0.3
ip netns exec stray ip route add default via 203.0.113.1

cat >/run/net.py <<'PY'
import socket, struct, sys, time
def tcp(host, port, timeout=1.0):
    fam = socket.AF_INET6 if ":" in host else socket.AF_INET
    s = socket.socket(fam); s.settimeout(timeout)
    s.connect(socket.getaddrinfo(host, port, fam)[0][4]); s.recv(2)
def udp(host, port, timeout=1.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(timeout)
    s.sendto(b"hi", (host, port)); s.recv(2)
def serve():
    import selectors
    sel = selectors.DefaultSelector()
    for p in (22, 8006, 8443, 21974):
        s = socket.socket(socket.AF_INET6); s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("::", p)); s.listen(); sel.register(s, 1, "tcp")
    for p in (54080, 54200, 54511, 54512, 111):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", p)); sel.register(s, 1, "udp")
    while True:
        for k, _ in sel.select():
            if k.data == "tcp":
                c, _ = k.fileobj.accept(); c.send(b"ok"); c.close()
            else:
                d, a = k.fileobj.recvfrom(100); k.fileobj.sendto(b"ok", a)
def cksum(b):
    t = sum(struct.unpack("!%dH" % (len(b) // 2), b))
    while t >> 16: t = (t & 0xffff) + (t >> 16)
    return ~t & 0xffff
def capture(ifname, ip):
    """What es40 does: the guest lives on raw frames read from the link."""
    me = socket.inet_aton(ip); mac = b"\x52\x54\x00\x52\x4e" + me[3:]
    s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3)); s.bind((ifname, 0))
    while True:
        f, a = s.recvfrom(2000)
        if a[2] == socket.PACKET_OUTGOING: continue
        if f[12:14] == b"\x08\x06" and f[20:22] == b"\x00\x01" and f[38:42] == me:
            s.send(f[6:12] + mac + f[12:20] + b"\x00\x02" + mac + me + f[22:32])
        elif f[12:14] == b"\x08\x00" and f[23] == 1 and f[30:34] == me and f[34] == 8:
            n = struct.unpack("!H", f[16:18])[0]; ic = b"\x00\x00\x00\x00" + f[38:14 + n]
            ic = ic[:2] + struct.pack("!H", cksum(ic + b"\x00" * (len(ic) % 2))) + ic[4:]
            s.send(f[6:12] + mac + f[12:26] + me + f[26:30] + ic)
def advertise(ifname):
    s = socket.socket(socket.AF_INET6, socket.SOCK_RAW, socket.IPPROTO_ICMPV6)
    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_MULTICAST_HOPS, 255)
    p = struct.pack("!BBHBBHII", 134, 0, 0, 64, 0, 1800, 0, 0)
    p += struct.pack("!BBBBIII", 3, 4, 64, 0xc0, 1800, 1800, 0) + socket.inet_pton(socket.AF_INET6, "2001:db8:1::")
    for _ in range(3):
        s.sendto(p, ("ff02::1", 0, 0, socket.if_nametoindex(ifname))); time.sleep(0.3)
a = sys.argv[1:]
{"tcp": lambda: tcp(a[1], int(a[2])), "udp": lambda: udp(a[1], int(a[2])), "serve": serve,
 "capture": lambda: capture(a[1], a[2]), "advertise": lambda: advertise(a[1])}[a[0]]()
PY
P=(python3 /run/net.py)
"${P[@]}" serve &
from() { local ns="$1" && shift && ip netns exec "$ns" "${P[@]}" "$@"; }

ln -s "$REPO/scripts/retronet/gateway/retronet-fw.sh" "$BIN/retronet-fw"
ln -s "$REPO/scripts/retronet/walkin-net/walkin-fw.sh" "$BIN/walkin-fw"
ln -s "$REPO/scripts/host/host-fw.sh" "$BIN/host-fw"

ll() { ip -6 -o addr show dev "$1" scope link | awk '{print $4}' | cut -d/ -f1; }

# --- 1. retronet-fw, walkin-fw and the station-start check -----------------------
echo "== retronet-fw / walkin-fw"
# A link brought up without any of this, as the control for what follows.
ip link add tru64-g type veth peer name tru64-h
sysctl -qw net.ipv6.conf.tru64-g.accept_dad=0
ip link set tru64-h master vmbr-rn up
ip link set tru64-g up
sleep 3
OLD="$(ll tru64-g)"
check "control: IPv6 to the es40 link without rules" yes from museum tcp "$OLD%eth0" 22
check "verify without chains" no retronet-fw verify
check "ensure loads them" yes retronet-fw ensure
check "verify after that" yes retronet-fw verify
check "walkin ensure" yes walkin-fw ensure
check "walkin verify" yes walkin-fw verify
check "IPv6 to the es40 link with rules" no from museum tcp "$OLD%eth0" 22
check "IPv4 to the bridge address" no from museum tcp 10.99.0.1 22
check "es40 console port from the LAN" no from lan tcp 192.0.2.10 21974
check "es40 console port from labhost" yes "${P[@]}" tcp 127.0.0.1 21974
for i in tru64-g w2kalpha-g; do
  for ipt in iptables ip6tables; do
    ip6="$("$ipt" -S | grep -c -- "$i -j DROP")"
    if [ "$ip6" = 3 ]; then ok "$ipt names $i three times"; else bad "$ipt names $i $ip6 times"; fi
  done
done
for ipt in iptables ip6tables; do
  if [ "$("$ipt" -S | grep -c -- 'wiv+ -j DROP')" = 3 ]; then ok "$ipt names wiv+"; else bad "$ipt: wiv+"; fi
done
B4="$(
  iptables -S
  ip6tables -S
)"
retronet-fw up && walkin-fw up
if [ "$B4" = "$(
  iptables -S
  ip6tables -S
)" ]; then ok "a second run changes nothing"; else bad "a second run changed the rules"; fi
ip6tables -D RETRONET-IN -i tru64-g -j DROP
check "one rule missing is noticed" no retronet-fw verify
STARTS=()
for _ in 1 2 3 4 5 6 7 8; do
  retronet-fw ensure 2>/dev/null &
  STARTS+=("$!")
done
wait "${STARTS[@]}"
check "eight starts at once repair it" yes retronet-fw verify
if [ "$(iptables -S INPUT | grep -c RETRONET-IN)" = 1 ]; then ok "one jump"; else bad "jumps piled up"; fi
ip addr del 10.99.0.1/24 dev vmbr-rn
check "bridge without its address: start refused" no retronet-fw ensure
ip addr add 10.99.0.1/24 dev vmbr-rn

# --- 2. the es40 links -----------------------------------------------------------
echo "== rn-tapnet.sh"
for st in tru64:10.99.0.15 w2kalpha:10.99.0.17; do
  id="${st%:*}" ip="${st#*:}"
  # tru64's link exists already: its capture is open while IPv6 goes away and the
  # rules arrive, as on a running station. w2kalpha's starts on a finished link.
  if [ "$id" = tru64 ]; then
    "${P[@]}" capture "$id-g" "$ip" &
    sleep 0.5
  fi
  check "$id up" yes bash "$REPO/streamhost/stations/$id/rn-tapnet.sh" up
  for n in "$id-g" "$id-h"; do
    if [ "$(cat "/proc/sys/net/ipv6/conf/$n/disable_ipv6" "/proc/sys/net/ipv6/conf/$n/accept_ra" | tr '\n' ' ')" = "1 0 " ] &&
      [ -z "$(ip -6 -o addr show dev "$n")" ]; then ok "$n has no IPv6"; else bad "$n has IPv6"; fi
  done
  if [ "$id" != tru64 ]; then
    "${P[@]}" capture "$id-g" "$ip" &
    sleep 0.5
  fi
  check "$id guest answers labhost through the capture" yes ping -c1 -W2 "$ip"
  check "$id guest answers the gateway through the capture" yes ip netns exec museum ping -c1 -W2 "$ip"
done
ip netns exec museum sysctl -qw net.ipv6.conf.eth0.accept_ra=0
ip link add plain-g type veth peer name plain-h
ip link set plain-h master vmbr-rn up
ip link set plain-g up
sleep 2
from museum advertise eth0
if ip -6 route show default | grep -q plain-g; then ok "control: a plain link takes the advertised route"; else bad "control: the advertisement was not taken"; fi
if ip -6 route show default | grep -qE 'tru64|w2kalpha'; then bad "an es40 link took the advertised route"; else ok "the es40 links do not"; fi
ip link del plain-g

# --- 3. host-fw --------------------------------------------------------------------
open_as_today() {
  check "$1: LAN ssh" yes from lan tcp 192.0.2.10 22
  check "$1: LAN proxmox" yes from lan tcp 192.0.2.10 8006
  check "$1: LAN gallery" yes from lan tcp 192.0.2.10 8443
  check "$1: LAN stream" yes from lan udp 192.0.2.10 54200
  check "$1: LAN IPv6" yes from lan tcp "$(ll vmbr0)%eth0" 22
  check "$1: other project's bridge" yes from other tcp "$(ll vmbr-impair)%eth0" 22
  check "$1: loopback" yes "${P[@]}" tcp 127.0.0.1 8006
  check "$1: loopback IPv6" yes "${P[@]}" tcp ::1 8006
  check "$1: labhost to a museum guest" yes ping -c1 -W2 10.99.0.15
  check "$1: labhost to the LAN" yes ping -c1 -W2 192.0.2.50
  check "$1: labhost to the edge" yes ping -c1 -W2 10.66.0.1
  check "$1: relay, first port" yes from edge udp 10.66.0.3 54080
  check "$1: relay, last port" yes from edge udp 10.66.0.3 54511
}
echo "== before host-fw"
open_as_today before
check "control: edge ssh" yes from edge tcp 10.66.0.3 22
check "control: edge past the range" yes from edge udp 10.66.0.3 54512
check "control: edge to the LAN" yes ip netns exec edge ping -c1 -W2 192.0.2.50
check "control: unnamed interface" yes from stray tcp 203.0.113.1 22

echo "== dry run"
check "dry-run" yes host-fw dry-run
open_as_today dry-run
check "dry-run: unnamed interface still open" yes from stray tcp 203.0.113.1 22
N="$(iptables -nvxL KH-BASE-IN | tail -n 1 | awk '{print $1}')"
if [ "$N" -gt 0 ]; then ok "dry-run counted $N packets it would drop"; else bad "dry-run counted nothing"; fi
host-fw off base >/dev/null

echo "== tunnel"
export SSH_CONNECTION="a 1 b 22"
check "try tunnel" yes host-fw try tunnel 60
open_as_today tunnel
tunnel_closed() {
  check "$1: edge ssh" no from edge tcp 10.66.0.3 22
  check "$1: edge gallery" no from edge tcp 10.66.0.3 8443
  check "$1: edge to labhost's LAN address" no from edge tcp 192.0.2.10 22
  check "$1: edge past the range" no from edge udp 10.66.0.3 54512
  check "$1: edge rpcbind" no from edge udp 10.66.0.3 111
  check "$1: edge to the LAN" no ip netns exec edge ping -c1 -W1 192.0.2.50
  check "$1: LAN to the edge" no ip netns exec lan ping -c1 -W1 10.66.0.1
}
tunnel_closed tunnel
check "tunnel: unnamed interface still open" yes from stray tcp 203.0.113.1 22
check "confirm from the same connection" no host-fw confirm tunnel
check "confirm from a new one" yes env SSH_CONNECTION="a 2 b 22" host-fw confirm tunnel

echo "== base, timer runs out"
check "try base" yes host-fw try base 6
check "base: unnamed interface" no from stray tcp 203.0.113.1 22
sleep 8
check "undone by the timer" yes from stray tcp 203.0.113.1 22
check "too late to confirm" no env SSH_CONNECTION="a 2 b 22" host-fw confirm base

echo "== base, confirmed"
check "try base" yes host-fw try base 60
check "confirm" yes env SSH_CONNECTION="a 2 b 22" host-fw confirm base
base_closed() {
  tunnel_closed "$1"
  check "$1: unnamed interface" no from stray tcp 203.0.113.1 22
  check "$1: unnamed interface IPv6" no from stray tcp "$(ll newif0)%eth0" 22
  check "$1: unnamed interface to the LAN" no ip netns exec stray ping -c1 -W1 192.0.2.50
  check "$1: museum to the LAN" no ip netns exec museum ping -c1 -W1 192.0.2.50
}
open_as_today base
base_closed base
# A station that starts afterwards puts its chain on top; the base stays last.
bash "$REPO/streamhost/stations/tru64/rn-tapnet.sh" up >/dev/null
retronet-fw down && retronet-fw up
check "verify after a station start and a bridge cycle" yes host-fw verify
iptables -A INPUT -i somebody -j ACCEPT
check "a rule after the base is noticed" no host-fw verify
check "up moves the base to the end" yes host-fw up
check "verify" yes host-fw verify

echo "== boot: only what was confirmed"
iptables -F && iptables -X && ip6tables -F && ip6tables -X
check "up" yes host-fw up
retronet-fw up && walkin-fw up
open_as_today boot
base_closed boot
host-fw off base >/dev/null && host-fw off tunnel >/dev/null
if [ "$(
  iptables -S
  ip6tables -S
)" = "$(
  iptables -S
  ip6tables -S | grep -v KH-
)" ] && ! iptables -S | grep -q KH-; then ok "off leaves nothing behind"; else bad "off left rules behind"; fi

echo
if [ "$FAIL" = 0 ]; then echo "ALL PASSED"; else echo "FAILED"; fi
exit "$FAIL"
