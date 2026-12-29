# p5550q on the retronet: web, ICQ and print

Firefox 2.0.0.20 on AIX 5.3 opens the museum's offline web, Gaim 0.59.9 signs in with HiveBot on its
list, and the queue `hpm477` prints. All three were tried on the development Mac against a small copy
of the plane, and on labhost in a sandbox on the real one. The station itself is not switched over yet.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md),
[`ICQ-STATION-tru64.md`](ICQ-STATION-tru64.md) (Gaim and its patch). The station: [`../../guests/p5550q.md`](../../guests/p5550q.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.208/24`, **static** in the ODM (`en0`). No default route. Resolver `10.99.0.2` |
| MAC | real value box-local in `registry/local.env` as `RN_P5550Q_MAC`; the repo has the placeholder `02:00:00:00:00:d0`. It is in the checkpoint, so it must be the one the checkpoint was taken with |
| tap / bridge | `p5550qrn0` on `vmbr-rn`, made and guarded by `streamhost/stations/p5550q/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `P5550QRN-IN` |
| peers | nft bridge table `rn_p5550q`: only `10.99.0.2` (gateway) and `10.99.0.50` (printer), in both directions |
| ICQ | UIN `55000`, password in `registry/local.env` as `RETRONET_ICQ_P5550Q_PASS` and on the station's disk |
| joined | 2026-12-27 |

The card is the `spapr-vlan` the machine already had. Use `-netdev` with `-net nic`: its place on the
virtual bus (71000002) must stay, because the launcher's Forth names the two disk buses after it.

A visitor is root here without a password and can take the guest's own filter down. That opens nothing:
the port on the bridge passes frames only to and from the gateway and the printer, so no other station is
reached from here or reaches this one. The guest's filter is the second lock, not the first.

## In the guest

The scripts are in `scripts/build-guests/tiles/p5550q-retronet`, run as root in number order over the
serial socket (`serial-run.py`); files go in on a CD image. The ICQ password is a placeholder there.
They are the steps of 27 December 2026 put in order; they have not been run again from the start as they stand.

1. `1-network.sh`: address, `inetd` with only the desktop's RPC services (Calendar, ToolTalk), no XDMCP,
   no remote syslog, and AIX's own packet filter: from the network only answers, DNS and ping.
   A reset that answers a dead connection has no ACK flag, so web, ICQ and printer have a rule each.
   Without them Gaim did not notice in two minutes that a restore had killed its connection.
2. `2-gaim.sh`: Gaim with the guest's gcc 4.8.4 and GTK+ 1.2 of IBM's Linux Toolbox. Two patches:
   tru64's `gaim-0.59.9-icq-ssi.patch`, then `streamhost/stations/p5550q/gaim-0.59.9-aix.patch`
   (declarations before statements, fixed places for the windows).
3. `3-printer.sh`: a queue backend that sends PostScript and PCL as they are, gives plain text an A4
   page and line ends, and sends the job over LPD to 10.99.0.50 itself. IBM's `rembak` puts an `L` line in
   the control file, and the printer made a banner page of it for every job.
4. `4-session.sh`: Gaim's account, Firefox's pages, paper and bookmarks, and what CDE opens at login.
5. `5-seal.sh`: caches and shell history away, free space zeroed, power off. The history holds the password.

Headers used: `glib-devel-1.2.10-2`, `gtkplus-devel-1.2.10-3` (IBM AIX Toolbox), removed after the build.

6. `scripts/build-guests/unix-exec/enable-exec.py`, on labhost: the line of the [exec channel](../EXEC-CHANNEL-SPEC.md) in
   `inetd.conf`, and a filter rule for `10.99.0.1` to port 7788 before the one that denies the rest.

## The checkpoint

Cold boot, log in as root, wait for the five programs. Firefox opens in the corner: drag it to 440,20.
Click in the terminal, rest the pointer at 1100,700, and when HiveBot is on the list `savevm golden`.
"Signon Error: Authentication Failed" came once, when a boot followed soon after the last run had been
cut off; Gaim then signed in by itself. Close the box before saving.

## Measured on the development Mac, 2026-12-27

| What | Result |
|---|---|
| `10.99.0.2`, `10.99.0.50`, any name | answer |
| `1.1.1.1` | cannot reach the network; 100 % loss after root adds a default route via 10.99.0.2 |
| TCP 21 23 111 512-514 657 6000 6112 9090 32768 from the gateway's address and from another one | closed |
| restore into a new process, old connection dead | signed in again after 10 s and 50 s in two runs; HiveBot answered |
| paused, connection cut by the server, resumed | signed in again within 22 s; what is typed to HiveBot before that is lost |
| print | text, PostScript and a Firefox page arrived whole at the copy's LPD; no paper was printed |
| CPU, idle, after the restore | 3 to 4 % of a core (6 to 12 % before the change) |

## Measured on labhost, 2026-12-27

A clone in a sandbox, one core, load 6 to 7, the checkpoint from the arm64 Mac:

| What | Result |
|---|---|
| start with the checkpoint | 5.1 s; `loadvm` in the running process 1.9 s |
| ICQ after each of the two | signed in after 63 s and 56 s, HiveBot answered both times |
| Firefox | www.ibm.com of 1998 with its pictures |
| `10.99.0.1` :22 and :8443, labhost's LAN address, the router, `1.1.1.1`, `10.99.0.46` | closed or no answer, also after root adds a default route via 10.99.0.1 |
| the same `10.99.0.1` ports from labhost itself | open, so the refusal is the guard's |
| idle | 18 % of a core, 680 MB |
| real printer | the text page and, with `rembak`, a banner page |

With the new backend one job is one page on the real printer. The checkpoint for the station was then
saved on labhost. One saved on another bench can hold that bench's MAC of `10.99.0.50` in the ARP table,
and jobs then wait in the queue: `arp -d 10.99.0.50` before saving, and print once.

`10.99.0.46` did not answer labhost's
ping either, so its silence proves nothing here; the peer rules were read from nft.
When Gaim signs in again its window takes the keyboard: click in the terminal before typing.
