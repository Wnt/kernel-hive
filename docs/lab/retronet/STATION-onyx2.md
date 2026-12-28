# onyx2 on the retronet: web, ICQ and print

Mozilla on the SGI Onyx2 opens the museum's offline web, Gaim 0.64 signs in with
HiveBot on its list, and the queue `hpm477` prints. All three were tried on the development
Mac against a small copy of the plane; the station itself needs the new disk and a new golden.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md),
[`ICQ-CLIENTS.md`](ICQ-CLIENTS.md). The station: [`../../guests/onyx2.md`](../../guests/onyx2.md).
The wire and its reasons: [`STATION-indyr4400.md`](STATION-indyr4400.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.217/24`, **static**: it is the machine's `/etc/hosts` entry. No default route |
| MAC | real value box-local in `registry/local.env` as `RN_ONYX2_MAC`; the repo has the placeholder `02:00:00:00:00:d9`. It must keep SGI's prefix |
| tap / bridge | `onyx2rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/onyx2/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `ONYX2RN-IN` |
| peers | nft bridge table `rn_onyx2`: only `10.99.0.2` (gateway) and `10.99.0.50` (printer), in both directions |
| ICQ | UIN `62000`, password in `registry/local.env` as `RETRONET_ICQ_ONYX2_PASS` and on the station's disk |
| joined | 2026-12-28 |

## The wire

IRIX `ef0` (IOC3) in Iris, `run/net.sock`, `rn-wire.py` on the host, tap `onyx2rn0`, `vmbr-rn`.
The station's Iris binary already has all of it; only `iris.toml` changes. `IRIS_NET=off` unplugs
the port. The MAC is also the machine's serial number (`sysinfo -s`).

## In the guest

Two scripts in `scripts/onyx2/guest`, run once as root:

- `retronet-bake.sh`: address, `resolv.conf`, `nsswitch.conf`; of inetd's services only `sgi_fam`
  stays; Mozilla's defaults for every account; `/usr/local/bin/web` (a second start opens a window
  in the running Mozilla); the print queue.
- `icq-bake.sh UIN NAME PASSWORDFILE GAIM.tar`: Gaim from the `irix` station's SGI Freeware.

The queue belongs to ESP Print Pro, which is CUPS. Its own filters ask for a licence, so
`/etc/cups/interfaces/hpm477` converts text with IRIX's `lptops` and passes PostScript through to
`socket://10.99.0.50:9100`. `print-bake.sh` of the Indy does not suit this disk: `lp` here is not IRIX's.

IRIX's iconv knows `ISO8859-1` but not `ISO-8859-1`. Gaim then shows "There was an error receiving
this message" for whatever HiveBot says; `icq-bake.sh` changes the name in `liboscar.so`.

A machine that was paused longer than the server waits finds its connection dead. On the Fuel, with
the same Gaim, it signs in again by itself 12 s after the machine goes on; not tried here. The tar holds the `gaim` without its "Connection
Error" window ([`STATION-o2.md`](STATION-o2.md)). Each such sign-on moves the Buddy List 32 pixels
up, until the next reset.

## The golden, and signing in after a reset

`.sgisession` starts `/usr/local/bin/icqwait`, which waits until 10.99.0.2 answers and then starts
Gaim. The golden is saved **with the tap down**, so the loop is still waiting in it, and each reset
gives a new sign-on:

1. Cold boot of the new disk on the station's launcher (`IRIS_STATE= IRIS_STATE_RW=1`), and at once
   `ip link set onyx2rn0 down`. Do not stop `rn-wire.py` instead: after some minutes its socket is
   full, and `SAVEST` then waits for ever.
2. At the desktop, when the machine is idle and no Buddy List shows: park the pointer, `SAVEST golden`.
3. `ip link set onyx2rn0 up`, or start again: the launcher does it. The Buddy List must open.

After a cold boot the arrow can stand some pixels from where the station thinks it is; a restore lines the two up. So check it on the
restored golden, not before the save. A new Iris binary needs a new golden.

Tried on the development Mac: a new process from such a golden was connected to the server after 9 to 10 s, and HiveBot's greeting came.

OpenOffice's registration question and the store of compiled code: `docs/guests/onyx2.md`.
Rollback: the old disk, the old golden and `IRIS_NET=off` go back together.

## Measured from inside the guest, 2026-12-28, on the development Mac

| From the guest | Result |
|---|---|
| `ping 10.99.0.2`, `10.99.0.50` | replies |
| `1.1.1.1` | Network is unreachable |
| default routes | 0 |
| Mozilla, `http://search.retronet/` | the page opens |
| `lp` to the queue `hpm477` | the job arrived at the bench's printer |
| Gaim | signed in, HiveBot's greeting readable |

`root` and `demos` have no password; the port on the bridge lets the guest talk to the gateway and the printer only.

Not measured, to do on labhost before the golden is taken into use: 1.1.1.1 and 10.99.0.1:22 and :8443 from the guest with and without a
default route, a neighbour's address, and which ports the guest listens on.
