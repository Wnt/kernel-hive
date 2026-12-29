#!/bin/bash
# install.sh: install Solaris 10 6/06 x86 from Sun's DVD without a hand on it, about 25 minutes with KVM. Run on labhost.
#
# The DVD reads its answers (Custom JumpStart) from a diskette made here of scripts/build-guests/ultra40/.
# GRUB gets two properties typed: DMA for the disc drive and the disk, both off by themselves on this controller.
# What makes the installation the museum's machine comes after: guest/ here, docs/guests/ultra40.md.
#   ULTRA40_ISO=<Solaris10_606_x86.iso> [WORK=/data/vms/build-ultra40] install.sh
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE"
SHA1=af8be4af3d4b8a55f9294a49379277bfcb2f85cf # archive.org item solaris-10-6-06-enterprise-system
ISO="${ULTRA40_ISO:-/data/assets-staging/ultra40/Solaris10_606_x86.iso}"
WORK="${WORK:-/data/vms/build-ultra40}"
Q="${QEMU_PREFIX:-/opt/qemu-museum-8}"

echo "$SHA1  $ISO" | sha1sum -c -
mkdir -p "$WORK"
[ ! -e "$WORK/disk.qcow2" ] || {
  echo "ultra40: $WORK/disk.qcow2 exists; move it away first" >&2
  exit 1
}

# ---- the diskette: rules.ok carries the System V sum of the rules above it ----
printf 'any - - profile finish.sh\n' >"$WORK/rules"
SUM="$(sum -s "$WORK/rules" | cut -d' ' -f1)"
{
  cat "$WORK/rules"
  echo "# version=2 checksum=$SUM"
} >"$WORK/rules.ok"
rm -f "$WORK/jumpstart.img"
mkfs.vfat -C -F 12 "$WORK/jumpstart.img" 1440 >/dev/null
MTOOLS_SKIP_CHECK=1 mcopy -i "$WORK/jumpstart.img" "$SRC/sysidcfg" "$SRC/profile" "$SRC/finish.sh" "$WORK/rules" "$WORK/rules.ok" ::

"$Q/bin/qemu-img" create -q -f qcow2 "$WORK/disk.qcow2" 12G
"$SRC/rig.sh" "$WORK" \
  -drive file="$ISO",if=ide,index=2,media=cdrom,readonly=on \
  -drive file="$WORK/jumpstart.img",if=floppy,format=raw,readonly=on -boot d
python3 "$SRC/install.py" "$WORK"
echo "ultra40: installed, $WORK/disk.qcow2. Next: docs/guests/ultra40.md, 'From the installation to the museum's machine'"
