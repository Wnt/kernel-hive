# xserve on the retronet: web, iChat and printing

Mac OS X Server 10.5 has all it needs on its own disc: Safari 3 opens the museum's web, iChat 4 signs in to the
ICQ gateway with HiveBot in its Buddy List, and Print leads to the museum's HP printer.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md). The station:
[`../../guests/xserve.md`](../../guests/xserve.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.215/24`, **static**, a second address on `en0`. No default route |
| own address | `192.168.10.2`, `server.riverside.private`: Open Directory, Web and iChat Server were installed on it, so it stays |
| MAC | real value box-local in `registry/local.env` as `RN_XSERVE_MAC`; the repo has the placeholder `02:00:00:00:00:d7`. **It is in the checkpoint** and in the system's list of cards |
| tap / bridge | `xservern0` on `vmbr-rn`, made and guarded by `streamhost/stations/xserve/rn-tapnet.sh up` from the launcher on every start |
| guard | chain `XSERVERN-IN`; bridge tables `rn_xserve` and `rn_xserve_allow` |
| ICQ | UIN `10500`, nickname `xserve`, password in `registry/local.env` as `RETRONET_ICQ_XSERVE_PASS` |
| NIC | `-device sungem`; Apple's driver takes it as `en0` |

## What may pass

Other stations' ports drop what is known to be bad. This one passes only what is listed, because of **port 626**: a Mac OS X Server
asks the other servers on its network there about their licences. The guest's own filter cannot be trusted with it, because the system
puts `allow udp from any 626 to any dst-port 626` in front of every other rule when its licence service starts. Leave that rule and the
service alone. The lock is the table `rn_xserve_allow` in the launcher:

- port 626 is dropped first, UDP and TCP, either end, both ways; so are fragments, IP options, VLAN, version 6, multicast and broadcast;
- ARP for `10.99.0.215`; ping to the gateway and the printer;
- to `10.99.0.2`: 53, 80 and 5190; to `10.99.0.50`: 515 and 9100; and the answers. No connection starts from outside.

The launcher does not start the machine if the table is not in force. The table keeps no list of connections: an answer that
nobody asked for passes, if it comes from one of those ports of those two machines.

The guest's filter (`ipfw.rules`) says the same, as the second lock. **Trap:** `/etc/rc.server` switches `ipfw` off at every start
unless `/etc/ipfilter/ipfwstate-on` exists. The rules were listed and did nothing. `network.sh` checks the switch every minute.

## In the guest

`scripts/build-guests/tiles/xserve-net/`, brought in on a small disk image (`usb-storage`, hot-plugged).

1. Cold start with the old card address. As root `sh setup.sh MAC`: filter, addresses, names, the printer queue with the PPD of
   `tiles/macos753-print`, no ssh, no Remote Management, no sleep, and the applet *Sign In*. As the desktop's account `sh desktop.sh`:
   Safari's home page, the applet as a login item. Power off, start with the new address.
2. `osascript hivebot.applescript`. Safari: open `http://server.riverside.private/`, bookmark it as *This Server*.
3. iChat: cancel the password of *Riverside Server*. *Preferences > Accounts*: take *automatically log in* off that account, add an AIM account
   with the UIN; *Server Settings*: SSL off, `10.99.0.2`, port 5190. Close the list of *Riverside Server*.
4. `unset HISTFILE`, then as root `sh clean.sh` (powers off).

**Trap: the names.** With Bonjour shut, `Riverside-Server.local` is unknown and Server Admin finds no server; and the host name
becomes the reverse name of the second address. So the first is in `/etc/hosts` and the second in `/etc/hostconfig`.

**Trap: the applet.** iChat's plain `log in` also opens the server's own Jabber account, which asks for the administrator's password.

## The checkpoint

Take it with the card on an empty hub (`-netdev hubport,id=rn0,hubid=0`). With another machine answering for `10.99.0.2` its hardware
address stays in the checkpoint, and nothing works after the restore. Signing in takes about four minutes there, for want of a name server.

Open Server Admin, then Workgroup Manager as `operator`, then iChat; after 75 s OK its alert. Open Safari and Terminal and close their
windows. Workgroup Manager must cover the busy wheel at the bottom of Server Admin. Wait half a minute, `savevm golden`.

**Trap: joining an overlay with its base.** `qemu-img rebase -b ""` fills the live layer only. The disk inside the snapshot keeps its holes,
and `loadvm golden` gives an empty disk. Start QEMU with `-S -loadvm golden`, run `block_stream` to the end, then `savevm golden`.
Compare the snapshots of the old and the new file before the old one goes.

## Measured on the bench (2026-12-27, Apple silicon Mac, not labhost)

Behind `bench-filter.py`, which passes the same list and does keep connections.

| | |
|---|---|
| Cold start, restarts of the licence service and of `servermgrd`, a stranger's licence question, restore in the same and in a new process | port 626: no packet, on either side of the filter |
| Frames out of the guest's port | none outside the list |
| 803 forbidden frames pushed at the filter from both sides | none through |
| The same 803 at the launcher's table, in a container | none on port 626. Four through, all to or from an allowed service: a wrong UDP length, a cut TCP header (now dropped), a lone ACK, an unasked ping answer |
| Restore, new process | signed in, HiveBot listed, within 40 s |
| Pause of 20 s, then a restore in the same process | signed in again within 50 s |
| Printing | from Safari, over LPD |
| Open to others | none of 17 TCP ports |
| Server Admin, Workgroup Manager | connect; the licence is shown as valid; the services are as before |

## Measured on labhost (2026-12-28)

A second machine from the same checkpoint, on the real tap, one core at `nice 19`, the box's load at 8 to 20.

| | |
|---|---|
| The launcher's table in a network namespace | 21 of 21 allowed frames pass. Of 803 forbidden, three: a wrong UDP length, a lone ACK, an unasked ping answer. None on port 626. Of 30,000 altered frames none passed that should not |
| Restore | 5 to 7.5 s in a new process, 2 s in the same one; signed in to ICQ after 23 to 30 s |
| Safari, printing | the search page opens; a page reached hpm477 after about two minutes |
| HiveBot | the chat window takes half a minute to open; the bot had the message and answered in 18 s |
| From the guest | web and printer open; ports 22 and 8443 of labhost on both its addresses, the gateway's 22, another station's 23, the router and the internet shut |
| From labhost | no ping, no open port |
| Port 626 at the tap | nothing |
| Load | 45 % of a core at rest, 675 MB |

For the namespace test set `net.bridge.bridge-nf-call-iptables=0` inside it; at 1 frames without a checksum are lost before the table sees them.

Not tried: sleep of the guest (it is off), and an unplugged gateway while a visitor chats.
