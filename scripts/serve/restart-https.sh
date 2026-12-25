#!/bin/bash
# restart-https.sh — (re)start the osgallery single-origin HTTPS server that
# serves the UI + /signal/<tile>.json + POST /restore/<osId>, through systemd
# (install-https-service.sh installs the unit), with one restart's overrides taken
# from the caller's environment. Idempotent; safe to re-run after a redeploy.
#
# OSG_ADMIN_EVAL is ON by default and is an explicit DISABLE switch: pass
# OSG_ADMIN_EVAL=0 to turn arbitrary in-browser JS off for this restart. The
# enqueue endpoint is box-side only (loopback peer + operator token, and a flat
# 404 on the public listener), so nothing a browser can reach can issue an eval.
set -u
UNIT=osgallery-https.service
RUN_ENV=/run/osgallery-https.env

# The unit carries the defaults. What the caller sets for THIS restart is passed
# on, and nothing else: a default repeated here would win over the unit's.
WEB_VARS="WEBROOT SIGNAL_CONFIG CERT KEY SIGNAL_HOST BIND_IP PORT OSG_ADMIN_EVAL GOLDEN_MANIFEST WALKIN_OPEN"
OPS_VARS="SIGNAL_CONFIG RESET_SCRIPT GOLDEN_MANIFEST KH_SESSION WALKIN_ARP_PRIME"
OPS_ENV=/run/kh-gallery-ops.env
PORT="${PORT:-8443}"
overrides() {
  local name
  for name in "$@"; do
    [ -z "${!name:-}" ] || printf '%s=%s\n' "$name" "${!name}"
  done
}

if systemctl cat "$UNIT" >/dev/null 2>&1; then
  # Supervised path: hand this restart's overrides to systemd through a tmpfs
  # EnvironmentFile (the unit loads it last, so it wins), then restart. /run is
  # wiped on boot, so a per-restart OSG_ADMIN_EVAL=0 lapses back to the unit's
  # default rather than silently disabling eval forever.
  # shellcheck disable=SC2086 # word lists
  overrides $WEB_VARS >"$RUN_ENV"
  # shellcheck disable=SC2086
  overrides $OPS_VARS >"$OPS_ENV"
  systemctl restart "$UNIT"
  for _ in $(seq 20); do
    ss -tlnH "sport = :$PORT" | grep -q . && break
    sleep 1
  done
  if ss -tlnp 2>/dev/null | grep -q ":$PORT "; then
    echo "https server up on :$PORT via systemd $UNIT"
  else
    echo "https server FAILED to bind :$PORT via systemd — journalctl -u $UNIT" >&2
    journalctl -u "$UNIT" --no-pager --lines 5 1>&2 || true
    exit 1
  fi
  exit 0
fi

echo "no $UNIT on this machine — run install-https-service.sh" >&2
exit 1
