#!/usr/bin/env bash
# kh-reset.sh — restore or cold boot for the `indigo2` launcher, which sources it.
#
# The same two functions as stations/indyr4400/kh-reset.sh, which gives the
# reasons. kh_reset_preflight decides (KH_STATE) and keeps a ledger: after two
# launches that restored and never answered, the third boots cold and says so.
# kh_reset_confirm clears the ledger once the emulator answers a verb.

# Defaults; the launcher may set any of these before sourcing.
: "${SH_STATION:=indigo2}"
: "${KH_STATION_DIR:=/data/vms/streamhost/stations/${SH_STATION}}"
: "${KH_ASSET_DIR:=/data/vms/streamhost/assets/${SH_STATION}}"
: "${IRIS_BIN:=${KH_ASSET_DIR}/iris}"
: "${KH_CHECKPOINT:=golden}"
: "${KH_RESTORE_FAIL_LIMIT:=2}"

KH_LEDGER="${KH_STATION_DIR}/kh-restore-attempts"
# The station has ONE control socket and it lives in run/, not in the station
# dir: the station dir holds the cert hash and signaling.json and is never bound
# into the container, while run/ is (docs/lab/IRIS-DEBRIDGE-LEDGER.md).
KH_CTL_SOCK="${KH_CTL_SOCK:-${KH_STATION_DIR}/run/ctl.sock}"
# Iris resolves `saves/<name>` relative to its PROCESS CWD, which is /work — and
# work/ is wiped on every launch. So the snapshots live in a PERSISTENT dir that
# /work/saves symlinks to, and this is the host-side view of it. Reading the
# checkpoint from anywhere else is how a launcher decides to restore a golden
# the last relaunch already deleted.
KH_SAVES_DIR="${KH_SAVES_DIR:-${KH_STATION_DIR}/state}"

kh_log() { echo "kh-reset[${SH_STATION}]: $*" >&2; }

# --- decide restore vs cold boot -------------------------------------------
kh_reset_preflight() {
  KH_STATE=""
  local snap="${KH_SAVES_DIR}/${KH_CHECKPOINT}"
  if [ ! -f "${snap}/snapshot.toml" ]; then
    kh_log "no checkpoint at ${snap} — COLD BOOT (PROM and IRIX, minutes)"
    return 0
  fi
  local fails=0
  [ -f "$KH_LEDGER" ] && fails="$(cat "$KH_LEDGER" 2>/dev/null || echo 0)"
  case "$fails" in '' | *[!0-9]*) fails=0 ;; esac
  if [ "$fails" -ge "$KH_RESTORE_FAIL_LIMIT" ]; then
    kh_log "BOUNDED FALLBACK: ${fails} consecutive launches restored '${KH_CHECKPOINT}'"
    kh_log "  and never acked a verb. COLD BOOTING instead (minutes). If the binary"
    kh_log "  was rebuilt, the fix is to RECAPTURE the checkpoint (SAVEST), not to"
    kh_log "  retry: golden + binary + device set are ONE combination (rule 6)."
    : >"$KH_LEDGER"
    return 0
  fi
  KH_STATE="$KH_CHECKPOINT"
  echo $((fails + 1)) >"$KH_LEDGER"
  kh_log "restoring checkpoint '${KH_CHECKPOINT}' at startup (attempt $((fails + 1)))"
  return 0
}

# --- clear the ledger once the emulator is really answering ----------------
# An ack from the control socket proves the restored MIPS is servicing its
# queue, which "a process exists" does not (docs/guests/nextstep.md §5).
kh_reset_confirm() {
  local deadline="${1:-180}"
  (
    local i
    for i in $(seq 1 "$deadline"); do
      if [ -S "$KH_CTL_SOCK" ] &&
        python3 /root/mctl.py "$KH_CTL_SOCK" --timeout 20 CKPT "$KH_CHECKPOINT" >/dev/null 2>&1; then
        : >"$KH_LEDGER"
        kh_log "checkpoint plane acked after ${i}s — failure ledger cleared"
        exit 0
      fi
      sleep 1
    done
    kh_log "checkpoint plane never acked within ${deadline}s — the ledger keeps"
    kh_log "  this launch's mark, so a third failure will cold-boot on purpose."
  ) &
}
