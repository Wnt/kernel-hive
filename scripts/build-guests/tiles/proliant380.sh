#!/bin/bash
# Windows 2000 Server SP4 as a domain controller with an invented company (docs/guests/proliant380.md).
# Fetches and checks the disc, makes the answer floppy and the disc of our scripts, and starts the unattended
# Setup in a scratch directory. One step is by hand, see the end. The museum's disk was installed with these files
# on another computer (QEMU 11.2 without KVM); this script itself has not been run from end to end.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
A="$HERE/assets/proliant380"
W="${PROLIANT_STAGING:?a scratch directory}"
ADMIN_PW="${PROLIANT_ADMIN_PASSWORD:?a throwaway password for the guest, letters and digits only}"
mkdir -p "$W/media" "$W/cd"
ARCHIVE="$W/media/w2ksrv.7z"
ISO="$W/media/w2ksrv_sp4_sel_en.iso"
if [ ! -s "$ISO" ]; then
  [ -s "$ARCHIVE" ] || curl -fsSL -o "$ARCHIVE" \
    https://archive.org/download/X09-76804/2003-08_X09-76804_X09-64523_ZRMSSEL_EN.7z
  echo "b7b3473f57ca372c86459ea3efb6d98008abf081bdc13eac01f76b7eaebeee4e  $ARCHIVE" | sha256sum --check --status
  7z e -y -o"$W/media/x" "$ARCHIVE" >/dev/null
  # The image is raw sectors with subchannels, 2448 bytes each; the data are 2048 of them from byte 16
  python3 -I - "$ISO" "$W"/media/x/*.[mM][dD][fF] <<'PY'
import sys

with open(sys.argv[2], "rb") as src, open(sys.argv[1], "wb") as out:
    while len(sector := src.read(2448)) == 2448:
        out.write(sector[16:2064])
PY
fi
echo "73bca3a1da6fad9940900f9ff87586c56af963b4611cfbb1658cc8c7a9a71cb5  $ISO" | sha256sum --check --status

cp "$A"/*.CMD "$A"/*.VBS "$A"/*.INI "$A"/PEOPLE.TXT "$W/cd/"
mkdir -p "$W/cd/DOCS"
cp "$A"/docs/*.TXT "$W/cd/DOCS/"
for f in DCPROMO.TXT STEP1.REG STEP2.REG; do sed "s/@@ADMIN_PASSWORD@@/$ADMIN_PW/" "$A/$f.in" >"$W/cd/$f"; done
sed "s/@@ADMIN_PASSWORD@@/$ADMIN_PW/" "$A/WINNT.SIF.in" >"$W/WINNT.SIF"
find "$W/cd" "$W/WINNT.SIF" -type f -exec sed -i 's/\r*$/\r/' {} +
genisoimage -quiet -J -r -V KHIVE -o "$W/khive.iso" "$W/cd"
truncate -s 1474560 "$W/unattend.img"
mkfs.vfat -F 12 "$W/unattend.img" >/dev/null
mcopy -o -i "$W/unattend.img" "$W/WINNT.SIF" ::/WINNT.SIF

qemu-img create -q -f qcow2 "$W/disk.qcow2" 4G
cat <<TXT
Start the station's QEMU line (streamhost/stations/proliant380/qemu-streamhost.sh) on $W/disk.qcow2 with these added:
  -win2k-hack -boot order=cd,once=d -drive file=$W/unattend.img,if=floppy,format=raw,readonly=on
  -drive file=$ISO,if=ide,index=2,media=cdrom,readonly=on -drive file=$W/khive.iso,if=ide,index=3,media=cdrom,readonly=on
Setup, STEP1.CMD and dcpromo run by themselves and end in a sign-in window. Then, by hand:
  1. Sign in as Administrator and run C:\\KHIVE\\STEP2.CMD (the company, the shares, the desktop, automatic sign-in).
  2. Shut down. Start with the station's own line and our disc in the empty CD drive, run D:\\PREP.CMD, take the disc out.
  3. Lay the scene and capture it: docs/guests/proliant380.md, Checkpoint.
TXT
