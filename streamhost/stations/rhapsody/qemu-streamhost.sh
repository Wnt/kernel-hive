#!/bin/bash
# Launch station 'rhapsody' (slot 146): Rhapsody 5.1 Developer Release 2 for
# Intel (Apple, 1998) on what the museum shows as an Intergraph TDZ 2000.
# See docs/guests/rhapsody.md.
#
#   * /opt/qemu-museum-15. KH_I8259_LENIENT_CASCADE=1 turns on the fix without
#     which Rhapsody's Mach kernel loses every IDE interrupt after the first time
#     that the timer and an IDE completion coincide. Stock QEMU cannot run this guest.
#   * KVM with the PIC and PIT in QEMU (kernel-irqchip=split), pentium2. "split"
#     is load-bearing: with KVM's own PIC the fix above is not in the path and the
#     disk hangs during boot. One processor: DR2's kernel is not built for more.
#   * 160 MB. With more, the kernel has no address space left to map the
#     framebuffer of 1600x1200 in 32 bits, and above 192 MB it does not boot.
#   * System disk on IDE with bus-master DMA, which KVM needs: Apple's EIDE driver
#     does PIO one 32-bit IN at a time, and each is a KVM exit (~300 KB/s). It takes
#     "Bus Master" = "Yes" in EIDE.config/Instance0.table AND the PCI command bit
#     that a period BIOS sets and SeaBIOS does not, so a COLD boot needs the block
#     at the end of this file. The golden carries the bit.
#   * Two 9 GB disks (/Media, /Projects) and an iomega Jaz (/Movies) on an NCR
#     53C810, which Apple's own driver runs. The golden lies in all four images:
#     they belong together. The Jaz must have "jaz" in its name: that is how its
#     box in the 3D hall gets its lamp (streamhost/src/lamps.rs).
#   * Display: the standard VGA card at 1600x1200x32 with the museum's own driver
#     (streamhost/guest-agents/rhapsody/bochsfb). No driver of DR2's own reaches
#     this size on a card that QEMU has.
#   * Sound: Sound Blaster 16 with reset-irq=off. Without it Apple's driver counts
#     an interrupt pulse of a reset as a finished block, and the second sound that
#     is played has holes.
#     nsamples and timer-period: with the defaults the card gets 81-86 % of real time.
#   * COM1 = serial.sock: a root shell for `labctl exec` (exec_kind serial_sh), by
#     streamhost/guest-agents/rhapsody/kh-serial.c. Only root on the server reaches
#     that socket. COM2 = serial.log.
#   * POINTER: absolute, with no absolute device and no control loop. Rhapsody
#     keeps its own pointer coordinate as a Point{int16 x, int16 y} in RAM, so
#     `-device kh-ramabs` writes the commanded pixel there and injects one 2-unit
#     PS/2 nudge to make the window server draw it. The ADDRESS IS BOUND TO THE
#     GOLDEN: after a new one, find it again with
#     streamhost/guest-agents/rhapsody/ptraddr.py. The device verifies it at connect
#     and refuses every write if it is wrong.
#     SINGLE INJECTOR (binding): while ptr.sock is connected nothing else (QMP
#     input-send-event, labctl pointer helper) may push motion or a button edge at
#     this mouse. Going back to dbus-rel needs SH_REL_MAX_STEP and
#     SH_REL_STEP_PACE_MS of the fixture, or a fast drag desyncs the PS/2 driver.
#   * NETWORK: on the retronet, over a tap on the bridge vmbr-rn. The NIC is
#     DEC 21143 "Tulip" (-device tulip), driven by DR2's bundled "DEC Generic
#     21X4X" driver. This REPLACED the install-time Intel EtherExpress PRO/100B
#     (-device i82557b): that pairing is TX-only under QEMU — Apple's Intel82557
#     driver programs the 82557 in flexible mode (RFD + separate receive buffer
#     descriptors), which QEMU's eepro100 model does not implement, so every
#     inbound frame produced "Intel82557: more than 1 rbd, frame size 0" and
#     "en0: resetting adapter" and en0 sat at Ipkts=0 forever. tulip receives.
#     A -device change like this binds only on a COLD boot, as does mac=, so the
#     golden MUST be re-baked cold for either to take. Addressing is STATIC
#     (/etc/iftab): DR2 ships no DHCP client at all, only the BOOTP-era
#     bpwhoami. 10.99.0.22/24, DNS 10.99.0.2 (NetInfo /locations/resolver), and
#     ROUTER=-NO- in /etc/hostconfig so there is NO default route.
#     rn-tapnet.sh is called `up` below on every launch and owns the tap + the
#     fail-closed RHAPRN-IN guard chain. Nothing else rides this netdev — the
#     exec getty is on COM1 and the pointer is PS/2. See
#     docs/lab/retronet/WEB-STATION-rhapsody.md.
#   * -loadvm golden -S when the snapshot exists (frozen at the checkpoint,
#     the daemon wakes it); cold disk boot otherwise (install phase / rebake).
set -e
D=/data/vms/streamhost/stations/rhapsody
QEMU=/opt/qemu-museum-15/bin/qemu-system-i386
B="$(dirname "$0")"
# The retronet tap + its fail-closed guard chain. Idempotent, and re-asserted on
# EVERY launch so a station relaunch or a host reboot cannot leave the guest on
# the bridge with no containment.
bash "$B/rn-tapnet.sh" up
# Per-station retronet MAC. Unique per station (fleet scheme 52:54:00:52:4e:xx);
# the golden's vmstate carries the MAC, so this only matters on a COLD (re-)bake;
# loadvm golden uses the baked MAC regardless, but this mac= must MATCH it (cold
# boot vs loadvm bind to the same device). Only the one line is read, never the
# whole (secret-bearing) file.
RN_LOCAL_ENV="${RN_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
RN_RHAPSODY_MAC="02:00:00:00:00:16" # placeholder (committed); real value from local.env
if [ -r "$RN_LOCAL_ENV" ]; then
  _m="$(sed -n 's/^RN_RHAPSODY_MAC=//p' "$RN_LOCAL_ENV" | head -1)"
  [ -n "$_m" ] && RN_RHAPSODY_MAC="$_m"
fi
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid" "$D/ptr.sock"
LOADVM=""
qemu-img snapshot -l "$D/rhapsody-golden.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
export KH_I8259_LENIENT_CASCADE=1
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run rhapsody -- "$QEMU" \
  -L /opt/qemu-rhapsody/share/qemu \
  -name streamhost-rhapsody \
  -m 160 -smp 1 \
  -machine pc-i440fx-11.0,accel=kvm,kernel-irqchip=split -cpu pentium2 \
  -rtc base=localtime \
  -drive file=$D/rhapsody-golden.qcow2,format=qcow2,if=ide,index=0 -boot c \
  -vga none -device VGA,vgamem_mb=8 \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,nsamples=960,timer-period=2500,out.frequency=48000,out.channels=2,out.format=s16 \
  -netdev tap,id=n0,ifname=rhaprn0,script=no,downscript=no -device tulip,netdev=n0,mac="$RN_RHAPSODY_MAC" \
  -device sb16,audiodev=snd0,reset-irq=off \
  -device lsi53c810,id=scsi0 \
  -drive file=$D/rhapsody-media.qcow2,format=qcow2,if=none,id=media \
  -device scsi-hd,drive=media,bus=scsi0.0,scsi-id=0,vendor=SEAGATE,product=ST39102W,ver=0005 \
  -drive file=$D/rhapsody-projects.qcow2,format=qcow2,if=none,id=projects \
  -device scsi-hd,drive=projects,bus=scsi0.0,scsi-id=1,vendor=SEAGATE,product=ST39102W,ver=0005 \
  -drive file=$D/rhapsody-jaz.qcow2,format=qcow2,if=none,id=jaz \
  -device scsi-hd,drive=jaz,bus=scsi0.0,scsi-id=4,vendor=iomega,product=jaz,ver=J.86,removable=on \
  -serial unix:$D/serial.sock,server=on,wait=off \
  -serial file:$D/serial.log \
  $LOADVM \
  -chardev socket,id=ptr0,path=$D/ptr.sock,server=on,wait=off \
  -device kh-ramabs,chardev=ptr0,addr=0x0081f1ac,layout=point16le,width=1600,height=1200,nudge-units=2,nudge-px=1,ps2-resync=on,trace=${PTR_TRACE:-off} \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
for i in $(seq 1 40); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  sleep 0.5
done
if [ -z "$LOADVM" ]; then
  # Cold boot only: set the IDE function's (00:01.1) bus-master bit while the
  # Rhapsody boot prompt counts down, or the EIDE driver stays on PIO.
  sleep 5
  python3 - "$D/qmp.sock" <<'PY'
import json, socket, sys

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
f = s.makefile("rw")
f.readline()
hmp = [{"execute": "human-monitor-command", "arguments": {"command-line": c}}
       for c in ("o /w 0xcf8 0x80000904", "o /h 0xcfc 0x7")]
for c in [{"execute": "qmp_capabilities"}, *hmp]:
    f.write(json.dumps(c) + "\n")
    f.flush()
    f.readline()
PY
fi
echo "station rhapsody qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock udp=54146 loadvm='${LOADVM:-<none: cold boot>}'"
