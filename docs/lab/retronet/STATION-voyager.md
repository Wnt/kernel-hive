# voyager on the retronet: web, ICQ and print

HotJava 1.0 on Solaris 2.6 opens the museum's offline web, Gaim 0.59.9 signs in with HiveBot on its list, and the queue `hpm477`
prints. All three were tried on labhost.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md).
The station: [`../../guests/voyager.md`](../../guests/voyager.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.218/24`, **static** (`le0`). No default route. Resolver `10.99.0.2` |
| MAC | real value box-local in `registry/local.env` as `RN_VOYAGER_MAC`; the repo has the placeholder `02:00:00:00:00:da`. It is in the checkpoint, so it must be the one the checkpoint was taken with |
| tap / bridge | `voyagerrn0` on `vmbr-rn`, made and guarded by `streamhost/stations/voyager/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `VOYAGERRN-IN` |
| peers | nft bridge table `rn_voyager`: only `10.99.0.2` (gateway) and `10.99.0.50` (printer), in both directions |
| ICQ | UIN `26000`, password in `registry/local.env` as `RETRONET_ICQ_VOYAGER_PASS` and on the station's disk |

The card is the machine's own LANCE Ethernet. A visitor is root here without a password. That opens nothing: the port on the bridge
passes frames only to and from the gateway and the printer.

## In the guest

The scripts are in `scripts/build-guests/tiles/voyager-solaris`, run as root in number order. The ICQ password is a parameter there.

1. `1-network.sh`: address and names; `in.routed` and `in.rdisc` away, because Solaris starts them when there is no default route.
2. `2-quiet.sh`: servers nobody can reach, the power manager and the volume manager off.
3. `3-printer.sh`: LP's own `netstandard` sends PostScript over LPD. `nobanner=no` is wired into it: the queue has its own copy without the banner page.
4. `4-gaim.sh`: one binary, built in a Solaris 7 guest with GTK+ 1.2 linked in, from Gaim 0.59.9 and tru64's
   `gaim-0.59.9-icq-ssi.patch`. The linker of 2.6 refuses it, since `libm.so.1` has no version `SUNW_1.1` there. `verneed.py` marks that need as
   weak in the file; every function it uses is in the older library. The buddy list is saved with `m 1`, otherwise the
   privacy mode of the server's list hides HiveBot from the second sign-in on.
5. `5-session.sh`: what CDE opens at login. HotJava starts 40 seconds before Gaim: both want most of the 256 colours, and the
   first one gets them. `cmaphold` starts before both, see [the colours](#the-colours-of-gaims-windows). *Suspend System* and *Power Manager* are out of the workspace menu.
6. `6-seal.sh`: `inetd` keeps Calendar, ToolTalk and the load meter; telnet, ftp and the r-commands are off, and so is XDMCP. Caches away, free space zeroed.

7. `scripts/build-guests/unix-exec/enable-exec.py`, on labhost: the line of the [exec channel](../EXEC-CHANNEL-SPEC.md) in `inetd.conf`, port 7788.

## The colours of Gaim's windows

Until 2026-12-30 Gaim's windows could turn nearly black with black text while a visitor used the machine. All programs share the 256 cells of
one colour map. When Gaim signs in again, as it does after every restore, it gives the 14 cells of its greys and its selection blue back to
the X server. HotJava then fills them with the colours of a page's pictures (cell 204 went from `d6d6d6` to `171f22`), and windows of Gaim still use the old
cells. A map that is full before Gaim starts does no harm: GTK+ takes the nearest colours there are.

`/opt/icq/bin/cmaphold` asks for the same colours, read-only, and never ends, so the cells are never free. It is `cmaphold.c`, built by
`cmaphold.sh`: compiled on the host with clang, linked in the guest, which has `ld` but no compiler. `sessionetc` starts it first.
`tru64` and `c3700` have a program of the same name for the same reason.

To try it: `cmaphold fill &` takes every cell that becomes free. Then break Gaim's connection. Without the holder all 14 cells change, with it
the greys stay. The colour map can be read with `xwd -root`.

## Measured on labhost, 2026-12-28

| What | Result |
|---|---|
| HotJava's Home button | the search page of the retronet within 14 s |
| ICQ | HiveBot signed on, answered in 6 s |
| print | `lp /etc/motd`: a page out of `hpm477` in 15 s |
| print from HotJava, 2026-12-30 | a page of 76 KB is with a fast receiver 5 s after the *Print* button; the rest of the wait is the printer's |
| neighbours | the gateway and the printer answer a ping; the host and other stations do not |

## Measured on the development Mac, 2026-12-28

| What | Result |
|---|---|
| web | the search page and www.sun.com of 1998 with its pictures |
| print | `lp /etc/motd` and HotJava's welcome page arrived as PostScript at the copy's LPD; no paper was printed |
| restore into a new process, old ICQ connection dead | signed in again within half a minute; HiveBot answered in 5 s |
| CPU, idle, after the restore | 4 % of a core |
