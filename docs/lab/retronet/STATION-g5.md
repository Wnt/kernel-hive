# g5 on the retronet — web, ICQ network and printing

Mac OS X 10.4 has all it needs on its own disc: Safari 2 opens the museum's web, iChat AV 3 signs in to the
ICQ gateway with HiveBot in its Buddy List, and every Print dialog leads to the museum's HP printer
([`hpm477`](../../guests/hpm477.md)). Same plan as [`STATION-macosx.md`](STATION-macosx.md); this page has what differs.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.212`, **dhcp**, reserved by MAC |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_G5_MAC`; the launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:d4`. **It is in the golden, and in file names on the disk (below)** |
| tap / bridge | `g5rn0` on `vmbr-rn`, created and guarded by `streamhost/stations/g5/rn-tapnet.sh up` from the launcher on every start |
| guard | chain `G5RN-IN` toward labhost; bridge table `rn_g5`: the port talks to the gateway and the printer only, to no other station in either direction |
| ICQ | UIN `10400`, nickname `g5`, password in `registry/local.env` as `RETRONET_ICQ_G5_PASS` |
| NIC | `-net nic,model=sungem`: the machine puts it where a G5 has its own K2 GMAC. Apple's driver takes it as `en0`; nothing is installed |
| default route | no router (the DHCP lease carries none) |

## How the disk was made

From the golden without a network card, on a bench with the same addresses. Scripts:
`scripts/build-guests/tiles/g5-net/`, brought in on a small disk image (`device_add usb-storage` on `usb-bus.1`).

1. Restore the old golden, `sync`, `sudo halt`. Start cold with the card.
2. `sudo sh setup.sh`: the printer queue with the PPD of `tiles/macos753-print`, Safari and iChat in the Dock,
   the applet *Sign In* as a login item, CUPS browsing off, and the "by host" preferences.
   Compiling the applet opens iChat, whose assistant then waits.
3. iChat's assistant: AIM account, the UIN as the screen name, no Jabber, no Bonjour. Then *Preferences > Accounts > Server
   Settings*: `10.99.0.2`, port 5190; *General*: on return, set my status to Available.
4. `osascript hivebot.applescript`. iChat 3 shows a buddy as a bare number unless the Address Book has a card for it.
5. Safari: home page `http://search.retronet/`, RSS updates Never.
6. `sudo sh clean.sh` (powers off), then the golden.

**Trap: preferences by host.** Files in `~/Library/Preferences/ByHost` carry the Ethernet address in their name, or the host
name when there is no card. With the new card iTunes asked for its licence again; the screen saver setting
is filed the same way. `setup.sh` copies both to the new name. A new MAC needs the same.

**Trap: leave Bonjour on.** With `com.apple.mDNSResponder` unloaded names still resolve, but Safari's Print dialog took 56 s to open; with it
2 to 4 s.

## The golden

A messenger that is signed in when the golden is taken is a dead one after the restore. So the golden holds iChat open and
**offline**, with the applet waiting. The guest must not reach the gateway while it is taken: on labhost the `nft` table of
[`STATION-macosx.md`](STATION-macosx.md) with `g5rn0`, on a bench `-netdev hubport,id=rn0,hubid=5` in place of the network.

Cold start; wait for the DHCP lease; block the gateway; open iChat from the Dock; after about 75 s it says *Could not connect to
AIM*: OK. Drag the Buddy List's title from (850,76) to (1460,76), click the desktop, pointer to (840,525), wait half a minute, `savevm golden`.

Empty the ARP table first, with the port still off the bridge: `arp -an` in Terminal, `sudo arp -d -a`, `arp -an` prints nothing,
quit Terminal. A golden made on a bench otherwise keeps the hardware address of the bench's gateway: on labhost the first one
(2026-12-27) had no web and no iChat for about 3 minutes after the restore.

**With the exec channel** the ARP table needs no Terminal: `(sleep 5; arp -d -a) &` through the channel, then nothing more goes to
the guest. In a clone give the card a hub (`-netdev hubport,id=rn0,hubid=5`) and hang the user network with the channel on the same
hub (`-netdev user,id=u0,ipv6=off,... -netdev hubport,id=h1,hubid=5,netdev=u0`); `netdev_del h1` and `netdev_del u0` before `savevm`. Without
`ipv6=off` the Mac keeps an address and a router that the retronet does not have. The card's link stays up, and the checkpoint holds no user network, which the station does not have.

**Trap: the DHCP answer of the bench is saved too.** QEMU's user network with `restrict=on` gives no name server, so a golden made
on it has an address but no names: iChat and the printer (by address) work, Safari says *You are not connected to the
Internet* (live for half an hour on 2026-12-29). Before `savevm` give the Mac the museum's own answer:
`tiles/g5-net/bench-dhcp.py <qmp.sock> 10.99.0.212` takes the user network off the hub, pulls the cable for 12 s and answers with
`scripts/retronet/web/dhcp.py`. Check `cat /etc/resolv.conf`: `nameserver 10.99.0.2`. Not `ipconfig set en0 DHCP`:
it makes a second, temporary network service.

**The fax** ([`g5.md`](../../guests/g5.md#the-fax)) must be waiting when the golden is saved: `ps ax | grep efax` shows it, and the last
line in `/var/spool/fax/tty.*` is *waiting for activity*. Run `tiles/g5-fax/clean.sh` before `clean.sh`, never while it waits.

The applet asks System Events every 15 s whether iChat runs, and iChat whether it is offline. If so, it tries the gateway and logs in.
If the visitor quits iChat, it stays quit.

## Measured on the bench (2026-12-27, Apple silicon Mac, not labhost)

| | |
|---|---|
| Restore in a new process | signed in, HiveBot listed, within 20 s |
| Connection cut at the gateway | alert *Lost connection with AIM*; signed in again and the alert gone within 36 s |
| HiveBot | answers a message |
| Safari | home page, and Apple's page of May 1998 |
| Printing | from Safari, PostScript over LPD |
| Idle processor time in 60 s | 3.7 s, without the card 3.9 s |
| iTunes, 40 s of a song | no holes, with or without the card. One run each, on a faster machine than labhost |
| From the guest | `10.99.0.2:80` and `10.99.0.50:515` open; `10.99.0.1:22`, `1.1.1.1:80` and a home-network address closed |
| Open to others | no TCP port; UDP 5353 (Bonjour) |

The bench has no `10.99.0.1` and no way out, so the closed addresses must be measured again on labhost, also after
`sudo route add default 10.99.0.1`.
