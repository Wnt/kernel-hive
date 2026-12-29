#!/bin/bash
# Launch station 'xserve2008' (slot 162): Mac OS X Server 10.5 Leopard, the Intel half of
# the retail disc, on an Xserve of early 2008 (Xserve2,1) under KVM. Kill only by pidfile.
#
# MACHINE: q35 with an AHCI disk, isa-applesmc and an RTL8139 card, all of which Apple's own
# drivers take (the link of QEMU's Intel cards stays down in 10.5.0). Chameleon 2.1 on the disk starts the unchanged kernel; its /Extra/smbios.plist
# names the machine. lenient-msrs answers the processor registers that KVM does not know.
# ONE PROCESSOR: with two, 10.5.0 panics (pmap_flush_tlbs timeout) when the box is busy and one of them
# does not run for a moment.
#
# NETWORK: as station xserve, a guarded port of the retronet that talks to the gateway and the
# printer only. The server's own address is 192.168.10.2; 10.99.0.8 is a second one on the same
# card. No default route. The real MAC is RN_XSERVE2008_MAC in the box's registry/local.env, and it
# is in the checkpoint. docs/lab/retronet/STATION-xserve2008.md
# PORT 626: Mac OS X Server looks for other servers there. Shut HERE: the guest has rules of its own,
# but the system puts an allow rule for this port in front of them.
#
# POINTER: usb-tablet, absolute. Leopard stretches a tablet by 1/0.85 around the
# middle of the screen; station.env takes that back with scale and offset.
set -e
D=/data/vms/streamhost/stations/xserve2008
Q=/opt/qemu-museum-9
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
RN_XSERVE2008_MAC="$(sed -n 's/^RN_XSERVE2008_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_XSERVE2008_MAC="${RN_XSERVE2008_MAC:-02:00:00:00:00:08}"
# The tap and its guards first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
# A list of what may pass at the port, both ways; all the rest is dropped, port 626 before anything else.
# (The same list as station xserve; its test is in scripts/build-guests/tiles/xserve-net/.)
nft -f - <<NFT
table bridge rn_xserve2008_allow
delete table bridge rn_xserve2008_allow
table bridge rn_xserve2008_allow {
  chain common {
    udp dport 626 drop
    udp sport 626 drop
    tcp dport 626 drop
    tcp sport 626 drop
    ether type != { arp, ip } drop
    ether type ip ip hdrlength != 5 drop
    ether type ip ip frag-off & 0x3fff != 0 drop
    ip protocol tcp ip length < 40 drop
    ether type ip ether daddr & 01:00:00:00:00:00 != 00:00:00:00:00:00 drop
  }
  chain from_guest {
    type filter hook prerouting priority -350; policy accept;
    iifname != "xserve2008rn0" accept
    jump common
    ether saddr != $RN_XSERVE2008_MAC drop
    arp saddr ip 10.99.0.8 arp daddr ip { 10.99.0.2, 10.99.0.50, 10.99.0.8 } accept
    ip saddr != 10.99.0.8 drop
    ip daddr { 10.99.0.2, 10.99.0.50 } icmp type echo-request accept
    ip daddr 10.99.0.2 udp dport 53 accept
    ip daddr 10.99.0.2 tcp dport { 53, 80, 5190 } tcp flags & (syn | ack) != syn | ack accept
    ip daddr 10.99.0.50 tcp dport { 515, 9100 } tcp flags & (syn | ack) != syn | ack accept
    drop
  }
  chain to_guest {
    type filter hook postrouting priority 350; policy accept;
    oifname != "xserve2008rn0" accept
    jump common
    arp daddr ip 10.99.0.8 accept
    ether daddr != $RN_XSERVE2008_MAC drop
    ip daddr != 10.99.0.8 drop
    ip saddr { 10.99.0.2, 10.99.0.50 } icmp type echo-reply accept
    ip saddr 10.99.0.2 udp sport 53 accept
    ip saddr 10.99.0.2 tcp sport { 53, 80, 5190 } tcp flags & (syn | ack) != syn accept
    ip saddr 10.99.0.50 tcp sport { 515, 9100 } tcp flags & (syn | ack) != syn accept
    drop
  }
}
NFT
[ "$(nft list table bridge rn_xserve2008_allow | grep -c -e 'port 626 drop' -e 'jump common' -e '^[[:space:]]*drop$')" = 8 ] || {
  echo "station xserve2008: the port's list of allowed traffic is not in force, not starting" >&2
  exit 1
}
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
# Apple's drivers start only when the SMC answers with this line, printed in every Mac.
OSK='ourhardworkbythesewordsguardedpleasedontsteal(c)AppleComputerInc'
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run xserve2008 -- "$Q/bin/qemu-system-x86_64" \
  -name streamhost-xserve2008 \
  -accel kvm,lenient-msrs=on -m 2048 -smp 1 \
  -machine pc-q35-11.0,vmport=off -cpu "Penryn,vendor=GenuineIntel,model-id=Intel(R) Xeon(R) CPU           E5462  @ 2.80GHz" \
  -device "isa-applesmc,osk=$OSK" -smbios type=2 \
  -vga std -display dbus,p2p=on \
  -device ich9-ahci,id=ahci \
  -drive id=hd,if=none,format=qcow2,file=$D/disk.qcow2,cache=writeback,discard=unmap,detect-zeroes=unmap \
  -device ide-hd,bus=ahci.0,drive=hd,bootindex=1 \
  -usb -device usb-kbd -device usb-tablet \
  -netdev tap,id=rn0,ifname=xserve2008rn0,script=no,downscript=no \
  -device rtl8139,bus=pcie.0,addr=0x19,netdev=rn0,mac="$RN_XSERVE2008_MAC" \
  -rtc base=utc,clock=vm \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
QPID=$!
for _ in $(seq 1 60); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  kill -0 "$QPID" 2>/dev/null || {
    echo "station xserve2008: QEMU ended at start, see $D/qemu.log" >&2
    exit 1
  }
  sleep 0.5
done
echo "station xserve2008 qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock loadvm='${LOADVM:-<none: cold boot>}'"
