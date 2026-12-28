#!/usr/bin/env bash
# retronet-fw — the rules that make "the retronet reaches nothing" a property of
# the box instead of a hope about the upstream router.
#
# Installed on labhost as /usr/local/sbin/retronet-fw by
# scripts/retronet/gateway/provision-gateway-ct.sh, and called from the bridge's
# post-up/post-down in /etc/network/interfaces.d/<bridge>.
#
# WHY IT IS NEEDED AT ALL. The primary guarantee is that the retronet CT has no
# default route, so its own stack refuses before a packet exists. These rules
# are the second lock, for the day someone hands it one — a stray `pct set
# --net0 gw=`, a DHCP client, a helpful future agent. Two things get closed:
#
#   FORWARD  routing THROUGH labhost to the LAN and the internet. labhost runs
#            with ip_forward=1 (the irix and tru64 host-only veths need it) and
#            a FORWARD policy of ACCEPT, so without this the only thing standing
#            between the retronet and the WAN is the absence of a NAT rule.
#   INPUT    labhost's own services. A routed retronet guest could otherwise
#            open the box's LAN listeners — the gallery included — by dialling
#            labhost's LAN address or the bridge address. Neither accepts a new
#            connection from the bridge, whatever source the guest uses.
#
# WHAT IT DOES NOT BREAK. Both real consumers of the retronet server reach it
# from labhost ITSELF: the bot's outbound connection and QEMU's slirp
# `guestfwd`, which is a host-side connect() on the station's behalf. Those are
# labhost-initiated, so their replies arrive addressed to the bridge address and
# pass the INPUT allow. Only traffic the retronet STARTS is refused.
#
# EXEC PORTS. Guest to guest is pure L2 and passes none of the chains above. A
# guest's exec channel (labctl exec) belongs to labhost alone, so the nft bridge
# table below drops bridged connection attempts to those ports. Attempts only: a
# guest's own web request may leave from port 7777 and must get its answer.
# labhost's connections leave through the bridge's output path and are not
# touched. The gateway CT and the printer keep their own services.
# docs/lab/EXEC-CHANNEL-SPEC.md, rule S2.
#
# THE ES40 LINKS. es40 has no tap backend: it captures the far end of a veth
# pair, and that end (tru64-g, w2kalpha-g) is an ordinary interface of labhost,
# not a port of the bridge. What arrives there carries that interface's name, so
# it is named here as well. Rules match by name and may be loaded before the
# interface exists. The capture itself reads frames ahead of these rules.
#
# The chains are replaced in one step (iptables-restore --noflush), so a re-run
# leaves no moment without them, and everything is read back before `up` says so.
# `ensure` is what streamhost@.service runs before a station starts: it verifies,
# loads the rules once if they are missing, and fails if they still are.
#
# usage: retronet-fw up|ensure|verify|down|status [bridge]   (default: vmbr-rn)
set -euo pipefail

FWD="RETRONET-FWD"
IN="RETRONET-IN"
ES40_SERIAL="21964,21965,21974,21975"
ES40_LINKS="${RN_ES40_LINKS:-tru64-g w2kalpha-g}"
EXEC_TABLE="kh_exec"
# ssh, telnet, warpd (its E verb), and the exec port of every newer station.
EXEC_PORTS="22, 23, 7777, 7788"
EXEC_OPEN="10.99.0.2, 10.99.0.50"
BR="${2:-${RN_BRIDGE:-vmbr-rn}}"
# Seconds to wait for the xtables lock. Station launchers take it all the time;
# without the wait a held lock makes the call fail instead of queue.
WAIT="${RN_IPT_WAIT:-15}"
LOCK="${RN_FW_LOCK:-/run/retronet-fw.lock}"

# ip6tables is best-effort: the CT is configured ip6=manual (link-local only,
# never routable), so IPv6 is a second lock on a door with no handle. A box
# without ip6tables is not an error.
has6() { command -v ip6tables >/dev/null 2>&1; }

# The bridge's own address, read from the kernel rather than passed in — one
# fewer constant to keep in sync with the interfaces file that calls this.
bridge_addr() { ip -4 -o addr show "$BR" 2>/dev/null | awk '{print $4}' | cut -d/ -f1 | head -1; }

# Idempotent "this chain is jumped from that built-in chain, exactly once".
ensure_jump() {
  local ipt="$1" builtin="$2" chain="$3"
  "$ipt" -w "$WAIT" -C "$builtin" -j "$chain" 2>/dev/null ||
    "$ipt" -w "$WAIT" -I "$builtin" 1 -j "$chain"
}

# The complete content of both chains for one family, in the form `iptables -S`
# prints it. fw_up loads exactly this and fw_verify compares against it.
fw_rules() {
  local ipt="$1" addr="$2" i
  # Retronet CT to retronet CT stays allowed: the plane is meant to grow more
  # than one guest, and br_netfilter (if loaded) puts that traffic in FORWARD.
  echo "-A $FWD -i $BR -o $BR -j RETURN"
  echo "-A $FWD -i $BR -j DROP"
  echo "-A $FWD -o $BR -j DROP"
  # INPUT: matched on the INTERFACE, never on a source address, because a guest
  # owns its own address and MAC. labhost dials the guests (X pointers, exec
  # agents, probes) from the bridge address, so replies to that address come
  # back; nothing on the retronet may OPEN a connection to labhost. The
  # per-station <TILE>RN-IN chains are a second lock, not this one. IPv6 keeps
  # nothing, because nothing on this plane is configured for it.
  if [ "$ipt" = iptables ]; then
    echo "-A $IN -d $addr/32 -i $BR -m conntrack --ctstate RELATED,ESTABLISHED -j RETURN"
  fi
  echo "-A $IN -i $BR -j DROP"
  for i in $ES40_LINKS; do
    echo "-A $FWD -i $i -j DROP"
    echo "-A $FWD -o $i -j DROP"
    echo "-A $IN -i $i -j DROP"
  done
  # es40 (tru64, w2kalpha) binds its two serial consoles to every address and
  # has no option for it. Only labhost itself uses them, over loopback.
  if [ "$ipt" = iptables ]; then
    echo "-A $IN ! -i lo -p tcp -m multiport --dports $ES40_SERIAL -j DROP"
  fi
}

# One transaction: no moment without the table on a re-run.
exec_up() {
  nft -f - <<NFT
table bridge $EXEC_TABLE
delete table bridge $EXEC_TABLE
table bridge $EXEC_TABLE {
  chain forward {
    type filter hook forward priority -160; policy accept;
    meta ibrname "$BR" ip daddr != { $EXEC_OPEN } tcp dport { $EXEC_PORTS } tcp flags & (syn | ack) == syn drop
  }
}
NFT
}

# nft versions print the flags test in two ways, so only its presence is matched.
exec_verify() {
  grep -qF "meta ibrname \"$BR\" ip daddr != { $EXEC_OPEN } tcp dport { $EXEC_PORTS } tcp flags " <(
    nft list table bridge "$EXEC_TABLE" 2>/dev/null | grep -E "syn.* drop$"
  )
}

fw_up() {
  local addr ipt
  addr="$(bridge_addr)"
  [ -n "$addr" ] || {
    echo "retronet-fw: $BR has no IPv4 address" >&2
    exit 1
  }
  for ipt in iptables $(has6 && echo ip6tables); do
    # Naming a chain here empties it, and the whole table is committed at once.
    {
      echo "*filter"
      echo ":$FWD - [0:0]"
      echo ":$IN - [0:0]"
      fw_rules "$ipt" "$addr"
      echo "COMMIT"
    } | "$ipt-restore" --noflush --wait="$WAIT"
    ensure_jump "$ipt" FORWARD "$FWD"
    ensure_jump "$ipt" INPUT "$IN"
  done
  exec_up
  fw_verify || {
    echo "retronet-fw: rules did not read back — refusing to report up" >&2
    exit 1
  }
}

# Read the containment back out of the kernel, both families, every rule and in
# order. Says what is missing; silent when all is well.
fw_verify() {
  local addr ipt s chain
  addr="$(bridge_addr)"
  [ -n "$addr" ] || {
    echo "retronet-fw: $BR has no IPv4 address" >&2
    return 1
  }
  for ipt in iptables $(has6 && echo ip6tables); do
    s="$("$ipt" -w "$WAIT" -S)" || return 1
    grep -qx -- "-A FORWARD -j $FWD" <<<"$s" && grep -qx -- "-A INPUT -j $IN" <<<"$s" || {
      echo "retronet-fw: $ipt: the chains are not in use" >&2
      return 1
    }
    for chain in "$FWD" "$IN"; do
      [ "$(grep -- "^-A $chain " <<<"$s")" = "$(fw_rules "$ipt" "$addr" | grep -- "^-A $chain ")" ] || {
        echo "retronet-fw: $ipt: $chain differs from what it should be" >&2
        return 1
      }
    done
  done
  exec_verify || {
    echo "retronet-fw: the exec ports are open between stations" >&2
    return 1
  }
}

# For a station start. Many stations start at once, so repairs take turns.
fw_ensure() {
  # No bridge: no station can be attached to it, and there is nothing to guard.
  ip link show "$BR" >/dev/null 2>&1 || return 0
  fw_verify 2>/dev/null && return 0
  exec 9>"$LOCK"
  flock -w 60 9 || {
    echo "retronet-fw: another run holds $LOCK" >&2
    exit 1
  }
  fw_verify && return 0
  echo "retronet-fw: loading the rules again" >&2
  fw_up
}

fw_down() {
  nft delete table bridge "$EXEC_TABLE" 2>/dev/null || true
  for ipt in iptables $(has6 && echo ip6tables); do
    "$ipt" -w "$WAIT" -D FORWARD -j "$FWD" 2>/dev/null || true
    "$ipt" -w "$WAIT" -D INPUT -j "$IN" 2>/dev/null || true
    for chain in "$FWD" "$IN"; do
      "$ipt" -w "$WAIT" -F "$chain" 2>/dev/null || true
      "$ipt" -w "$WAIT" -X "$chain" 2>/dev/null || true
    done
  done
}

fw_status() {
  for chain in FORWARD "$FWD" INPUT "$IN"; do
    echo "== iptables $chain =="
    iptables -w "$WAIT" -S "$chain" 2>/dev/null || echo "(absent)"
  done
  nft list table bridge "$EXEC_TABLE" 2>/dev/null || echo "(no exec port filter)"
}

case "${1:-status}" in
  up) fw_up ;;
  ensure) fw_ensure ;;
  verify) fw_verify && echo "retronet-fw: $BR contained" ;;
  down) fw_down ;;
  status) fw_status ;;
  *)
    echo "usage: retronet-fw up|ensure|verify|down|status [bridge]" >&2
    exit 2
    ;;
esac
