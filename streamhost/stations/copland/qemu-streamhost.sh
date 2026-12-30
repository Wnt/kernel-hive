#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Launch station 'copland' (slot 161): a Power Macintosh 9500 with Apple's Copland D11E4. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-17, built from cat7's branch and our patches in
# streamhost/qemu-patches/copland-cat7 (docs/guests/copland.md). The checkpoint needs that build.
#
# POINTER: Copland keeps the pointer as two 16.16 numbers, and draws it from there on every frame. kh-ramabs
# writes that pair (addr) and proves each move from Copland's own copy of it (watch). Both addresses belong to
# ONE cold boot: a new checkpoint has new ones (scripts/build-guests/copland/findptr.py finds them). With wrong
# ones the device refuses to write at all, it does not write somewhere else.
#
# NVRAM: a plain file that the guest may write, so every start gets a fresh copy.
# RESTART AND SHUT DOWN, chosen in the guest, bring the checkpoint back (KH_GUEST_OFF_LOADVM). A real restart would
# move the pointer's address.
# CLOCK: October 1996. Copland's file system does not accept a date much later than itself.
set -e
D=/data/vms/streamhost/stations/copland
A=/data/vms/streamhost/assets/copland
Q=/opt/qemu-museum-17
DISK=$D/disk.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/ptr.sock"
cp "$A/nvram.bin" "$D/nvram.bin"
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export KH_GUEST_OFF_LOADVM=golden
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run --rw "$D/nvram.bin" copland -- "$Q/bin/qemu-system-ppc" -L "$Q/share/qemu" \
  -name streamhost-copland \
  -M pm9500,nvram=$D/nvram.bin,copland-nvram=$A/nvram.bin -m 64 \
  -bios $A/pm9500.rom \
  -device ati-mach64-gt,bus=bandit@f2000000,addr=0xd,device-id=0x4758,romfile=$A/ati_mach_gt.rom \
  -drive file=$DISK,if=none,id=hd,format=qcow2 -device scsi-hd,drive=hd,bus=scsi.0,scsi-id=0 \
  -rtc base=1996-10-05T12:00:00 \
  -nic user,restrict=on -display dbus,p2p=on -audio none -serial null -monitor none \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ramabs,chardev=ptr0,addr=0x12e3038,watch=0x744930,layout=fixed32be,publish=watch,width=1152,height=870,settle-ms=8 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station copland qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54161 loadvm='${LOADVM:-<none>}'"
