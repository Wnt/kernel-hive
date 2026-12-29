# ultra80 on the retronet: web, ICQ and printing

Solaris 7 with Netscape 4.51 on the museum's web, Gaim 0.59.9 with HiveBot, and every print on [`hpm477`](../../guests/hpm477.md).
Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md); the machine: [`ultra80.md`](../../guests/ultra80.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.205`, **static** in the guest: a restored clock jumps, and a DHCP lease would be over |
| MAC | box-local in `registry/local.env` as `RN_ULTRA80_MAC`; the repo has the placeholder `02:00:00:00:00:cd`. It is in the IDPROM and in the checkpoint: a change needs a cold start and a new golden |
| tap / guard | `ultra80rn0` on `vmbr-rn`, chain `ULTRA80RN-IN`, both by `rn-tapnet.sh up` from the launcher |
| card | the machine's own `hme0`: `-net nic,model=sunhme`. With `-device sunhme` it would be a second card, and the on-board one would have no cable |
| ICQ | UIN `38000`, password box-local as `RETRONET_ICQ_ULTRA80_PASS` |
| default route | none (`/etc/defaultrouter` absent, `/etc/notrouter` present) |

## In the guest

`streamhost/stations/ultra80/guest/` has the scripts, run once as root on the disk of the exhibit:

| Script | What |
|---|---|
| `1-network.sh` | address, names, `hosts: files dns`, and `nscd` |
| `2-printing.sh` | the queue `hpm477`, the default printer |
| `gaim-silmukka` | starts Gaim with the session, puts its list in its place, and brings it back 30 s after a visitor quits it |
| `3-web.sh` | Netscape's Home button, toolbar and print command, the station's own page, the X server's access list |
| `4-services.sh` | last: everything another machine could log in through |
| `5-desktop.sh` | the front panel without dead ends: web links the museum has, *This Host* as a terminal, a new window of the running Netscape |

**Trap: `nscd`.** Netscape 4 without it looks names up inside itself, its own `select()` never sees the answer, and the whole browser hangs at the first
address, while `ping www.sun.com` works.

**Trap: the banner page.** Solaris 7's `netstandard` sends a page of its own before each job. `banner=never` is unknown to it and `lpadmin -o nobanner`
fails with "Bad file number", so the queue's own copy, `/etc/lp/interfaces/hpm477`, has `nobanner=yes`. The way is LPD (`netpr`, port 515), and what is
sent is always PostScript: text goes through the guest's own `postprint`.

**The X server** listened to everybody (`xhost +`). It is `xhost +local:` now, which is enough for Netscape's old Xlib.

## Messenger

Gaim 0.59.9 in `/opt/icq`, one 32-bit SPARC file with GTK+ 1.2.10 and glib inside, shared by the Sun stations: how it is built and installed is in
`STATION-blade1000.md`, which lands with that station. The session starts `gaim-silmukka`, HiveBot comes from the server's list. The password is in
`/.gaimrc` on the disk, readable by root only, and nowhere in the repo. Three things are this station's own:

- The binary has one more change, the same as on c3700: the format `m %d` in `src/list.c` is `m 1`. The server's list sets the privacy mode 4 (block some),
  Gaim saves it and may send an empty block list at the next sign-in, and HiveBot is gone. Here HiveBot stayed and answered with `m 4` too, once.
- The loop that starts Gaim outlives a logout: after the next login two Gaims signed each other out for ever, and the windows took the keyboard. A new
  loop now ends the old one. Take the checkpoint from a cold start.
- Gaim saves its list's size before it is set, so a second start made the list small. The loop writes `blist_pos` anew each time.

A restore is proven only when the gateway has dropped the old connection first: the bench's `socat` keeps it, and the restored Gaim then looks signed in.
Measured so, with no socket left and a new process: signed in after 7 s on new ports, HiveBot on the list and answering, `www.sun.com` in Netscape.
Two restores in a row without ending the old connection also work both times. After a pause with the connection ended at the gateway, Gaim signs in
again 4 s after `cont`; a message typed in those seconds is lost.

**Trap: a checkpoint from the test bench remembers the bench.** The ARP table is in it, and with the wrong hardware address for `10.99.0.2` the network
is dead for minutes after a restore. So the last thing before `savevm`: port off the bridge, `arp -d 10.99.0.2; arp -d 10.99.0.50`, look with
`netstat -pn`, `clear`. (`arp -a` hangs there: it asks DNS for names.) After such a restore the guest's first packet asks for `10.99.0.2` anew.

**The card after a pause.** The station is stopped while nobody watches, and broadcasts pile up. `sunhme` took 3000 of them while stopped and answered
ping afterwards, 2 of 2 with `cont` and 2 of 2 with `loadvm golden`. (The Cube's `sungem` hangs in the same test.)

## Containment, measured from the guest on the test bench (27 December 2026)

- `10.99.0.2` and `10.99.0.50` answer. No default route; `1.1.1.1` is "Net Unreachable". `in.routed` and `in.rdisc` are renamed `*.off`: Solaris starts
  the first when there is no default route, and it would learn one from any neighbour.
- Closed: ftp, telnet, smtp, finger, rexec, rlogin, rsh, printer, fs, dtspc, and XDMCP. inetd keeps `rpc.cmsd` (Calendar) and `rpc.rstatd`: without the
  second the front panel's performance meter opens a warning window at login.
- Open: `111` (rpcbind), `6000` (X, answers "Client is not authorized to connect to Server"), and `lockd`/`statd` on `4045` or a high port;
  `7788`, the [exec channel](../EXEC-CHANNEL-SPEC.md), for labhost alone.
- Between stations: `rn-tapnet.sh` lets the port talk to the gateway and the printer only. That filter has not run yet: the bench has no `nft`.

Not measured yet: the same on labhost, with `10.99.0.1:22` and `:8443`, the home network and `1.1.1.1`, also with a default route added by root.
