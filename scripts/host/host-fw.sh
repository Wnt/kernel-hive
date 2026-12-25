#!/usr/bin/env bash
# host-fw — what labhost itself accepts, and from which interface.
#
# retronet-fw and walkin-fw close the museum's own bridges. This file covers the
# rest of labhost, in two layers that are switched on separately:
#
#   tunnel  wg0, the relay link from the edge. Only the published UDP range
#           (ports.publicRelayLow-High in registry-v1.json) and replies to what
#           labhost sent. Nothing is forwarded into or out of the link.
#   base    everything not named here is dropped: a list of interfaces that are
#           open, replies on vmbr-rn, the tunnel rules above, and no forwarding.
#           An interface nobody thought of is then closed instead of open.
#
# The base chains are the LAST jump of INPUT and FORWARD. Station launchers
# insert their own chains at the top, so the two never meet. The policies stay
# ACCEPT: `off` is the removal of one jump, never a change of policy.
#
# This box belongs to other projects too, and to an owner who reaches it over
# vmbr0. So a layer is never simply loaded:
#
#   host-fw dry-run              base layer that only counts and logs
#   host-fw report               what it counted, and what it would have dropped
#   host-fw try LAYER [MINUTES]  load it; a timer removes it again (default 10)
#   host-fw confirm LAYER        keep it, also over a reboot. Refused from the
#                                ssh connection that ran `try`: a NEW login is
#                                the proof that one is still possible.
#   host-fw off LAYER            remove it now, and at the next boot
#   host-fw up                   load the confirmed layers (host-fw.service)
#   host-fw verify | status
#
# Bridged traffic (guests and containers on vmbr0 and vmbr-impair talking to the
# LAN or to each other) never reaches these hooks: bridge-nf-call-iptables is 0.
set -euo pipefail

# Interfaces that stay fully open towards labhost. vmbr0 is the LAN: the owner,
# CT950 and every other project. vmbr-impair belongs to another project.
OPEN_IFS="vmbr0 vmbr-impair"
# Interfaces labhost may route for. None: nothing on this box is routed.
FORWARD_IFS=""
TUNNEL_IF="wg0"
RETRONET_IF="vmbr-rn"
RELAY_PORTS="54080:54511" # = ports.publicRelayLow-publicRelayHigh
WAIT="${HOST_FW_WAIT:-15}"
STATE="${HOST_FW_STATE:-/etc/kernel-hive/host-fw}"
RUN="${HOST_FW_RUN:-/run/host-fw}"
# A project that adds an interface of its own names it here, not in this file.
CONF="${HOST_FW_CONF:-/etc/default/host-fw}"
# shellcheck disable=SC1090
if [ -r "$CONF" ]; then . "$CONF"; fi

SELF="$(readlink -f "$0")"
LOG_PREFIX="kh-host-fw "

die() {
  echo "host-fw: $*" >&2
  exit 1
}
families() {
  echo iptables
  if command -v ip6tables >/dev/null 2>&1; then echo ip6tables; fi
}
check_layer() {
  case "${1:-}" in
    tunnel | base) ;;
    *) die "layer must be 'tunnel' or 'base'" ;;
  esac
}
chain_of() { # chain_of LAYER in|fwd
  case "$1-$2" in
    tunnel-in) echo KH-TUNNEL-IN ;;
    tunnel-fwd) echo KH-TUNNEL-FWD ;;
    base-in) echo KH-BASE-IN ;;
    base-fwd) echo KH-BASE-FWD ;;
  esac
}

# What the edge may send, ending in the given target. IPv6 is not used there.
tunnel_allow() {
  [ "$1" = iptables ] || return 0
  echo "-A $2 -i $TUNNEL_IF -m conntrack --ctstate RELATED,ESTABLISHED -j $3"
  echo "-A $2 -i $TUNNEL_IF -p udp -m multiport --dports $RELAY_PORTS -j $3"
}

# The rules of one layer for one family, in the form `iptables -S` prints them.
# LAST is DROP, or RETURN for a dry run.
layer_rules() {
  local ipt="$1" layer="$2" last="$3" in fwd i
  in="$(chain_of "$layer" in)"
  fwd="$(chain_of "$layer" fwd)"
  if [ "$layer" = tunnel ]; then
    tunnel_allow "$ipt" "$in" RETURN
    echo "-A $in -i $TUNNEL_IF -j $last"
    echo "-A $fwd -i $TUNNEL_IF -j $last"
    echo "-A $fwd -o $TUNNEL_IF -j $last"
    return
  fi
  for i in lo $OPEN_IFS; do echo "-A $in -i $i -j ACCEPT"; done
  tunnel_allow "$ipt" "$in" ACCEPT
  if [ "$ipt" = iptables ]; then
    # Replies from the museum guests labhost dialled; retronet-fw has already
    # dropped everything they start themselves.
    echo "-A $in -i $RETRONET_IF -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT"
  fi
  for i in $FORWARD_IFS; do
    echo "-A $fwd -i $i -j ACCEPT"
    echo "-A $fwd -o $i -j ACCEPT"
  done
  echo "-A $in -j $last"
  echo "-A $fwd -j $last"
}

# The same, with a rate-limited log line in front of the last rule of `base`.
with_log() {
  local line
  while IFS= read -r line; do
    case "$line" in
      "-A KH-BASE-IN -j DROP" | "-A KH-BASE-IN -j RETURN" | \
        "-A KH-BASE-FWD -j DROP" | "-A KH-BASE-FWD -j RETURN")
        echo "${line% -j *} -m limit --limit 30/min --limit-burst 60 -j LOG --log-prefix \"$LOG_PREFIX\""
        ;;
    esac
    echo "$line"
  done
}

restore_layer() { # restore_layer IPT LAYER LAST FILTER
  {
    echo "*filter"
    # Naming a chain empties it; the whole table is committed in one step.
    echo ":$(chain_of "$2" in) - [0:0]"
    echo ":$(chain_of "$2" fwd) - [0:0]"
    layer_rules "$1" "$2" "$3" | "$4"
    echo "COMMIT"
  } | "$1-restore" --noflush --wait="$WAIT"
}

# Exactly one jump: at the top for `tunnel`, at the very end for `base`.
hook() {
  local ipt="$1" layer="$2" builtin="$3" chain="$4" rules
  if [ "$layer" = tunnel ]; then
    "$ipt" -w "$WAIT" -C "$builtin" -j "$chain" 2>/dev/null ||
      "$ipt" -w "$WAIT" -I "$builtin" 1 -j "$chain"
    return
  fi
  rules="$("$ipt" -w "$WAIT" -S "$builtin")"
  if [ "$(tail -n 1 <<<"$rules")" = "-A $builtin -j $chain" ]; then return 0; fi
  "$ipt" -w "$WAIT" -A "$builtin" -j "$chain"
  # -D takes the first match, so the new one at the end is the one that stays.
  if grep -qx -- "-A $builtin -j $chain" <<<"$rules"; then
    "$ipt" -w "$WAIT" -D "$builtin" -j "$chain"
  fi
}

load_layer() { # load_layer LAYER LAST
  local ipt
  for ipt in $(families); do
    if ! restore_layer "$ipt" "$1" "$2" with_log; then
      echo "host-fw: $ipt: no LOG target here, loading without the log line" >&2
      restore_layer "$ipt" "$1" "$2" cat || return 1
    fi
    hook "$ipt" "$1" INPUT "$(chain_of "$1" in)" || return 1
    hook "$ipt" "$1" FORWARD "$(chain_of "$1" fwd)" || return 1
  done
  verify_layer "$1" "$2"
}

unload_layer() {
  local ipt dir chain builtin rc=0
  for ipt in $(families); do
    for dir in in fwd; do
      chain="$(chain_of "$1" "$dir")"
      builtin=INPUT
      if [ "$dir" = fwd ]; then builtin=FORWARD; fi
      while "$ipt" -w "$WAIT" -D "$builtin" -j "$chain" 2>/dev/null; do :; done
      "$ipt" -w "$WAIT" -F "$chain" 2>/dev/null || true
      "$ipt" -w "$WAIT" -X "$chain" 2>/dev/null || true
      if "$ipt" -w "$WAIT" -S "$chain" >/dev/null 2>&1; then rc=1; fi
    done
  done
  return "$rc"
}

# Read one layer back from the kernel: content, order, and the place of the jump.
verify_layer() { # verify_layer LAYER LAST
  local ipt s dir chain builtin
  for ipt in $(families); do
    s="$("$ipt" -w "$WAIT" -S)" || return 1
    for dir in in fwd; do
      chain="$(chain_of "$1" "$dir")"
      builtin=INPUT
      if [ "$dir" = fwd ]; then builtin=FORWARD; fi
      [ "$(grep -- "^-A $chain " <<<"$s" | grep -v -- ' -j LOG ')" = "$(layer_rules "$ipt" "$1" "$2" | grep -- "^-A $chain ")" ] || {
        echo "host-fw: $ipt: $chain is missing or differs" >&2
        return 1
      }
      if [ "$1" = base ]; then
        [ "$(grep -- "^-A $builtin " <<<"$s" | tail -n 1)" = "-A $builtin -j $chain" ]
      else
        grep -qx -- "-A $builtin -j $chain" <<<"$s"
      fi || {
        echo "host-fw: $ipt: $chain is not hooked where it belongs in $builtin" >&2
        return 1
      }
    done
  done
}

undo_unit() { echo "host-fw-undo-$1"; }
stop_undo() { systemctl stop "$(undo_unit "$1").timer" 2>/dev/null || true; }

cmd_try() {
  local layer="$1" minutes="${2:-10}"
  case "$minutes" in
    '' | *[!0-9]* | 0) die "minutes must be a whole number above 0" ;;
  esac
  [ ! -e "$STATE/$layer.on" ] || die "$layer is already confirmed; 'host-fw off $layer' first"
  mkdir -p "$RUN"
  stop_undo "$layer"
  # The way back exists before the rules do.
  systemd-run --quiet --collect --unit="$(undo_unit "$layer")" \
    --on-active="${minutes}min" --timer-property=AccuracySec=1s "$SELF" off "$layer" ||
    die "could not arm the timer; nothing was loaded"
  systemctl is-active --quiet "$(undo_unit "$layer").timer" || die "the timer is not running; nothing was loaded"
  printf '%s\n' "${SSH_CONNECTION:-console}" >"$RUN/try-$layer"
  if ! load_layer "$layer" DROP; then
    unload_layer "$layer" || true
    stop_undo "$layer"
    die "$layer did not load; removed again"
  fi
  echo "host-fw: $layer is loaded and will be removed in $minutes min."
  echo "host-fw: log in again (ssh -o ControlPath=none) and run: host-fw confirm $layer"
}

cmd_confirm() {
  local layer="$1"
  [ -r "$RUN/try-$layer" ] || die "no 'try $layer' is running"
  if [ -n "${SSH_CONNECTION:-}" ] && [ "$SSH_CONNECTION" = "$(cat "$RUN/try-$layer")" ]; then
    die "this is the connection that ran 'try'; log in again (ssh -o ControlPath=none) and confirm from there"
  fi
  stop_undo "$layer"
  # Checked after the timer is stopped: it may have fired a moment ago.
  verify_layer "$layer" DROP || die "$layer is not in place any more; run 'try' again"
  mkdir -p "$STATE"
  : >"$STATE/$layer.on"
  rm -f "${RUN:?}/try-${layer:?}"
  echo "host-fw: $layer stays, also after a reboot (host-fw.service must be enabled)"
}

cmd_off() {
  local layer="${1:?}"
  rm -f "${STATE:?}/${layer:?}.on" "${RUN:?}/try-${layer:?}"
  unload_layer "$layer" || die "$layer could not be removed completely; see 'host-fw status'"
  stop_undo "$layer"
  echo "host-fw: $layer is off"
}

cmd_dry_run() {
  [ ! -e "$STATE/base.on" ] && [ ! -e "$RUN/try-base" ] || die "base is in force; a dry run would open it"
  load_layer base RETURN || {
    unload_layer base || true
    die "the dry run did not load; removed again"
  }
  echo "host-fw: counting only, nothing is dropped. 'host-fw report' shows it, 'host-fw off base' ends it."
}

cmd_report() {
  local ipt
  for ipt in $(families); do
    echo "== $ipt (packets, bytes; the last rule of each chain is what would be dropped)"
    "$ipt" -w "$WAIT" -nvxL KH-BASE-IN 2>/dev/null || echo "(no base layer)"
    "$ipt" -w "$WAIT" -nvxL KH-BASE-FWD 2>/dev/null || true
  done
  echo "== last hour, from the log (rate-limited): count, in, out, protocol, destination port"
  journalctl -k -q --no-pager -o cat --since -1h | grep -F "$LOG_PREFIX" |
    sed -E 's/.*(IN=[^ ]*) (OUT=[^ ]*).* (PROTO=[^ ]*)( SPT=[^ ]*)?( DPT=[^ ]*)?.*/\1 \2 \3\5/' |
    sort | uniq -c | sort -rn | head -40 || true
}

cmd_up() {
  local layer rc=0
  for layer in tunnel base; do
    [ -e "$STATE/$layer.on" ] || continue
    load_layer "$layer" DROP || {
      echo "host-fw: $layer did not load" >&2
      rc=1
    }
  done
  return "$rc"
}

cmd_verify() {
  local layer rc=0
  for layer in tunnel base; do
    if [ ! -e "$STATE/$layer.on" ]; then
      echo "host-fw: $layer: not confirmed"
    elif verify_layer "$layer" DROP; then
      echo "host-fw: $layer: in force"
    else
      rc=1
    fi
  done
  return "$rc"
}

cmd_status() {
  cmd_verify || true
  systemctl list-timers --no-pager 'host-fw-undo-*' 2>/dev/null | head -5 || true
  local ipt
  for ipt in $(families); do
    echo "== $ipt"
    "$ipt" -w "$WAIT" -S | grep -E 'KH-(TUNNEL|BASE)' || echo "(nothing loaded)"
  done
}

[ "$(id -u)" = 0 ] || die "must run as root"
case "${1:-status}" in
  try | confirm | off)
    check_layer "${2:-}"
    "cmd_$1" "${@:2}"
    ;;
  dry-run) cmd_dry_run ;;
  report) cmd_report ;;
  up) cmd_up ;;
  verify) cmd_verify ;;
  status) cmd_status ;;
  *)
    sed -n '20,34p' "$0" | sed 's/^# \{0,1\}//' >&2
    exit 2
    ;;
esac
