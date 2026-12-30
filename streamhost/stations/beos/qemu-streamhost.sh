#!/bin/bash
# Launch tile 'beos' (VMID 143) QEMU with the streamhost display wiring.
# Kill only by pidfile.
#
# BeOS R5 Professional 5.0.3 (Be Inc., 2000) — the original behind the haiku
# station. Native x86 on the i440fx PC machine under KVM since 2026-12-29. The
# R5 kernel writes MSR 0 and has no handler for the #GP KVM gives for it, hence
# lenient-msrs=on (QEMU then ignores the write, as TCG does). Pentium III class,
# one CPU, 512 MB (R5 caps RAM well below 1 GB). PS/2 keyboard + mouse: R5 has
# no absolute-tablet driver; the pointer is driven relative through browser
# pointer-lock (pointerRel, the qnx pattern).
# std VGA is R5's "unsupported card" VESA stub at the vesa-settings mode
# 1024x768x16. NIC: rtl8139, driven by R5's own `rtl8139` driver -- NOT the
# ne2k_pci this station shipped with until 2026-08-23. ne2k_pci works fine while
# the link is idle, but under real traffic (a corpus page full of images) R5's
# `etherpci` driver loses the NE2000 receive ring and storms
# `etherpci_read: bad next packet!` -- 144,683 of them in one page load -- until
# the NIC is dead, the guest's MAC has aged out of the bridge FDB and QEMU is
# pegged at 100% CPU. It is a load-dependent bug: the same page loaded cleanly on
# a rig with -display none (more CPU for the guest) and killed the link every
# time under the production capture path. See docs/lab/retronet/STATION-beos.md.
# Sound: AC97 (R5's i801 driver). It needs museum-11 or later: before, the card held its
# interrupt line up and R5 hung in its first sound. See docs/guests/beos.md, also
# for the two blockers that had to be fixed INSIDE the volume (config_manager/isa
# removed; multiprocessor_support disabled so PCI IRQs route through the PIC).
#
# GOLDEN FIXTURE MODE (resetMode=loadvm):
#   * Boots the persistent tile-LOCAL golden qcow2 (NO -snapshot) so QMP
#     savevm/loadvm can create/restore the live "golden" reset point IN it. The
#     disk is a standalone qcow2 (no backing dep), a curated copy of the
#     installed volume which stays untouched at
#     /data/gallery-guests/Beos/beos-r5.qcow2.
#   * If a 'golden' snapshot exists, boots STRAIGHT INTO it (-loadvm golden -S,
#     frozen at the fixture until the daemon resumes it). The first-ever bake
#     (no snapshot yet) launches cold.
#   * DISK ON DMA: R5's ata driver does PIO one word at a time, a KVM exit each,
#     and that is slower than TCG. It takes DMA only from a disk and a controller
#     the BIOS has already set up for it, and it knows no mode above UDMA 4, while
#     QEMU's disk comes up in UDMA 5. So a cold boot is held before its first
#     instruction and set to UDMA 2 below; the golden then carries the setting.
#
# RETRONET BRIDGE (2026-08-22): n0 is a real bridged NIC on vmbr-rn, NOT slirp.
# rn-tapnet.sh (called `up` just below, idempotently, exactly like
# win98se/rn-tapnet.sh and solaris/rn-tapnet.sh) creates the persistent tap
# beosrn0, enslaves it to vmbr-rn, and installs a fail-closed guest-containment
# chain -- and FAILS THE LAUNCH if that chain does not verify, so QEMU never
# starts an uncontained guest. The guest is a DHCP client with a reservation on
# 10.99.0.16/24 and NO default route (retronet-dhcp withholds option 3), and it
# shares L2 with the gateway CT 10.99.0.2, so NetPositive resolves every name to
# the gateway and reads the museum corpus from its :80 origin. The -device is
# UNCHANGED (ne2k_pci, netdev=n0) -- only the netdev backend went user->tap,
# which is invisible to savevm/loadvm, so `loadvm golden` stays valid ON A
# TAP-NATIVE golden. (The pre-swap slirp golden does NOT loadvm on the tap; a
# fresh tap-native golden was cold-baked 2026-08-22 -- see
# docs/lab/retronet/STATION-beos.md.)
#
# EXEC CHANNEL rides the same bridge: BeOS R5's own telnetd, reached by labctl
# at 10.99.0.16:23 (exec_kind beos_telnet). It is labhost-INITIATED, so its
# replies pass the guard chain as ESTABLISHED while every NEW flow the guest
# starts toward labhost stays dropped.
set -e
D=/data/vms/streamhost/stations/beos
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
LOADVM="-S" # cold: held for the DMA setting below
qemu-img snapshot -l "$D/beos-golden.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# Retronet link: create/enslave the vmbr-rn tap + arm the guest-containment
# chain BEFORE QEMU opens it (script=no means QEMU attaches to an EXISTING tap,
# it does not create one). Idempotent; runs as root under streamhost@ and the
# bring-up manual path alike. Fail-closed under `set -e`: if it cannot verify
# containment it exits non-zero and QEMU never starts.
bash "$D/rn-tapnet.sh" up
# UNIQUE per-station MAC on vmbr-rn. The whole QEMU fleet otherwise boots QEMU's
# one default MAC, and two of them on one bridge collapse to a single FDB entry --
# unicast flaps between taps and per-MAC DHCP reservations collide. The real
# per-station value is box-local (registry/local.env RN_BEOS_MAC, gitignored, on
# the retronet MAC scheme 52:4e:<last IP octet>); the committed fallback below is
# a scrubbed placeholder. The MAC is ALSO baked into the golden's device vmstate --
# loadvm restores THAT regardless of this mac=, so the golden was cold re-baked
# with it and this mac= must MATCH (cold boot vs loadvm agreement). See
# docs/lab/retronet/STATION-beos.md and WEB-PROXY.md.
RN_BEOS_MAC="02:00:00:00:00:10" # placeholder (committed); real value from local.env
RN_LOCAL_ENV=/data/kernel-hive/registry/local.env
if [ -f "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^[[:space:]]*RN_BEOS_MAC=//p' "$RN_LOCAL_ENV" | tail -1 | tr -d '\042\047')"
  [ -n "$_m" ] && RN_BEOS_MAC="$_m"
fi
# EXEC-CHANNEL PASSWORD. `labctl exec beos` logs into R5's own telnetd as
# $RN_BEOS_EXEC_USER, and the password must NOT live in the committed registry,
# so the launcher republishes it from the gitignored local.env into the station
# dir on every start (same rule and shape as rhapsody's serial-exec.passwd).
# Written 0600 and root-owned; labctl reads it, nothing else does.
_bp="$(sed -n 's/^[[:space:]]*RN_BEOS_EXEC_PASS=//p' "$RN_LOCAL_ENV" 2>/dev/null | tail -1 | tr -d '\042\047')"
if [ -n "$_bp" ]; then
  (
    umask 077
    printf '%s\n' "$_bp" >"$D/telnet-exec.passwd"
  )
fi
unset _bp
# streamhost display fast-poll: dbus poll every SH_DBUS_UPDATE_MS ms. On the
# host package this is pve quilt slot 0047; on this station's own build it is
# qemu-patch 0001, which the build MUST carry or the tile silently falls back
# to the stock 30 ms scan.
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"

# ---------------------------------------------------------------- pointer ----
# ABSOLUTE pointer with no absolute device, no hardware cursor and no control
# loop: `-device kh-ramabs` writes the commanded pixel into BeOS R5's OWN
# pointer coordinate in guest RAM (two little-endian int32, layout point32le)
# and injects one 1-unit PS/2 nudge so app_server republishes it. The hotspot
# (measured (1,0) on R5's arrow) never enters the path.
#
# THE ADDRESS IS BOUND TO THE GOLDEN. `loadvm golden` restores RAM verbatim, so
# the guest-physical address is fixed for the life of THAT checkpoint and no
# longer; re-baking the golden REQUIRES re-deriving it (recipe:
# docs/lab/BEOS-ABSOLUTE-POINTER.md, about twenty minutes).
#
# FAIL CLOSED, TWICE. If KH_RAMABS_ADDR is unset the device is not added at all
# and the station keeps its relative pointer -- which is how this launcher is
# safe to deploy BEFORE the golden that names an address exists. And when it IS
# set, kh-ramabs still verifies the address at connect (the value must be a
# plausible on-screen point, and a probe publish must land) and refuses every
# write otherwise rather than scribbling on guest memory.
#
# SINGLE INJECTOR (BINDING): while $D/ptr.sock is connected this device owns the
# guest pointer. No rel bridge, no QMP input-send-event, no labctl pointer
# helper may push motion or button edges at the same mouse.
PTR_ARGS=()
if [ -n "${KH_RAMABS_ADDR:-}" ]; then
  rm -f "$D/ptr.sock"
  PTR_ARGS=(
    -chardev "socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off"
    -device "kh-ramabs,chardev=ptr0,addr=$KH_RAMABS_ADDR,layout=point32le,width=1024,height=768,nudge-units=1,nudge-px=1,settle-ms=${KH_RAMABS_SETTLE_MS:-24}"
  )
fi
# shellcheck disable=SC2086 # $LOADVM must word-split
nohup kh-emu-run beos -- "${BEOS_QEMU:-/opt/qemu-museum-12/bin/qemu-system-x86_64}" \
  -L /opt/qemu-beos/share/qemu \
  -name streamhost-beos \
  -accel kvm,lenient-msrs=on -m 512 -smp 1 \
  -machine pc-i440fx-11.0 -cpu pentium3 \
  -rtc base=localtime \
  -drive file=$D/beos-golden.qcow2,format=qcow2,if=ide,index=0 -boot c \
  -vga std \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 \
  -netdev tap,id=n0,ifname=beosrn0,script=no,downscript=no -device rtl8139,netdev=n0,mac="$RN_BEOS_MAC" \
  -device AC97,audiodev=snd0 \
  -serial file:$D/serial.log \
  $LOADVM \
  "${PTR_ARGS[@]}" \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
if [ "$LOADVM" = "-S" ]; then
  python3 - "$D/qmp.sock" <<'PY'
# The master disk: IDENTIFY, a soft reset, SET FEATURES "transfer mode UDMA 2" (without the first
# two QEMU's drive does not take the third). Then the PIIX3's PCI command (bus master) and UDMA enable.
import json, socket, sys
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
f = s.makefile("rw")
f.readline()
io = """o /b 0x1f6 0xa0; o /b 0x1f7 0xec; i /b 0x1f7; o /b 0x3f6 6; o /b 0x3f6 2; i /b 0x1f7
o /b 0x1f6 0xa0; o /b 0x1f1 3; o /b 0x1f2 0x42; o /b 0x1f7 0xef; i /b 0x1f7
o /w 0xcf8 0x80000904; o /h 0xcfc 7; o /w 0xcf8 0x80000948; o /b 0xcfc 1""".replace("\n", ";")
hmp = [("human-monitor-command", {"command-line": c.strip()}) for c in io.split(";")]
for name, args in [("qmp_capabilities", {}), *hmp, ("cont", {})]:
    f.write(json.dumps({"execute": name, "arguments": args}) + "\n")
    f.flush()
    while "event" in json.loads(f.readline()):
        pass
PY
fi
echo "tile beos qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54143 loadvm='$LOADVM' (golden, no -snapshot)"
