# fuel on the retronet: web, ICQ and print

Mozilla 1.7.12 on the SGI Fuel opens the museum's offline web, Gaim 0.64 signs in with
HiveBot on its list, and the queue `hpm477` prints. The desktop has SGI's Gotham colours,
the Icon Catalog at its Demos page and `gr_osview`.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md),
[`ICQ-CLIENTS.md`](ICQ-CLIENTS.md). The station: [`../../guests/fuel.md`](../../guests/fuel.md).
The wire and its reasons: [`STATION-indyr4400.md`](STATION-indyr4400.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.203/24`, **static**: it is the machine's `/etc/hosts` entry. No default route |
| MAC | real value box-local in `registry/local.env` as `RN_FUEL_MAC`; the repo has the placeholder `02:00:00:00:00:cb`. It must keep SGI's prefix |
| tap / bridge | `fuelrn0` on `vmbr-rn`, made and guarded by `streamhost/stations/fuel/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `FUELRN-IN` |
| peers | nft bridge table `rn_fuel`: only `10.99.0.2` (gateway) and `10.99.0.50` (printer), in both directions |
| ICQ | UIN `63500`, password in `registry/local.env` as `RETRONET_ICQ_FUEL_PASS` and on the station's disk |
| joined | 2026-12-27 |

## The wire

IRIX `ef0` (IOC3) in Iris, `run/net.sock`, `rn-wire.py` on the host, tap `fuelrn0`, `vmbr-rn`.
The station's Iris binary already has all of it; only `iris.toml` changes. `IRIS_NET=off` unplugs
the port. The MAC is also the machine's serial number (`sysinfo -s`).

## In the guest

Two scripts in `scripts/fuel/guest`, run once as root:

- `retronet-bake.sh`: address, `resolv.conf`, `nsswitch.conf`; of inetd's services only `sgi_fam`
  stays; Mozilla's defaults for every account; `/usr/local/bin/web` (a second start opens a window
  in the running Mozilla); the print queue.
- `icq-bake.sh UIN NAME PASSWORDFILE GAIM.tar`: Gaim from the `irix` station's SGI Freeware.

The queue belongs to ESP Print Pro, which is CUPS. Its own filters ask for a licence, so
`/etc/cups/interfaces/hpm477` converts text with IRIX's `lptops` and passes PostScript through to
`socket://10.99.0.50:9100`. `print-bake.sh` of the Indy does not suit this disk: `lp` here is not IRIX's.
`scripts/sgi/print-apps.sh` gives the queue to the programs with settings of their own: OpenOffice, xpdf (also as
`acroread`) and GSview. Each had an empty or a wrong print command. Mozilla's home page is `http://www.sgi.com/`;
`scripts/sgi/web-home.sh` repairs a disk where it opened empty ([`STATION-octane.md`](STATION-octane.md), "Web").

The desktop is 24 bits deep (`scripts/sgi/desktop-24.sh`): over an 8-bit one, OpenOffice's 24-bit window showed the
windows under it in green, yellow and red until it had drawn itself. Now one small piece does, for one picture.
`x11perf` on an M5, 8 and 24 bits, in operations a second: scroll 728 and 702, copy between windows 787 and 1750, picture from the program 497 and 188.

Start Gaim for a new golden from the desktop, or from the console in a session of its own (`setsid`): one that is the
console's job goes down with the console's logout, and the state then holds a Gaim whose account does not come back.
After a restore the old connection lasts about a minute; Gaim signs in again by itself some ten seconds later.

IRIX's iconv knows `ISO8859-1` but not `ISO-8859-1`. Gaim then shows "There was an error receiving
this message" for whatever HiveBot says; `icq-bake.sh` changes the name in `liboscar.so`.

A machine that was paused longer than the server waits finds its connection dead. Gaim signs in
again by itself, 12 s after the machine goes on. The tar holds the `gaim` without its "Connection
Error" window ([`STATION-o2.md`](STATION-o2.md)). Each such sign-on moves the Buddy List 32 pixels
up, until the next reset.

## The golden, and signing in after a reset

`.sgisession` starts `/usr/local/bin/icqwait`, which waits until 10.99.0.2 answers and then starts
Gaim. The golden is saved **with the tap down**, so the loop is still waiting in it, and each reset
gives a new sign-on:

1. Cold boot of the new disk on the station's launcher (`IRIS_STATE= IRIS_STATE_RW=1`), and at once
   `ip link set fuelrn0 down`. Do not stop `rn-wire.py` instead: after some minutes its socket is
   full, and `SAVEST` then waits for ever.
2. At the desktop, when the machine is idle and no Buddy List shows: park the pointer, `SAVEST golden`.
3. `ip link set fuelrn0 up`, or start again: the launcher does it. The Buddy List must open.

After a cold boot the arrow can stand 16 pixels from where the station thinks it is; a restore lines
the two up. So check it on the restored golden, not before the save. A new Iris binary needs a new golden.

Tried on the development Mac: a new process from such a golden was connected to the server after 8 s,
HiveBot was on the list, no error window came up, and Mozilla opened the search page.

OpenOffice's registration question and the store of compiled code: `docs/guests/fuel.md`.
Rollback: the old disk, the old golden and `IRIS_NET=off` go back together.

## Measured from inside the guest, 2026-12-27, on the development Mac

| From the guest | Result |
|---|---|
| `ping 10.99.0.2`, `10.99.0.50`, `hamsterdance.com` | replies |
| `1.1.1.1` and a LAN address | Network is unreachable |
| `1.1.1.1` after root adds a default route via `10.99.0.1` | 100% loss |
| listening on TCP | 111 (portmap), fam's port, 6000 (X), CUPS on 127.0.0.1 only |
| default routes | 0 |
| pinged after a pause with 3000 broadcasts, also with a restore after it | replies at once |

Ports 111, 6000 and fam's cannot be closed in IRIX without losing the desktop, so the port on the
bridge closes them: `rn-tapnet.sh` lets it talk to the gateway and the printer only, and no other
station reaches this one or is reached from it. X also has its own host list, with nobody added.
`root` and `demos` have no password, but no service that logs in from the network is left.

Not measured there, because that plane has neither labhost nor other stations; to measure on
labhost before the golden is taken into use: 10.99.0.1:22 and :8443 from the guest, with and
without a default route, and that `10.99.0.46` (`indyr4400`) does not answer the guest.
