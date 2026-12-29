#!/bin/bash
# Launch station 'xserve' (slot 243): Mac OS X Server 10.5 Leopard on an Xserve G4
# (RackMac1,2 as QEMU mac99) under TCG. Kill only by pidfile.
#
# BINARY: /opt/qemu-g4cube, shared with the Cube: it has the PowerPC checkpoint
# patches (0013, 0015-0020). Do not replace it without a restore test here too.
#
# MODEL: QEMU calls its machine PowerMac3,1 at 450 MHz, which 10.5 refuses. The
# boot-command renames it to RackMac1,2, an Xserve that 10.5 supports.
#
# NETWORK: a sungem card as a guarded port of the retronet (rn-tapnet.sh): it talks to the
# gateway and the printer only. The server keeps its own address 192.168.10.2; 10.99.0.215
# is a second one on the same card. No default route. The real MAC is RN_XSERVE_MAC in the
# box's registry/local.env, and it is in the checkpoint. docs/lab/retronet/STATION-xserve.md
# PORT 626: Mac OS X Server looks for other servers there. Shut HERE: the guest has rules of its own,
# but the system puts an allow rule for this port in front of them.
#
# POINTER: usb-tablet, absolute. Leopard stretches a tablet by 1/0.85 around the
# middle of the screen; station.env takes that back with scale and offset.
# TCG: a warm restart of the guest hangs on mac99. Restore is the way back.
set -e
D=/data/vms/streamhost/stations/xserve
Q=/opt/qemu-g4cube
[ -f "$D/qemu.pid" ] && kill "$(cat "$D/qemu.pid")" 2>/dev/null || true
sleep 0.3
rm -f "$D/qmp.sock" "$D/qemu.pid"
RN_XSERVE_MAC="$(sed -n 's/^RN_XSERVE_MAC=//p' /data/kernel-hive/registry/local.env 2>/dev/null | tail -1)"
RN_XSERVE_MAC="${RN_XSERVE_MAC:-02:00:00:00:00:d7}"
# The tap and its guards first: a guest never starts uncontained.
"$D/rn-tapnet.sh" up
# A list of what may pass at the port, both ways; all the rest is dropped, port 626 before anything else.
# (xserve-allow: the test in scripts/build-guests/tiles/xserve-net/ takes the rules from here.)
nft -f - <<NFT
table bridge rn_xserve_allow
delete table bridge rn_xserve_allow
table bridge rn_xserve_allow {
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
    iifname != "xservern0" accept
    jump common
    ether saddr != $RN_XSERVE_MAC drop
    arp saddr ip 10.99.0.215 arp daddr ip { 10.99.0.2, 10.99.0.50, 10.99.0.215 } accept
    ip saddr != 10.99.0.215 drop
    ip daddr { 10.99.0.2, 10.99.0.50 } icmp type echo-request accept
    ip daddr 10.99.0.2 udp dport 53 accept
    ip daddr 10.99.0.2 tcp dport { 53, 80, 5190 } tcp flags & (syn | ack) != syn | ack accept
    ip daddr 10.99.0.50 tcp dport { 515, 9100 } tcp flags & (syn | ack) != syn | ack accept
    drop
  }
  chain to_guest {
    type filter hook postrouting priority 350; policy accept;
    oifname != "xservern0" accept
    jump common
    arp daddr ip 10.99.0.215 accept
    ether daddr != $RN_XSERVE_MAC drop
    ip daddr != 10.99.0.215 drop
    ip saddr { 10.99.0.2, 10.99.0.50 } icmp type echo-reply accept
    ip saddr 10.99.0.2 udp sport 53 accept
    ip saddr 10.99.0.2 tcp sport { 53, 80, 5190 } tcp flags & (syn | ack) != syn accept
    ip saddr 10.99.0.50 tcp sport { 515, 9100 } tcp flags & (syn | ack) != syn accept
    drop
  }
}
NFT
[ "$(nft list table bridge rn_xserve_allow | grep -c -e 'port 626 drop' -e 'jump common' -e '^[[:space:]]*drop$')" = 8 ] || {
  echo "station xserve: the port's list of allowed traffic is not in force, not starting" >&2
  exit 1
}
LOADVM=""
"$Q/bin/qemu-img" snapshot -l "$D/disk.qcow2" 2>/dev/null | grep -qw golden && LOADVM="-loadvm golden -S"
M='RackMac1,2'
BOOT="dev / \" $M\" encode-string \" model\" property \" $M\" encode-string \" MacRISC2\" encode-string encode+ \" MacRISC\" encode-string encode+ \" Power Macintosh\" encode-string encode+ \" compatible\" property device-end boot hd:,\\\\:tbxi"
export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"
# shellcheck disable=SC2086 # $LOADVM must word-split into -loadvm golden -S (or vanish on a cold boot)
nohup kh-emu-run xserve -- "/opt/qemu-museum-7/bin/qemu-system-ppc" -L "$Q/share/qemu" \
  -name streamhost-xserve \
  -accel tcg,tb-size=512 -m 1536 \
  -machine mac99,via=pmu -cpu 7455 \
  -g 1680x1050x32 \
  -display dbus,p2p=on \
  -netdev tap,id=rn0,ifname=xservern0,script=no,downscript=no \
  -device sungem,netdev=rn0,mac="$RN_XSERVE_MAC" -nic none \
  -device usb-tablet \
  -rtc base=utc,clock=vm \
  -prom-env "boot-args=" -prom-env "boot-command=$BOOT" \
  -drive file=$D/disk.qcow2,format=qcow2,cache=writeback,discard=unmap,detect-zeroes=unmap,index=0 \
  $LOADVM \
  -qmp unix:$D/qmp.sock,server=on,wait=off \
  -pidfile $D/qemu.pid \
  >"$D/qemu.log" 2>&1 &
QPID=$!
for _ in $(seq 1 60); do
  [ -S "$D/qmp.sock" ] && [ -f "$D/qemu.pid" ] && break
  kill -0 "$QPID" 2>/dev/null || {
    echo "station xserve: QEMU ended at start, see $D/qemu.log" >&2
    exit 1
  }
  sleep 0.5
done
echo "station xserve qemu pid=$(cat "$D/qemu.pid" 2>/dev/null) qmp=$D/qmp.sock loadvm='${LOADVM:-<none: cold boot>}'"
