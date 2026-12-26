#!/bin/bash
# x11-runtime.sh — the nextstep station launcher. HOST-NATIVE Previous.
#
# Despite the historical filename there is NO X here, and no QEMU: the daemon's
# ExecStartPre (streamhost/scripts/ensure-station-x11.sh) execs `$BASE/x11-runtime.sh`
# by that fixed name for every SH_STATION_RUNTIME=x11 station, so the name is a
# contract, not a description. This one runs the museum's fork of **Previous**
# (github.com/Wnt/previous, branch kernel-hive) as a COLOUR NeXTstation under
# SDL's dummy video and audio drivers — no X server, no window, no kiosk guest —
# and publishes its three planes straight to the daemon:
#
#   frames   PREVIOUS_SHM_PATH  -> SH_CAPTURE=shm     (IFB1, real dirty rect)
#   input    PREVIOUS_CTL_SOCK  -> SH_INPUT_BACKEND=mamesock (mamectl/1 verbatim)
#   audio    PREVIOUS_AUDIO_FIFO-> SH_AUDIO_SOURCE=fifo (48k s16le stereo)
#
# RESET IS A CRIU RESTORE. NeXTSTEP's root is UFS and a hard-killed one is not
# to be trusted, and there is no vmstate snapshot to `loadvm` — so
# `SH_RESET_MODE=relaunch` (systemctl restart streamhost@nextstep) lands here,
# and a launch restores the golden CRIU image against its PAIRED disk instead of
# cold-booting. A cold boot is the bounded fallback only, and it is a DEGRADED
# exhibit (see COLD BOOT, below), which is why the budget is loud.
#
# Every path comes from env, so a bring-up rig can run this file on a clone.
#
#   x11-runtime.sh            full launch (restore if possible, else cold boot)
#   x11-runtime.sh --cold     force a cold boot (bring-up / re-bake)
#   x11-runtime.sh --config   write cfg/previous.cfg and exit (bake tooling)
set -u
umask 022 # criu compares the modes of the log and the disk it reopens

D="$(cd "$(dirname "$0")" && pwd)" # the station's runtime dir
BASE="${NEXTSTEP_BASE:-$D}"
ASSETS="${NEXTSTEP_ASSETS:-/data/vms/streamhost/assets/nextstep}"
BIN="${NEXTSTEP_BIN:-$ASSETS/previous}"
ROM="${NEXTSTEP_ROM:-$ASSETS/Rev_2.5_v66.BIN}"
COLD_DISK="${NEXTSTEP_COLD_DISK:-$ASSETS/NS33.dd}"
STATE="${NEXTSTEP_STATE:-golden}" # empty = always cold boot
STATE_DIR="${NEXTSTEP_STATE_DIR:-$ASSETS/state}"
# Everything the EMULATOR writes lives in one directory, made fresh by root on
# every launch. After a restore it stays root-owned: the emulator only writes the
# files it already holds open. A cold boot has to bind ctl.sock itself, so there,
# and only there, it is handed to the unprivileged account. What root runs is one
# level up, in the station dir, which is never chowned.
RUN="$BASE/run"
DISK="$RUN/disk.dd"
# Previous reads its config only from $HOME/.config/previous/previous.cfg (a
# `-c <file>` is accepted and ignored), and without that file it falls into an
# interactive dialog nobody can answer under SDL's dummy driver: the process
# lives and no frame is ever published. So HOME is the run dir.
CFG="$RUN/.config/previous/previous.cfg"
PIDFILE="$BASE/mame.pid" # the name ensure/stop-station-x11.sh use
LOG="$RUN/previous.log"

# The three planes. Read the daemon's own knobs so producer and consumer cannot
# disagree, exactly as the MAME stations do.
# fb.shm and audio.fifo sit in the station dir, where the emulator cannot create
# files, so the launcher creates them and hands them over by owner. ctl.sock is
# the one the emulator must BIND itself, which needs a writable directory: $RUN.
SHM="${SH_SHM_PATH:-$BASE/fb.shm}"
CTL="${SH_MAMECTL_SOCK:-$RUN/ctl.sock}"
AFIFO="${SH_AUDIO_FIFO:-$BASE/audio.fifo}"

# The unprivileged account the emulator runs as. It must not be in the `input`
# group: SDL3's dummy driver still opens /dev/input/event* if it may, and criu
# cannot dump a character-device fd (`--external dev[…]` does not rescue one).
RUNAS="${NEXTSTEP_USER:-nsexhibit}"

# The retronet link. A VETH PAIR in a private netns, not a tap: criu cannot dump
# a tap whose fd lives outside the dump set. rn-tapnet.sh is idempotent BY
# REQUIREMENT — it is the post-restore hook as well as the first-time setup.
NET="${NEXTSTEP_NET:-on}"
RN_NS="${RN_NS:-nextstep-rn}"
RN_VETH_OUT="${RN_VETH_OUT:-nextrn0}"
RN_VETH_INN="${RN_VETH_INN:-nextrn1}"
TAPNET="${NEXTSTEP_TAPNET:-$BASE/rn-tapnet.sh}"
KH_EMU="${KH_EMU_LIB:-/usr/local/lib/kh-emu/kh_emu}" # the runner's filter, docs/lab/ISOLATION.md

# Machine. The DECIDED configuration is a non-Turbo NeXTstation Color, 32 MB,
# stock Rev 2.5 v66 ROM — docs/lab/research/nextstep-color-machine.md. bNBIC and
# the 8 MB bank quantum are FORCED by Previous on NEXT_STATION; they are written
# out as the corrected values so the file on disk is the truth.
MACHINE="${NEXTSTEP_MACHINE:-2}"
COLOR="${NEXTSTEP_COLOR:-TRUE}"
BANK="${NEXTSTEP_BANK_MB:-8}"
# The guest's MAC. Every Previous instance ships 00:00:0f:00:f3:02, so a second
# host-native NeXT on this bridge without a custom MAC is a guaranteed L2
# collision. bUseCustomMac rewrites the low three bytes of the ROM image and
# recomputes its checksum, which is what makes this safe; the NeXT OUI stays.
MAC3="${NEXTSTEP_MAC3:-82}"
MAC4="${NEXTSTEP_MAC4:-78}"
MAC5="${NEXTSTEP_MAC5:-25}"

# Injector pacing (docs/guests/nextstep.md, section 4). HOLD is the floor on how
# long a button stays down: a ~12 ms press is sampled away entirely. GAP is the
# floor BETWEEN button reports: a button edge is a packet on a serial device, and
# two applied in one CtlSock_Drain() pass destroy each other, which is what broke
# the double click. The two add press to press, and NeXTSTEP's own double-click
# threshold is 440-450 ms, so 200 + 40 keeps 200 ms of margin; raising either
# eats it directly.
BTN_HOLD="${PREVIOUS_CTL_BTN_HOLD:-200}"
BTN_GAP="${PREVIOUS_CTL_BTN_GAP:-40}"
# The SAME floors for keys: the KMS is a serial device behind a one-report
# register, and a phone's soft keyboard stamps press and release with the same
# millisecond. The daemon's own SH_KEY_MIN_* gate does not cover this path, so
# the injector takes the station's numbers, or the daemon's default 40/40.
KEY_HOLD="${PREVIOUS_CTL_KEY_HOLD:-${SH_KEY_MIN_HOLD_MS:-40}}"
KEY_GAP="${PREVIOUS_CTL_KEY_GAP:-${SH_KEY_MIN_GAP_MS:-40}}"
# 1 when this launch restored the golden, 0 on a cold boot (arm_standby).
LAUNCHED_RESTORE=0
STANDBY_DELAY_S="${NEXTSTEP_STANDBY_DELAY_S:-8}"

msg() { echo "nextstep: $*"; }
die() {
  echo "nextstep: FATAL $*" >&2
  exit 1
}

# ---------------------------------------------------------------- config ----
write_cfg() {
  mkdir -p "$(dirname "$CFG")"
  cat >"$CFG" <<EOF
[Log]
nTextLogLevel = 1
nAlertDlgLogLevel = 0
bConfirmQuit = FALSE
bConsoleWindow = FALSE

[ConfigDialog]
bShowConfigDialogAtStartup = FALSE

[Screen]
nMode = 0
bFullScreen = FALSE
bShowStatusbar = FALSE
bShowTitlebar = FALSE

[Keyboard]
bSwapCmdAlt = FALSE
nKeymapType = 0

[Mouse]
bEnableAutoGrab = FALSE
bEnableMapToKey = FALSE
bEnableMacClick = FALSE
bUseRawMotion = FALSE
fLinScale = 1.0
fExpScale = 1.0

[Tablet]
nTabletType = 2

[Sound]
bEnableMicrophone = FALSE
bEnableSound = TRUE

[Memory]
nMemoryBankSize0 = $BANK
nMemoryBankSize1 = $BANK
nMemoryBankSize2 = $BANK
nMemoryBankSize3 = $BANK
nMemorySpeed = 3

[Boot]
nBootDevice = 1
bEnableDRAMTest = FALSE
bEnablePot = FALSE
bEnableSoundTest = FALSE
bEnableSCSITest = FALSE
bLoopPot = FALSE
bVerbose = FALSE
bExtendedPot = FALSE
bVisible = TRUE

[HardDisk]
szImageName0 = $DISK
nDeviceType0 = 1
bDiskInserted0 = TRUE
bWriteProtected0 = FALSE
nWriteProtection = 0

[MagnetoOptical]
bDriveConnected0 = FALSE
bDriveConnected1 = FALSE

[Floppy]
bDriveConnected0 = FALSE
bDriveConnected1 = FALSE

[Ethernet]
bEthernetConnected = $([ "$NET" = on ] && echo TRUE || echo FALSE)
bTwistedPair = TRUE
nHostInterface = 1
szInterfaceName = $RN_VETH_INN
bNetworkTime = FALSE

[ROM]
szRom040FileName = $ROM
bUseCustomMac = TRUE
nRomCustomMac0 = 0
nRomCustomMac1 = 0
nRomCustomMac2 = 15
nRomCustomMac3 = $MAC3
nRomCustomMac4 = $MAC4
nRomCustomMac5 = $MAC5

[Printer]
bPrinterConnected = FALSE

[System]
nMachineType = $MACHINE
bColor = $COLOR
bTurbo = FALSE
bNBIC = FALSE
bADB = FALSE
nSCSI = 1
nRTC = 0
nCpuLevel = 4
nCpuFreq = 25
bCompatibleCpu = TRUE
bRealtime = TRUE
nDSPType = 2
bDSPMemoryExpansion = TRUE
n_FPUType = 68040
bCompatibleFPU = TRUE
bMMU = TRUE
EOF
}

# ----------------------------------------------------------------- user ----
ensure_user() {
  id "$RUNAS" >/dev/null 2>&1 && return 0
  msg "creating the unprivileged emulator account $RUNAS"
  useradd --system --home-dir /nonexistent --shell /usr/sbin/nologin "$RUNAS" ||
    die "could not create $RUNAS"
  id -nG "$RUNAS" | tr ' ' '\n' | grep -qx input &&
    die "$RUNAS is in group 'input'; SDL would open /dev/input and criu could not dump it"
}

# ------------------------------------------------------------------ jail ----
fresh_run() { # nothing an earlier emulator left in the run dir is followed
  rm -rf "$RUN"
  mkdir -m 0755 "$RUN" || die "cannot make $RUN"
  mkdir -p "$RUN/.config/previous"
}

# The emulator runs in its own mount namespace: of /data it sees the station dir
# and its assets, and /tmp, /run, /home, /root and /dev/shm are empty. criu runs
# inside it too, here and in nextstep-bake-golden.sh.
JAIL_NETNS=/tmp/netns
# shellcheck disable=SC2317 # called through declare -f, inside unshare
jail_mounts() { # jail_mounts <netns-file or ''> <lib tree or ''> <dir>...
  set -e
  local ns="$1" libs="$2" stage d i=0
  shift 2
  stage="$(mktemp -d /run/nextstep-jail.XXXXXX)"
  mount -t tmpfs -o mode=0755 tmpfs "$stage"
  for d in "$@"; do
    mkdir "$stage/$i"
    mount --bind "$d" "$stage/$i"
    i=$((i + 1))
  done
  : >"$stage/ns"
  [ -z "$ns" ] || mount --bind "$ns" "$stage/ns"
  for d in /data /bulk /home /root /tmp /var/tmp /dev/shm; do
    [ ! -d "$d" ] || mount -t tmpfs -o mode=0755 tmpfs "$d"
  done
  chmod 0700 /root # criu compares the mode of the cwd it dumped (root's home)
  i=0
  for d in "$@"; do
    mkdir -p "$d"
    mount --bind "$stage/$i" "$d"
    i=$((i + 1))
  done
  # The golden's own libraries over labhost's: criu maps them by path and size. Not
  # a bind per file: an update renames libraries, and a bind needs the old name.
  if [ -d "$libs/usr/lib" ]; then
    mount -t overlay -o "ro,lowerdir=$libs/usr/lib:/usr/lib" overlay /usr/lib
  fi
  : >/tmp/netns
  [ -z "$ns" ] || mount --bind "$stage/ns" /tmp/netns
  mount -t tmpfs -o mode=0755 tmpfs /run
  mount -t proc -o hidepid=invisible proc /proc
  set +e
}
in_jail() { # in_jail <cmd>... ; execs, so $! / the exit status are the command's
  local ns="" dirs=("$BASE" "$ASSETS") d
  [ "$NET" = on ] && ns="/run/netns/$RN_NS"
  for d in "$(dirname "$BIN")" "$(dirname "$ROM")" "$STATE_DIR"; do
    case "$d/" in "$BASE"/* | "$ASSETS"/*) ;; *) dirs+=("$d") ;; esac
  done
  # shellcheck disable=SC2016 # expanded by the inner bash
  exec unshare --mount --propagation private -- bash -c "$(declare -f jail_mounts)"'
    n=$1; ns=$2; libs=$3; shift 3
    jail_mounts "$ns" "$libs" "${@:1:n}" || exit 125
    shift "$n"; cd / && exec "$@"' jail "${#dirs[@]}" "$ns" "${STATE:+$STATE_DIR/$STATE/lib}" "${dirs[@]}" "$@"
}

# ------------------------------------------------------------------ kill ----
# Resolve by /proc/<pid>/exe, NEVER by cmdline: a cmdline sweep matches this
# very script and, over ssh, the session running it (AGENTS.md rule 5).
reap() {
  local p n=0
  # One find, never a readlink fork per PID: that took 13.4 s at 1322 PIDs under
  # load and could not finish inside the unit's 90 s start-pre.
  for p in $(find /proc -mindepth 2 -maxdepth 2 -name exe \
    \( -lname "$BIN" -o -lname "$BIN (deleted)" \) \
    -printf '%h\n' 2>/dev/null | sed 's#^/proc/##' | grep -E '^[0-9]+$'); do
    # A standby emulator is SIGSTOPped and would never run to handle TERM.
    kill -CONT "$p" 2>/dev/null || true
    kill -TERM "$p" 2>/dev/null || true
    for _ in $(seq 40); do
      [ -e "/proc/$p" ] || break
      sleep 0.25
    done
    [ -e "/proc/$p" ] && kill -KILL "$p" 2>/dev/null || true
    n=$((n + 1))
  done
  [ "$n" -gt 0 ] && msg "reaped $n previous publisher(s)"
  rm -f "$PIDFILE"
  return 0
}

# ------------------------------------------------------------------- net ----
net_up() {
  [ "$NET" = on ] || return 0
  RN_NS="$RN_NS" bash "$TAPNET" up || die "rn-tapnet.sh up failed"
}

# criu installs its own CRIU chain inside the netns for the duration of a dump or
# restore and removes it on the way out. An ABORTED restore leaves it behind and
# the guest is then silently network-dead behind a perfectly healthy desktop.
sweep_criu_chain() {
  [ "$NET" = on ] || return 0
  [ -e "/run/netns/$RN_NS" ] || return 0
  local t
  for t in iptables ip6tables; do
    nsenter --net="/run/netns/$RN_NS" "$t" -S 2>/dev/null | grep -q '^-N CRIU' || continue
    nsenter --net="/run/netns/$RN_NS" "$t" -D INPUT -j CRIU 2>/dev/null || true
    nsenter --net="/run/netns/$RN_NS" "$t" -D OUTPUT -j CRIU 2>/dev/null || true
    nsenter --net="/run/netns/$RN_NS" "$t" -F CRIU 2>/dev/null || true
    nsenter --net="/run/netns/$RN_NS" "$t" -X CRIU 2>/dev/null || true
    msg "swept a leftover CRIU $t chain in netns $RN_NS"
  done
}

# --------------------------------------------------------------- restore ----
# Every guard below is a LOUD cold-boot fallback. A restore that cannot be
# proven valid must not be attempted: golden + binary + device set are ONE
# combination, and a wrong triple restores, renders a plausible frame and is
# wrong in ways no health check sees.
restore_eligible() {
  local s="$STATE_DIR/$STATE" tries
  [ -n "$STATE" ] || return 1
  # The budget is spent on ONE launcher: a changed one may try again.
  [ ! "$D/x11-runtime.sh" -nt "$BASE/.state-tries" ] || rm -f "$BASE/.state-tries"
  tries="$(cat "$BASE/.state-tries" 2>/dev/null || echo 0)"
  if [ "$tries" -ge 2 ]; then
    msg "restore: $tries restore launches without a healthy guest — COLD BOOT fallback"
    return 1
  fi
  if [ ! -d "$s/img" ] || [ ! -f "$s/disk-golden.dd" ]; then
    msg "restore: state '$STATE' assets missing under $s — COLD BOOT"
    return 1
  fi
  if ! grep -q "^$(md5sum "$BIN" | cut -d' ' -f1) " "$s/provenance.md5" 2>/dev/null; then
    msg "restore: emulator md5 not in $s/provenance.md5 (a rebuild orphans every image) — COLD BOOT"
    return 1
  fi
  return 0
}

# Refuse to serve an emulator that holds more than it was meant to.
assert_privs() {
  local p="$1" st
  st="$(cat "/proc/$p/status" 2>/dev/null)"
  if grep -qE '^Groups:[[:space:]]*$' <<<"$st" && grep -qE '^NoNewPrivs:[[:space:]]*1$' <<<"$st" &&
    grep -qE '^Seccomp:[[:space:]]*2$' <<<"$st" && ! grep -E '^Cap' <<<"$st" | grep -qvE '0000000000002?0{3}$' &&
    ! grep -h '^Seccomp:' "/proc/$p"/task/*/status | grep -qv '2$' &&
    grep -qE "^Uid:[[:space:]]+$(id -u "$RUNAS")[[:space:]]" <<<"$st"; then
    return 0
  fi
  kill -KILL "$p" 2>/dev/null || true
  rm -f "$PIDFILE"
  grep -E "^(Uid|Groups|NoNewPrivs|Seccomp|Cap...):" <<<"$st" >&2
  die "pid $p does not run as $RUNAS with no groups, no_new_privs, a filter and CAP_NET_RAW at most — stopped it"
}

do_restore() {
  local s="$STATE_DIR/$STATE" p
  echo $(($(cat "$BASE/.state-tries" 2>/dev/null || echo 0) + 1)) >"$BASE/.state-tries"
  sweep_criu_chain
  # The PAIRED disk — the reflink taken inside the very freeze window the memory
  # image was written in. A mismatched (memory, disk) pair is invisible to criu,
  # to the guest and to fsck, so safety is construction, never detection.
  fresh_run
  cp --reflink=always "$s/disk-golden.dd" "$DISK" || die "paired disk reflink failed"
  chown "$RUNAS" "$DISK"
  # …and the log, whose SIZE criu validates on every regular-file fd.
  cp "$s/previous.log" "$LOG" 2>/dev/null || : >"$LOG"
  chown "$RUNAS" "$LOG"
  # NEVER delete and re-create $SHM here: the restored process keeps its old
  # mapping, and a fresh file at the same path streams a FROZEN PICTURE FOREVER.
  # Written in place; criu wants the baked size, which a cut-short cold boot loses.
  [ -e "$SHM" ] || install -o "$RUNAS" -m 640 /dev/null "$SHM"
  [ ! -f "$s/fb.shm" ] || dd if="$s/fb.shm" of="$SHM" bs=1M conv=notrunc status=none
  rm -f "$PIDFILE"
  # criu RE-CREATES the veth pair (dumped as `--external veth[inner]:outer`), so
  # the one net_up just built has to go; net_up runs again afterwards.
  local ext=()
  if [ "$NET" = on ]; then
    ip link del "$RN_VETH_OUT" 2>/dev/null || true
    ext=(--join-ns "net:$JAIL_NETNS" --external "veth[$RN_VETH_INN]:$RN_VETH_OUT")
  fi
  # criu leaves a process whose image holds no supplementary groups with criu's
  # OWN, and no_new_privs is inherited the same way: give criu what the emulator
  # must have. assert_privs reads the result back.
  (in_jail setpriv --clear-groups --no-new-privs \
    criu restore -D "$s/img" -o restore.log -d --shell-job --file-locks \
    --manage-cgroups=ignore "${ext[@]}" --pidfile "$PIDFILE") || {
    msg "restore FAILED:"
    grep -iE '^Error' "$s/img/restore.log" 2>/dev/null | tail -8 >&2
    sweep_criu_chain
    return 1
  }
  p="$(cat "$PIDFILE")"
  assert_privs "$p"
  # criu restores the process in its job-control stop — it was SIGSTOPped for the
  # bake and it comes back that way. Nothing else wakes it.
  kill -CONT "$p" 2>/dev/null || true
  # criu deletes and re-creates the veth pair, with a new ifindex, and the host
  # end comes back BARE: no bridge port, no guard chain. ~90 ms, idempotent.
  net_up
  # The golden was baked with the HOST side of the NIC closed, because criu
  # cannot dump libpcap's AF_PACKET socket. Reopen it now, against the veth
  # rn-tapnet.sh has just re-established. The guest never knew.
  for _ in $(seq 1 20); do
    [ -S "$CTL" ] && break
    sleep 0.5
  done
  # One verb through the control socket both re-opens the NIC and VETS the
  # restore: a mamectl verb is acknowledged by the EMULATION thread after it has
  # been applied, so an OK here means the restored 68k is actually running its
  # queue, not merely that a process exists. That is what clears the restore
  # budget; a restore that never gets this far leaves the counter standing and
  # the third launch cold-boots, loudly.
  # FBSYNC first, and unconditionally: criu never copies the shm mapping but DOES
  # carry the publisher's private diff shadow, so a restored emulator republishes
  # nothing and the picture from before the kill streams on. One whole frame.
  python3 "$BASE/ctl.py" "$CTL" FBSYNC || msg "WARNING: FBSYNC failed — the stream may show the PRE-RESET picture"
  if [ "$NET" = on ]; then
    if python3 "$BASE/ctl.py" "$CTL" NETUP; then
      rm -f "$BASE/.state-tries"
    else
      msg "WARNING: NETUP failed — the guest is restored but OFFLINE, and the restore is NOT vetted"
    fi
  else
    if python3 "$BASE/ctl.py" "$CTL" PING; then
      rm -f "$BASE/.state-tries"
    else
      msg "WARNING: the restored guest did not answer PING — restore NOT vetted"
    fi
  fi
  msg "restored state=$STATE pid=$p"
  return 0
}

# ------------------------------------------------------------- cold boot ----
# A cold boot is NOT the exhibit. NeXTSTEP's SummaGraphics kernel server is
# loaded by the /etc/rc.local hook the disk carries, but nothing puts the
# digitiser into stream mode on a plain boot — only /NextAdmin/InstallTablet.app
# does (measured on the colour slab, 2026-08-25) — so a cold-booted station has
# a DEAD-RECKONED pointer that is exact only at ~50 px/s. It also takes ~135 s.
# The golden carries the enabled tablet in both the guest and the emulator, which
# is why restore is the reset and this is only the bounded fallback.
do_cold() {
  msg "COLD BOOT (degraded: relative pointer until the golden is re-baked)"
  fresh_run
  cp --reflink=auto "$COLD_DISK" "$DISK" || die "cold disk copy failed"
  chown "$RUNAS" "$DISK"
  : >"$LOG"
  chown "$RUNAS" "$LOG"
  # A fresh publisher gets a fresh mapping. Never on the RESTORE path (do_restore).
  rm -f "$SHM" "$CTL"
  install -o "$RUNAS" -m 640 /dev/null "$SHM"
  write_cfg
  [ -p "$AFIFO" ] || {
    rm -f "$AFIFO"
    mkfifo -m 660 "$AFIFO"
  }
  chown "$RUNAS" "$AFIFO"
  local pre=() logfd p
  [ "$NET" = on ] && pre=(nsenter --net="$JAIL_NETNS")
  local filter="$BASE/seccomp.bpf" # read inside the jail; a bake keeps the filter
  python3 -I "$KH_EMU/seccomp.py" "$filter" || die "no system call filter"
  # Last: from here on root opens nothing in the run dir by name.
  exec {logfd}>>"$LOG"
  chown -hR "$RUNAS" "$RUN"
  (
    unset DISPLAY
    export HOME="$RUN" SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
    export PREVIOUS_SHM_PATH="$SHM" PREVIOUS_CTL_SOCK="$CTL" PREVIOUS_AUDIO_FIFO="$AFIFO"
    export PREVIOUS_CTL_BTN_HOLD="$BTN_HOLD" PREVIOUS_CTL_BTN_GAP="$BTN_GAP"
    export PREVIOUS_CTL_KEY_HOLD="$KEY_HOLD" PREVIOUS_CTL_KEY_GAP="$KEY_GAP"
    trap '' HUP
    in_jail "${pre[@]}" \
      setpriv --reuid="$RUNAS" --regid="$RUNAS" --clear-groups --no-new-privs \
      --inh-caps=-all,+net_raw --ambient-caps=-all,+net_raw --bounding-set=-all,+net_raw \
      --seccomp-filter "$filter" \
      "$BIN"
  ) </dev/null >&"$logfd" 2>&1 {logfd}>&- &
  p=$!
  echo "$p" >"$PIDFILE"
  sleep 5
  [ -e "/proc/$p" ] || {
    echo "PREVIOUS FAILED TO START:" >&2
    tail -30 "/proc/self/fd/$logfd" >&2 || true
    exec {logfd}>&-
    return 1
  }
  exec {logfd}>&-
  assert_privs "$p"
  msg "cold boot started pid=$p"
  return 0
}

# ----------------------------------------------------------------- ready ----
wait_planes() {
  local i
  for i in $(seq 1 60); do
    [ -S "$CTL" ] && [ -s "$SHM" ] && return 0
    sleep 1
  done
  msg "WARNING: ctl socket or framebuffer never appeared"
  return 1
}

# The daemon's idle pauser owns standby once it is serving, but it cannot pause
# during its own start-up grace, and an unwatched emulator burns a whole core.
# Freeze the guest ourselves shortly after launch; the first visitor session's
# unconditional cont (streamhost idle.rs) wakes it.
arm_standby() {
  [ -n "${SH_IDLE_PAUSE_PIDFILE:-}" ] || return 0
  # Only after a RESTORE, which lands on the finished scene. A COLD boot takes
  # 135 s; frozen at 8 s it would be a black exhibit until someone visits.
  [ "$LAUNCHED_RESTORE" = 1 ] || return 0
  [ "${SH_IDLE_PAUSE_SECS:-60}" != 0 ] || return 0
  (
    sleep "$STANDBY_DELAY_S"
    local p e
    p="$(cat "$PIDFILE" 2>/dev/null || true)"
    [ -n "$p" ] || exit 0
    e="$(readlink "/proc/$p/exe" 2>/dev/null || true)"
    [ "${e% (deleted)}" = "$BIN" ] || exit 0
    kill -STOP "$p" 2>/dev/null || true
  ) >/dev/null 2>&1 &
}

# ------------------------------------------------------------------ main ----
case "${1:-}" in
  --config)
    write_cfg
    echo "$CFG"
    exit 0
    ;;
  --cold) STATE="" ;;
  "") : ;;
  *) die "unknown argument: $1" ;;
esac

[ -x "$BIN" ] || die "no emulator binary at $BIN"
ensure_user
# The emulator has to be able to TRAVERSE the station dir to reach $RUN. The
# live station dir is already 0755; a sandbox clone is typically 0700, and the
# symptom there is not "denied" anywhere useful — it is Previous logging
# `bind/listen … Permission denied` for the control socket and running on
# happily with no input plane at all. Execute-only grants no listing and no read.
chmod o+x "$BASE"

# …and be able to READ the immutable assets: Previous logs nothing about a ROM it
# cannot open and sits there with a live control socket and no framebuffer.
as_runas() { setpriv --reuid="$RUNAS" --regid="$RUNAS" --clear-groups "$@"; }
for f in "$BIN" "$ROM" "$COLD_DISK"; do
  as_runas test -r "$f" || die "$RUNAS cannot read $f (check the o+x bits on every directory above it)"
done
reap
net_up
[ -p "$AFIFO" ] || {
  rm -f "$AFIFO"
  mkfifo -m 660 "$AFIFO"
}
chown "$RUNAS" "$AFIFO" 2>/dev/null || true

if restore_eligible && do_restore; then
  LAUNCHED_RESTORE=1
else
  do_cold || die "cold boot failed"
fi
wait_planes || true
arm_standby
msg "up: pid=$(cat "$PIDFILE" 2>/dev/null) shm=$SHM ctl=$CTL audio=$AFIFO net=$NET/$RN_NS reset=criu:$STATE key=$KEY_HOLD/$KEY_GAP btn=$BTN_HOLD/$BTN_GAP"
