# indigo2 on the retronet: the web, ICQ and the printer

The SGI Indigo2 (IRIX 4.0.5H) opens the museum's web in NCSA Mosaic 2.6, has HiveBot in mICQ and prints to `hpm477`.
The guest has a static address and no default route.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The station:
[`../../guests/indigo2.md`](../../guests/indigo2.md). The same way out of the container: [`STATION-indyr4400.md`](STATION-indyr4400.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.216/24`, **static**, above the DHCP pool |
| MAC | box-local, `RN_INDIGO2_MAC` in `registry/local.env`; `rn-tapnet.sh` has the placeholder `02:00:00:00:00:d8`. It keeps SGI's prefix |
| tap / bridge | `indigo2rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/indigo2/rn-tapnet.sh up` on every start |
| guard chain | `INDIGO2RN-IN` |
| peers | the gateway and the printer only (nft bridge table `rn_indigo2`); no other station reaches this one, nor it them |
| ICQ | UIN `40500`, nickname `indigo2`; the password is on the station's disk only |

## The wire

```
IRIX ec0 -> SEEQ Ethernet in Iris -> run/net.sock -> rn-wire.py (host) -> tap indigo2rn0 -> vmbr-rn
```

`rn-wire.py` is the Indy's file. `IRIS_NET=retronet` in `station.env` turns it on, `off` unplugs the port. The snapshot names the port's
device, so a golden made with the port empty does not fit.

## In the guest

`scripts/indigo2/guest/museum.sh` does all of it, as root on the serial console.

- **Address**: `/etc/hosts`, `/usr/etc/resolv.conf` (IRIX 4's place for it), a /24 mask, no route out.
- **Web**: NCSA Mosaic 2.6 of 1995, the last one with a makefile for IRIX 4, built in the guest with SGI's own `cc` and libjpeg 6b.
  It sends a `Host` header, which the museum's web needs, and lays tables out line by line: drawn, the layout tables of later pages were
  empty boxes. The Toolchest's new Internet menu opens it at SGI's own page for the machine,
  `http://www.sgi.com/Products/hardware/Indigo2/products/`.
- **Printing**: `lpr`'s default queue is `hpm477` (LPD). Mosaic's Print sends PostScript to it.
  jot, Showcase and the image tools ask `lp`, which had no printer. `lp-queue.sh` gives it a queue `hpm477` and makes it the
  default; the queue's interface script passes PostScript on to `lpr`, a picture through `tops` and text through `lptops`.
- **ICQ**: mICQ 0.4.3 as on [`slackware`](STATION-slackware.md), with one more fix. The gateway acknowledges a packet with the first sequence
  number only and leaves the second 0; mICQ compared both, so it sent every message six times. `icq-session` starts it again when it gives
  up, as after a reset.
- **Closed**: every login service of `inetd`, sendmail, NFS, routed, snmpd and the license daemons. `xhost +` in the demos login is now
  `xhost +localhost`. Open: the port mapper and X, which refuses a stranger. `root`, `demos` and `guest` have no password.

## Measured on the test bench, 2026-12-27

On a Mac, against the museum's own web and ICQ server and a stand-in for the printer.

| | |
|---|---|
| `ping` 10.99.0.2; default routes | replies; none |
| `search.retronet` and `www.sgi.com` in Mosaic | shown, with pictures |
| `lpr` of a text; Print in Mosaic | the text and 168 kB of PostScript came out at port 515 |
| `lp` of a text and of a picture; jot; Showcase, 2026-12-29 | pages came out right from `lp` and jot; Showcase lists `hpm477` |
| Restored in a new process | mICQ signed in again within a minute, HiveBot greeted |
| "are you there" to HiveBot | sent once, answered in the window |
| Idle after a restore | 1.2 % of one M5 core |

## Measured on labhost, 2026-12-28

In the sandbox, with the station's launcher, tap and address, two cores at most. Other machines were running; the load was 6 to 17.

| | |
|---|---|
| Cold boot with a warm code store | login screen at 26 s, desktop 25 s later; the first boot ever took 49 s and 32 s and then compiled for minutes |
| The golden in a new process | about 3 s; `LOADST` in the running machine 0.3 to 0.7 s |
| Idle after a restore | 6 to 17 % of one core |
| A page from `lpr` | in `hpm477`'s list, without an error |
| mICQ after a restore | not yet after 45 s, signed in again at 130 s |
| From the guest, also after root adds a default route | open: 10.99.0.2:80 and 10.99.0.50:515; no connection: 10.99.0.46, 10.99.0.1:22 and :8443, labhost's LAN address, the router, 1.1.1.1:443 |
| Ideas in Motion; the wire-frame F-15 | 12 to 14 frames a second, both |
| The pointer, moved every 0.4 s for 130 s from a restore on | never stood still |

HiveBot has not answered here yet: it does not know 40500 until step 4.

## On labhost, once

1. `RN_INDIGO2_MAC` in `registry/local.env`; the disk to `assets/indigo2/disk`; `tiles/indigo2.sh --from`.
2. The golden, with `IRIS_NET=retronet` ([`../../guests/indigo2.md`](../../guests/indigo2.md)).
3. From the guest: 10.99.0.1:22 and :8443, the LAN and 1.1.1.1 are closed, also after root adds a default route.
4. `scripts/retronet/bot/install-bot.sh --apply`, so that HiveBot greets 40500.
