#!/bin/bash
# x11-runtime.sh — the tru64 tile launcher (Tru64 UNIX 5.1B on es40).
#
# A non-QEMU x11-runtime streamhost tile (IRIX/MAME was the first of that
# kind): the es40 AlphaServer ES40 emulator (fork Wnt/es40) run headless — NO
# window, NO X server (SDL_VIDEODRIVER=dummy), es40 publishes each finished
# frame into $SH_SHM_PATH itself (SH_CAPTURE=shm, src/gui/shmfb.h) and serves
# mamectl/1 input on $SH_MAMECTL_SOCK (SH_INPUT_BACKEND=mamesock,
# src/gui/ctlsock.h, MULTI-CLIENT: operator tools may inject beside the
# attached daemon). This tile's flash.rom carries NO arc autoboot script — SRM
# boots the disk/CD directly (dka0 / dka400).
#
# CHECKPOINT PHASE (since 2026-08-16): the install is done and every launch
# reflink-copies a read-only disk into a throwaway work dir, so each launch is
# pristine. With a checkpoint staged (assets/tru64/checkpoint/) it RESTORES an
# es40 savestate and lands the CDE desktop in ~5 s; without one it cold-boots
# the seed the long way (~7-10 min). The guest auto-logs into CDE (dtlogin's
# autoLogin resource in /etc/dt/config/Xconfig + passwordless root), so even
# the cold path needs no greeter. The install-era disk img/tru64.img is
# retained as the seed's lineage; nothing reads it at runtime.
#
# Installed byte-for-byte as /data/vms/streamhost/stations/tru64/x11-runtime.sh
# by scripts/streamhost-station.sh --x11. The shared runtime contract
# (ensure-station-x11.sh / stop-station-x11.sh) keys on FIXED pidfile names: the
# emulator pid lives in mame.pid — that is the x11-runtime pidfile name, not
# a claim that es40 is MAME — and liveness under SH_CAPTURE=shm is "mame.pid
# alive AND $SH_SHM_PATH non-empty". Kill ONLY by pidfile.
set -u

D="$(cd "$(dirname "$0")" && pwd)" # tile runtime dir (writable: pidfiles/shm)
ASSETS="${TRU64_ASSETS:-/data/vms/streamhost/assets/tru64}"
ES40="${TRU64_ES40:-$ASSETS/es40}"
LIBROOT="${TRU64_LIBROOT:-$ASSETS/root/usr/lib/x86_64-linux-gnu}"

# station.env exports SH_SHM_PATH / SH_MAMECTL_SOCK; default them for standalone runs.
SHM="${SH_SHM_PATH:-$D/fb.shm}"
CTL="${SH_MAMECTL_SOCK:-$D/ctl.sock}"
# es40 blocks on startup until BOTH serial ports have a client; pumps.py
# connects them and drains the consoles. The ports es40 LISTENS on come from
# es40.cfg — change them there and here together. The listen bind is the
# tile's atomic claim on the pair (this tile owns 21974/21975): a second es40
# fails loudly, never silently.
SER0="${TRU64_SER0:-21974}"
SER1="${TRU64_SER1:-21975}"
NETNS="${TRU64_NETNS:-tru64-rn}"
EMU_UID=$((400000 + 10#${SH_PORT#54}))

kill_pidfile() { # $1 = pidfile; kill ONLY the recorded pid, then WAIT for it.
  # The wait matters: an unchecked relaunch raced the dying predecessor's
  # serial listeners once and es40's serial bind fell back to an ephemeral
  # port (unchecked bind() upstream — fixed in the fork, but do not create
  # the race either).
  local pf="$1" p i
  [ -f "$pf" ] || return 0
  p="$(cat "$pf" 2>/dev/null || true)"
  if [ -n "$p" ] && [ -e "/proc/$p" ]; then
    kill -9 "$p" 2>/dev/null || true
    for i in $(seq 1 100); do
      [ -e "/proc/$p" ] || break
      sleep 0.1
    done
  fi
  : >"$pf"
}

# Fresh start: never leave a second es40/pump behind. pumps.py also self-exits
# the moment its es40 sockets die, so a missed pidfile cannot strand one.
kill_pidfile "$D/mame.pid"
kill_pidfile "$D/pumps.pid"

# Per-launch pristine state: throwaway work dir + reflink disk copy (COW on
# ZFS — instant; --sparse keeps the fallback cheap). The guest writes to the
# copy only; the source image is never opened for write.
#
# WHICH disk depends on whether a CHECKPOINT is staged:
#
#   checkpoint/{tru64.axp,tru64.img}  ->  restore. The savestate and the disk
#     it was baked from are a PAIR (serial-menu option 5 = save-and-exit, so no
#     guest write can land between them); es40 restores the memory image before
#     its main loop and skips the SRM decompress, landing the CDE desktop in
#     ~5 s. checkpoint/rom is part of the pair too — dpr.rom/flash.rom carry
#     state that es40 rewrites on exit.
#
#   otherwise                          ->  cold boot from img/tru64-seed.img,
#     the ~7-10 min SRM -> rc -> CDE autologin path this station shipped with.
#
# Deleting the checkpoint dir is therefore the whole rollback, and it needs no
# edit here. The install phase (2026-08-11/12) ran in the asset tree itself and
# mutated img/tru64.img in place; that disk — cleanly halted, autologin
# configured — IS the lineage of img/tru64-seed.img. TRU64_SEED /
# TRU64_CHECKPOINT pin different ones. es40.cfg's paths are relative, so they
# resolve against $WORK here.
SEED="${TRU64_SEED:-$ASSETS/img/tru64-seed.img}"
CKPT="${TRU64_CHECKPOINT:-$ASSETS/checkpoint}"
if [ -f "$CKPT/tru64.axp" ] && [ -f "$CKPT/tru64.img" ]; then
  DISK="$CKPT/tru64.img"
  BOOT="restore from checkpoint (~5 s to the CDE desktop)"
else
  DISK="$SEED"
  BOOT="cold boot from the seed (~7-10 min to the CDE desktop)"
fi
[ -f "$DISK" ] || {
  echo "FATAL: tru64 disk missing: $DISK" >&2
  exit 1
}
#
# es40 runs as its own user (docs/lab/ISOLATION.md): $WORK is its directory, and
# it sees that directory AS $D, which is also where it starts. So es40.cfg's
# relative paths and the ES40_* paths below are $D paths.
WORK="$D/emu"
rm -rf "$WORK" "$D/work"
mkdir -p "$WORK/img" "$WORK/rom"
cp --reflink=auto --sparse=always "$DISK" "$WORK/img/tru64.img"
cp --reflink=auto "$ASSETS/img/tru64os.iso" "$WORK/img/tru64os.iso"
if [ -d "$CKPT/rom" ] && [ "$DISK" = "$CKPT/tru64.img" ]; then
  cp "$CKPT/rom/"* "$WORK/rom/"
else
  cp "$ASSETS/rom/"* "$WORK/rom/"
fi
# Same card, same tap name; only the way es40 opens it differs (see the network below).
sed 's/type = "pcap"/type = "tap"/' "$ASSETS/es40.cfg" >"$WORK/es40.cfg"

rm -f -- "$SHM" "$CTL"

export SDL_VIDEODRIVER=dummy
export ES40_SHM_PATH="$SHM"
export ES40_CTL_SOCK="$CTL"
# es40's serial BREAK menu (save, load, exit) is off. For a checkpoint bake,
# create $D/serial-menu and relaunch; remove the file afterwards.
unset ES40_SERIAL_BREAK_MENU
[ -e "$D/serial-menu" ] && export ES40_SERIAL_BREAK_MENU=1
export ES40_TILE_NAME=tru64
# This guest's X pointer stack moves TWO screen pixels per injected PS/2 count
# (measured against XQueryPointer: 10/25/50/100/200 counts -> 20/50/100/200/400
# px, with X acceleration already flat at 1/1, so it is not acceleration).
# Without this the daemon's absolute pointer lands at twice the intended delta
# and clamps at the screen edge; with it, MOVEA is pixel-exact on even
# coordinates and 1 px short on odd ones (a count cannot express one pixel).
export ES40_POINTER_GAIN=2
if [ "$DISK" = "$CKPT/tru64.img" ]; then
  cp --reflink=auto "$CKPT/tru64.axp" "$WORK/checkpoint.axp"
  export ES40_RESTORE="$D/checkpoint.axp"
fi

# Guest network: the OFFLINE retronet bridge vmbr-rn. es40 opens the tap tru64-g
# in a network namespace of its own (kh-emu-netns); tru64-h is that
# namespace's way out, and rn-tapnet.sh enslaves it to vmbr-rn, so the guest is a
# retronet host (10.99.0.15, no default route) on real L2 with the gateway CT
# (10.99.0.2) while a fail-closed guard chain (TRU64RN-IN) drops every NEW flow it
# starts toward labhost.
# Both run before es40, and es40 never starts if either fails.
kh-emu-netns up "$NETNS" tru64-h tru64-g "$EMU_UID" &&
  "$D/rn-tapnet.sh" up || {
  echo "tru64 rn-tapnet up failed — refusing to start es40" >&2
  exit 1
}

ENVS=()
for name in "${!ES40_@}"; do ENVS+=(--env "$name"); done

# setsid detaches from this shell but stays inside ensure-station-x11.sh's qcap
# scope cgroup, so BindsTo= teardown still reaches everything started here.
setsid nohup kh-emu-run --dir "$D" --work --export "${SHM#"$D"/}" --export "${CTL#"$D"/}" \
  --forward "$SER0" --forward "$SER1" --netns "$NETNS" --dev /dev/net/tun "${ENVS[@]}" \
  tru64 -- /usr/bin/env LD_LIBRARY_PATH="$LIBROOT" "$ES40" \
  >"$D/es40.log" 2>&1 </dev/null &
P=$!
echo "$P" >"$D/mame.pid"

# es40 listens on both serial ports, in its own network namespace, and then waits
# until each has a client: pumps.py, through the runner's relay on the same two
# ports of labhost's loopback. Started before es40 listens, pumps.py would be cut
# off and end; an es40 without it is a black screen, so this is checked.
for port in "$SER0" "$SER1"; do
  for i in $(seq 1 100); do
    nsenter -t "$P" -n ss -ltnp 2>/dev/null | grep -q ":$port .*pid=$P," && continue 2
    [ -e "/proc/$P" ] || break
    sleep 0.1
  done
  echo "es40 serial port $port not bound by pid $P — refusing to continue:" >&2
  cat "$D/es40.log" >&2 || true
  exit 1
done
setsid nohup python3 "$D/pumps.py" "$SER0" "$SER1" >"$D/pumps.log" 2>&1 </dev/null &
echo $! >"$D/pumps.pid"
sleep 3
if [ ! -e "/proc/$P" ]; then
  echo "es40 FAILED:" >&2
  cat "$D/es40.log" >&2 || true
  exit 1
fi
echo "tru64 runtime up: es40 pid=$P pumps=$(cat "$D/pumps.pid") shm=$SHM ctl=$CTL boot=$BOOT"
