#!/bin/bash
# Launch station 'ultra40' (slot 160): Sun Ultra 40, Solaris 10 6/06 x86 with the Java Desktop System. Kill only by pidfile.
#
# The emulator is /opt/qemu-museum-8, docs/lab/MUSEUM-QEMU.md, with KVM: the guest runs on the host's own processor.
# -cpu Opteron_G1 is QEMU's first-generation single-core Opteron; the name and the 2.0 GHz are the Opteron 246 of Sun's
# smallest Ultra 40. Do not add vendor=AuthenticAMD: 32-bit programs then use AMD's SYSCALL, which this Intel host
# does not run, and Solaris panics while it starts. -smbios is what prtdiag prints.
# The machine around it is a common PC (i440FX), not Sun's nForce board (docs/guests/ultra40.md).
#
# POINTER: gallery-hid-pci at slot 0x1e, read by the galleryhid driver in the guest
# (streamhost/guest-agents/solaris-galleryhid). A tablet does not reach past 1024x768 in Solaris 10.
#
# NIC: e1000, a port on the retronet (rn-tapnet.sh): fixed address, no default route. The MAC is in the checkpoint: the
# real one is RN_ULTRA40_MAC in the box's registry/local.env, the one below is a placeholder. docs/lab/retronet/STATION-ultra40.md
set -e
D=/data/vms/streamhost/stations/ultra40
Q=/opt/qemu-museum-8
DISK=$D/disk.qcow2
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/serial.sock" "$D/gallery-hid.sock"
RN_ULTRA40_MAC="$(sed -n 's/^RN_ULTRA40_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_ULTRA40_MAC="${RN_ULTRA40_MAC:-02:00:00:00:00:06}"
# The tap and its guard chain first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
LOADVM=""
if "$Q/bin/qemu-img" snapshot -l "$DISK" 2>/dev/null | grep -qw golden; then
  LOADVM="-loadvm golden -S"
fi
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into flags
nohup kh-emu-run ultra40 -- "$Q/bin/qemu-system-x86_64" -L "$Q/share/qemu" \
  -name streamhost-ultra40 \
  -enable-kvm -m 1024 -smp 1 -machine pc-i440fx-11.0 -rtc base=localtime \
  -cpu "Opteron_G1-v1,model-id=AMD Opteron(tm) Processor 246,tsc-frequency=2000000000" \
  -smbios "type=0,vendor=Sun Microsystems" \
  -smbios "type=1,manufacturer=Sun Microsystems,product=Sun Ultra 40 Workstation" \
  -smbios "type=2,manufacturer=Sun Microsystems,product=Sun Ultra 40 Workstation" \
  -smbios "type=4,sock_pfx=CPU ,manufacturer=AMD,version=AMD Opteron(tm) Processor 246,max-speed=2000,current-speed=2000" \
  -device VGA,id=vga0,vgamem_mb=16,bus=pci.0,addr=0x2 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 -device AC97,audiodev=snd0,bus=pci.0,addr=0x4 \
  -drive file=$DISK,if=ide,index=0,media=disk,format=qcow2,cache=writeback,aio=threads,discard=unmap \
  -netdev tap,id=rn0,ifname=ultra40rn0,script=no,downscript=no \
  -device e1000,netdev=rn0,mac="$RN_ULTRA40_MAC",bus=pci.0,addr=0x3 \
  -chardev socket,id=ghid0,path=$D/gallery-hid.sock,server=on,wait=off \
  -device gallery-hid-pci,id=ghid0,chardev=ghid0,bus=pci.0,addr=0x1e \
  -serial unix:$D/serial.sock,server=on,wait=off \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for _ in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
echo "station ultra40 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54160 ghid=$D/gallery-hid.sock loadvm='${LOADVM:-<none>}'"
