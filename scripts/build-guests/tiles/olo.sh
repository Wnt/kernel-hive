#!/usr/bin/env bash
# =============================================================================
# build-guests/tiles/olo.sh — build the Olo 2026.12.20 exhibit on Fedora 45.
#
# WHAT THIS BUILD IS: a real INSTALL, not a live image. Fedora's Cloud Base image
# (qcow2) is booted once with a NoCloud seed, upstream's own headless installer
# (`olo-installer --console --yes --login-screen`) puts the Olo desktop and its
# login screen on it, the guest is made exhibit-safe, logged in once, composed into
# a scene (Olo Browser on http://search.retronet/ behind a focused Olo Terminal) and
# `savevm golden` is taken ON THE PRODUCTION LAUNCHER'S DEVICE SET. olo.qcow2 is
# the system disk AND the carrier of the golden vmstate (virtio-blk is the only
# writable disk, so savevm puts the vmstate there).
#
# PROOF STATUS: every step below was performed BY HAND on labhost on 2026-12-21
# (ledger: docs/lab/OLO-WAVE.md; the guest files in tiles/olo/ are the exact files
# installed then). THIS SCRIPT AS A WHOLE HAS NOT YET BEEN RUN END-TO-END. Two
# glue steps are this script's own and were not part of the hand run: the reboot +
# first login between guest config and the exhibit-settings edit (the hand run had
# logged in once earlier), and the download of media that were already staged.
#
# FACTS THAT COST TIME (keep them):
#   * SOFTWARE RENDERING. Olo's compositor refuses a software EGL device. Two env
#     vars put it on upstream's own test-seat path (llvmpipe on the virtio-gpu KMS
#     node): OLO_TEST_SEAT=seat0 + ANVIL_DRM_DEVICE=/dev/dri/card0, in
#     /etc/environment (the session, via pam_env) AND in an olo-login drop-in (the
#     greeter). Both files are in tiles/olo/.
#   * VMSTATE SIZE. Linux does not zero freed pages, so a guest that just filled
#     its page cache makes savevm store all of it (3.86 GiB first bake). The guest
#     boots with init_on_free=1 (grubby) and runs `echo 3 > drop_caches` right
#     before `stop; savevm`: freed pages are zero pages, which the vmstate skips
#     (shipped bake: 1.5 GiB).
#   * app_server.json exists only after the first login and is REWRITTEN on exit,
#     so the exhibit settings are edited with olo-login stopped.
#   * ABSOLUTE POINTER: QMP input-send-event abs axes over 0..32767 (tiles/olo/
#     qmp-abs-click), never labqmp mouserel (drifts).
#
# PINNED DEVICE SET: streamhost/stations/olo/qemu-streamhost.sh is the truth. The
# golden is baked by RUNNING that launcher (OLO_DIR/OLO_NAME/OLO_SSH_PORT/OLO_TAP
# point it at this build), so the device set cannot drift from production. The
# install phase uses a private launcher with the SAME machine/video/usb/audio/rng
# devices and ONE unrestricted slirp NIC + the seed CD; it is never snapshotted.
#
# Inputs (staged by this script, sha256-verified; never committed):
#   $STAGE_DIR/Fedora-Cloud-Base-Generic-45-1.4.x86_64.qcow2
#   $STAGE_DIR/olo-installer-x86_64
#   $STAGE_DIR/olo-2026.12.20-7e5956e6-x86_64.tar.zst (+ .sha256, fetched)
#   $STAGE_DIR/olo-wallpapers-2026.12.20-7e5956e6.tar.zst
#   /root/.ssh/gallery_guest_key(.pub), genisoimage, qemu-img, curl
# Output:
#   /data/gallery-guests/Olo/olo.qcow2   (system disk; holds `golden`)
#
# Safety: one namespaced /data/vms/sandbox dir; QEMU is stopped ONLY through this
# build's pidfile (after checking /proc/<pid>/exe); the launcher's tap and the ssh
# hostfwd port must be free/claimed by YOU (the build refuses a busy port). An
# existing output is refused unless FORCE=1 (then it is backed up first).
#
# Usage: scripts/build-guests/tiles/olo.sh [--dry-run]
# Overrides: OLO_STAGE_DIR OLO_GUEST_DIR OLO_WORK_DIR OLO_SSH_PORT OLO_TAP
#   GALLERY_KEY FORCE=1 KEEP_WORK=1
# =============================================================================
set -euo pipefail

OS_ID="olo"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
FILES="$HERE/olo"
LABQMP="${LABQMP:-$REPO/scripts/lib/labqmp.py}"
FBWAIT="$REPO/scripts/dev/fb-wait.py"
QMPTYPE="$REPO/scripts/dev/qmp-type.py"
LAUNCHER="$REPO/streamhost/stations/olo/qemu-streamhost.sh"

STAGE_DIR="${OLO_STAGE_DIR:-/data/assets-staging/olo}"
GUEST_DIR="${OLO_GUEST_DIR:-/data/gallery-guests/Olo}"
OUT="$GUEST_DIR/olo.qcow2"
GALLERY_KEY="${GALLERY_KEY:-/root/.ssh/gallery_guest_key}"
SSH_PORT="${OLO_SSH_PORT:-5928}"
TAP="${OLO_TAP:-olorn0}"
FORCE="${FORCE:-0}"
KEEP_WORK="${KEEP_WORK:-0}"
DRY_RUN=0
[ "${1:-}" = "--dry-run" ] && DRY_RUN=1
STAMP="$(date +%s)"
WORK="${OLO_WORK_DIR:-/data/vms/sandbox/build-${OS_ID}-${STAMP}}"
VM="$WORK/vm" # holds olo.qcow2, seed.iso, qmp.sock, qemu.pid (the launcher's OLO_DIR)
QMP="$VM/qmp.sock"
PIDFILE="$VM/qemu.pid"
FB_W=1280
FB_H=800

# name | bytes | sha256 | url
FEDORA=Fedora-Cloud-Base-Generic-45-1.4.x86_64.qcow2
INSTALLER=olo-installer-x86_64
BUNDLE=olo-2026.12.20-7e5956e6-x86_64.tar.zst
WALLP=olo-wallpapers-2026.12.20-7e5956e6.tar.zst
FEDORA_URL=https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Cloud/x86_64/images
OLO_URL=https://github.com/benmyles/olo/releases/download/v2026.12.20
MEDIA=(
  "$FEDORA|606732288|50bdc5e70f6a24f540932d15411c1c6ae9fcfa40fb990d876d83c5cc823b2ad0|$FEDORA_URL/$FEDORA"
  "$INSTALLER|50692944|23babaf416831569cd74a703b45b62c5a6671f21ee78c10e89cfb516682d889f|$OLO_URL/$INSTALLER"
  "$BUNDLE|711444640|a4f77390166a61736ee3a883907ebabd5859e3827ea920f7ede1794b27bb0339|$OLO_URL/$BUNDLE"
  "$WALLP|1668210023|fa0f6e8757e678fc39dc963e023708f8df112a729c0ed2544b21f1dcd9927b09|$OLO_URL/$WALLP"
)

log() { printf '[build:%s %(%H:%M:%S)T] %s\n' "$OS_ID" -1 "$*" >&2; }
die() {
  printf '[build:%s ERROR] %s\n' "$OS_ID" "$*" >&2
  exit 1
}
qmp() { python3 "$LABQMP" "$QMP" "$@"; }
shot() { qmp shot "$WORK/$1.ppm" >/dev/null; }
settle() { python3 "$FBWAIT" --qmp "$QMP" --settle "${1:-3}" --timeout "${2:-120}" >&2; }
typed() { python3 "$QMPTYPE" --qmp "$QMP" --wait 1 --out "$WORK/type" "$1" >/dev/null; }
click() { python3 "$FILES/qmp-abs-click" "$QMP" "$1" "$2" "$FB_W" "$FB_H"; }
sha_of() { sha256sum "$1" | awk '{print $1}'; }

SSH_OPTS=(-i "$GALLERY_KEY" -p "$SSH_PORT" -o IdentitiesOnly=yes -o BatchMode=yes
  -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=4)
SCP_OPTS=(-i "$GALLERY_KEY" -P "$SSH_PORT" -o IdentitiesOnly=yes -o BatchMode=yes
  -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR)
g() { ssh -n "${SSH_OPTS[@]}" olo@127.0.0.1 "$@"; } # run in the guest as olo
# shellcheck disable=SC2029 # callers pass the remote command; client-side expansion is intended
gi() { ssh "${SSH_OPTS[@]}" olo@127.0.0.1 "$@"; } # same, stdin passes through
gput() { scp -q "${SCP_OPTS[@]}" "$@"; }

# poll CMD... every 2 s until it succeeds or DEADLINE seconds pass (never a blind sleep)
poll() {
  local deadline="$1" what="$2" end
  shift 2
  end=$((SECONDS + deadline))
  until "$@" >/dev/null 2>&1; do
    [ "$SECONDS" -lt "$end" ] || die "timed out after ${deadline}s waiting for: $what"
    sleep 2
  done
}

# --- process control (this build's pidfile ONLY; never pkill) ---------------
qemu_pid() {
  local pid=""
  [ -s "$PIDFILE" ] && pid="$(cat "$PIDFILE" 2>/dev/null || true)"
  [ -n "$pid" ] && [ "$(basename "$(readlink "/proc/$pid/exe" 2>/dev/null || true)")" = qemu-system-x86_64 ] && echo "$pid"
  return 0
}
stop_qemu() {
  local pid
  pid="$(qemu_pid)"
  if [ -n "$pid" ]; then
    kill -TERM "$pid" 2>/dev/null || true
    for _ in $(seq 1 40); do
      kill -0 "$pid" 2>/dev/null || break
      sleep 0.25
    done
    kill -0 "$pid" 2>/dev/null && kill -KILL "$pid" 2>/dev/null || true
  fi
  rm -f "$QMP" "$PIDFILE"
}
cleanup() {
  stop_qemu
  if [ "$KEEP_WORK" = 1 ]; then log "KEEP_WORK=1: kept $WORK"; else rm -rf "$WORK"; fi
}
trap cleanup EXIT INT TERM
qemu_gone() { [ -z "$(qemu_pid)" ]; }

# --- preflight --------------------------------------------------------------
for b in qemu-system-x86_64 qemu-img python3 sha256sum curl awk genisoimage ssh scp ss; do
  command -v "$b" >/dev/null 2>&1 || die "missing host tool: $b"
done
for f in "$LABQMP" "$FBWAIT" "$QMPTYPE" "$LAUNCHER" "$GALLERY_KEY" "$GALLERY_KEY.pub" "$FILES/kh-olo-scene"; do
  [ -s "$f" ] || die "missing input: $f"
done
[ ! -e "$WORK" ] || die "work dir already exists: $WORK"
if ss -Hltn "sport = :$SSH_PORT" | grep -q .; then die "ssh hostfwd port $SSH_PORT is busy (claim a free one: OLO_SSH_PORT)"; fi
[ ! -e "$OUT" ] || [ "$FORCE" = 1 ] || die "output exists: $OUT (set FORCE=1 to replace it safely)"

# --- stage 0: media (size AND sha256 decide; fetch only what is missing) ----
mkdir -p "$STAGE_DIR"
for row in "${MEDIA[@]}"; do
  IFS='|' read -r name bytes sha url <<<"$row"
  f="$STAGE_DIR/$name"
  if [ ! -e "$f" ]; then
    if [ "$DRY_RUN" = 1 ]; then
      log "stage 0 (dry-run): would fetch $url"
      continue
    fi
    log "stage 0: fetching $url"
    curl -fL --retry 2 --connect-timeout 20 -o "$f.part-$STAMP" "$url" || die "fetch failed: $url"
    mv "$f.part-$STAMP" "$f"
  fi
  [ "$(stat -c %s "$f")" = "$bytes" ] || die "size mismatch: $f"
  [ "$(sha_of "$f")" = "$sha" ] || die "sha256 mismatch: $f"
  log "stage 0: verified $name"
done
SHA_FILE="$STAGE_DIR/$BUNDLE.sha256"
if [ ! -s "$SHA_FILE" ] && [ "$DRY_RUN" = 0 ]; then
  curl -fL --connect-timeout 20 -o "$SHA_FILE" "$OLO_URL/$BUNDLE.sha256" || die "fetch failed: $BUNDLE.sha256"
fi
if [ "$DRY_RUN" = 1 ]; then
  log "dry-run: preflight + media ok. Stages: 1 disk+seed, 2 install boot, 3 olo-installer, 4 wallpapers," \
    "5 guest config + reboot + first login, 6 exhibit settings, 7 production boot + scene + savevm golden," \
    "8 restore proof, 9 publish to $OUT"
  exit 0
fi
mkdir -p "$VM"
log "work=$WORK ssh=127.0.0.1:$SSH_PORT tap=$TAP"

# --- stage 1: disk + NoCloud seed -------------------------------------------
log "stage 1: olo.qcow2 (24G) and the cidata seed"
qemu-img convert -f qcow2 -O qcow2 "$STAGE_DIR/$FEDORA" "$VM/olo.qcow2"
qemu-img resize -q "$VM/olo.qcow2" 24G
mkdir "$WORK/seed"
cp "$FILES/meta-data" "$WORK/seed/meta-data"
PUB="$(cat "$GALLERY_KEY.pub")"
while IFS= read -r line; do
  case "$line" in
    *"<contents of "*) printf '      - %s\n' "$PUB" ;;
    *) printf '%s\n' "$line" ;;
  esac
done <"$FILES/user-data.example" >"$WORK/seed/user-data"
genisoimage -quiet -output "$VM/seed.iso" -volid cidata -joliet -rock "$WORK/seed/user-data" "$WORK/seed/meta-data"

# --- install-phase launcher: production machine/video/usb/audio, one open slirp NIC
launch_install() {
  rm -f "$QMP" "$PIDFILE"
  nice -n 5 qemu-system-x86_64 \
    -name "build-${OS_ID}-${STAMP}" \
    -enable-kvm -m 4096 -smp cores=4,sockets=1 \
    -machine pc-q35-11.0 -cpu host \
    -drive file="$VM/olo.qcow2",if=none,id=hd0,format=qcow2,cache=writeback,discard=unmap \
    -device virtio-blk-pci,drive=hd0,bootindex=1 \
    -drive file="$VM/seed.iso",media=cdrom,if=none,id=cd0,readonly=on \
    -device ide-cd,drive=cd0,bus=ide.1 \
    -device virtio-vga,xres=1280,yres=800 \
    -display none -audiodev none,id=snd0 \
    -device qemu-xhci,id=xhci \
    -device usb-kbd,bus=xhci.0 \
    -device usb-tablet,bus=xhci.0 \
    -device intel-hda,id=hda -device hda-duplex,bus=hda.0,audiodev=snd0 \
    -object rng-random,id=rng0,filename=/dev/urandom \
    -device virtio-rng-pci,rng=rng0 \
    -netdev user,id=n0,hostfwd=tcp:127.0.0.1:"$SSH_PORT"-:22 -device virtio-net-pci,netdev=n0,id=net0 \
    -boot menu=off,strict=on \
    -qmp "unix:$QMP,server=on,wait=off" -pidfile "$PIDFILE" \
    >"$WORK/qemu-install.log" 2>&1 &
  poll 20 "install QEMU qmp+pidfile" test -S "$QMP" -a -s "$PIDFILE"
}
# --- production launcher: the repo's own, so the device set cannot drift
launch_prod() {
  OLO_DIR="$VM" OLO_NAME="build-${OS_ID}-${STAMP}" OLO_SSH_PORT="$SSH_PORT" OLO_TAP="$TAP" \
    bash "$LAUNCHER" >"$WORK/launcher.log" 2>&1 || {
    tail -n 20 "$WORK/launcher.log" >&2
    die "production launcher failed"
  }
}
guest_ssh_up() { g true; }
boot_id() { g cat /proc/sys/kernel/random/boot_id; }
# type the password at Olo's login screen once it is drawn, then wait for the session
login() {
  poll 240 "olo-login active" g systemctl is-active --quiet olo-login
  settle 3 120
  shot loginscreen
  typed 'olo\n'
  poll 120 "olo-deskbar (session up)" g pgrep -u olo -x olo-deskbar
  settle 3 120
}

# --- stage 2: install boot --------------------------------------------------
log "stage 2: boot the install rig (unrestricted slirp + seed) and wait for sshd"
launch_install
poll 300 "guest sshd" guest_ssh_up
g 'cloud-init status --wait' >/dev/null 2>&1 || true

# --- stage 3: upstream's installer ------------------------------------------
log "stage 3: olo-installer (needs the internet for dnf; ~2.5 min)"
gput "$STAGE_DIR/$INSTALLER" "$STAGE_DIR/$BUNDLE" "$SHA_FILE" olo@127.0.0.1:
gi 'chmod +x olo-installer-x86_64 && ./olo-installer-x86_64 --console --yes --login-screen --without-wallpapers --bundle /home/olo/'"$BUNDLE" \
  >"$WORK/olo-installer.log" 2>&1 || {
  tail -n 30 "$WORK/olo-installer.log" >&2
  die "olo-installer failed (log: $WORK/olo-installer.log)"
}

# --- stage 4: wallpaper pack (what the installer does without --without-wallpapers)
log "stage 4: wallpaper pack into ~/.local"
gi 'mkdir -p ~/.local && zstd -dc | tar -x -C ~/.local --strip-components=1' <"$STAGE_DIR/$WALLP"

# --- stage 5: guest config as root, then reboot + first login ---------------
log "stage 5: software render, no cloud-init, NM keyfiles, init_on_free, helpers"
g 'rm -rf ~/stage && mkdir ~/stage'
gput "$FILES"/{10-software-render.conf,environment,retronet.nmconnection,slirp.nmconnection,kh-olo-ipc,kh-olo-run,kh-olo-scene} olo@127.0.0.1:stage/
gi sudo bash -s <<'ROOT'
set -euo pipefail
S=/home/olo/stage
install -d /etc/systemd/system/olo-login.service.d
install -m 644 "$S/10-software-render.conf" /etc/systemd/system/olo-login.service.d/10-software-render.conf
cat "$S/environment" >>/etc/environment
touch /etc/cloud/cloud-init.disabled
rm -f /etc/NetworkManager/system-connections/cloud-init-*.nmconnection
install -m 600 "$S/retronet.nmconnection" "$S/slirp.nmconnection" /etc/NetworkManager/system-connections/
grubby --update-kernel=ALL --args=init_on_free=1
systemctl disable --now dnf-makecache.timer
install -m 755 "$S/kh-olo-ipc" "$S/kh-olo-run" "$S/kh-olo-scene" /usr/local/bin/
rm -rf "$S" /home/olo/olo-installer-x86_64 /home/olo/olo-*.tar.zst* /home/olo/*.log
dnf clean all
fstrim -av
ROOT
log "stage 5: reboot (init_on_free + software render take effect), log in ONCE so app_server.json exists"
BID="$(boot_id)"
g sudo systemctl reboot >/dev/null 2>&1 || true
rebooted() { [ "$(boot_id)" != "$BID" ]; }
poll 300 "guest to come back from reboot" rebooted
login
poll 60 "olo app_server.json" g test -s .config/olo/app_server.json

# --- stage 6: exhibit settings, session STOPPED, then power off -------------
log "stage 6: exhibit settings (olo-login stopped; app_server rewrites the file on exit)"
g sudo systemctl stop olo-login
gi python3 - .config/olo/app_server.json <"$FILES/exhibit-settings"
g 'sync; sudo systemctl poweroff' >/dev/null 2>&1 || true
poll 120 "install QEMU to power off" qemu_gone
rm -f "$QMP" "$PIDFILE"

# --- stage 7: bake `golden` on the PRODUCTION launcher ----------------------
log "stage 7: production launcher cold boot, login, scene, savevm golden"
launch_prod
poll 300 "guest sshd (production device set)" guest_ssh_up
login
g /usr/local/bin/kh-olo-scene >"$WORK/scene.txt"
settle 3 60
click 700 600
typed 'clear\n'
settle 3 60
g ': > ~/.bash_history; sync; sudo sh -c "echo 3 > /proc/sys/vm/drop_caches"'
qmp stop >/dev/null
shot baseline
qmp savevm golden >/dev/null
qmp querysnap | grep -qw golden || die "savevm did not create the golden tag"
vmsize="$(qemu-img snapshot -l -U "$VM/olo.qcow2" | awk '$2 == "golden" {print $3 " " $4}')"
case "$vmsize" in "" | 0\ *) die "golden vmstate missing or 0 bytes on olo.qcow2: '$vmsize'" ;; esac
log "stage 7: golden baked, VM_SIZE=$vmsize (ledger: 1.5 GiB)"
qmp cont >/dev/null

# --- stage 8: restore proof (FRESH process, frame before cont is byte-identical)
log "stage 8: dirty the scene, kill by pidfile, restore golden in a fresh QEMU"
typed 'echo dirty-scene\n'
settle 2 30
shot dirty
cmp -s "$WORK/baseline.ppm" "$WORK/dirty.ppm" && die "dirty frame equals baseline — input never reached the guest"
stop_qemu
launch_prod # the launcher now adds `-loadvm golden -S`
shot restored
cmp "$WORK/baseline.ppm" "$WORK/restored.ppm" || die "restored frame is NOT byte-identical to the baseline"
log "stage 8: PROVEN — restored frame byte-identical to the baseline"
qmp cont >/dev/null
poll 120 "guest sshd after restore" guest_ssh_up
log "stage 8: sshd answers after restore: $(g uname -sr)"
stop_qemu

# --- stage 9: atomic publish ------------------------------------------------
mkdir -p "$GUEST_DIR"
if [ -e "$OUT" ]; then
  backup="$OUT.bak-$(date +%Y%m%d-%H%M%S)"
  log "stage 9: backup existing output -> $backup"
  mv "$OUT" "$backup"
fi
mv "$VM/olo.qcow2" "$OUT.part-$STAMP"
mv "$OUT.part-$STAMP" "$OUT"
log "PROVEN output: $OUT"
qemu-img info "$OUT" | sed -n '1,6p'
qemu-img snapshot -l "$OUT"
