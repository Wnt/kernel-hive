# blade1000 on the retronet: web, ICQ and printing

Solaris 8 on the Sun Blade 1000's stand-in opens the museum's web in Netscape 4.76, prints on
[`hpm477`](../../guests/hpm477.md) and signs in to the ICQ gateway with Gaim 0.59.9. The guest itself: [blade1000.md](../../guests/blade1000.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.207`, **static** (a lease would run out when a checkpoint jumps ahead in time) |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_BLADE1000_MAC`; the launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:cf`. It is in the IDPROM and the checkpoint: a change needs a cold boot and a new golden |
| tap / bridge | `blade1000rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/blade1000/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `BLADE1000RN-IN` towards labhost |
| peer filter | nft bridge table `rn_blade1000`: the port talks to `10.99.0.2` and `10.99.0.50` and to no other station, in either direction |
| ICQ | UIN `31000`, nickname `blade1000`, password in `registry/local.env` as `RETRONET_ICQ_BLADE1000_PASS` |
| NIC | `-net nic,model=sunhme`, the Ethernet on the board, `hme0`. `-device sunhme` would add a second card and leave this one without a cable |
| default route | none, and `in.routed` and `in.rdisc` are renamed `.off`: without a default route Solaris starts `in.routed`, which would learn routes from any other machine |
| joined | 2026-12-27 |

## What was set in the guest

The scripts are in `scripts/build-guests/blade1000/`; they ran as root over telnet, which `9-telnet.sh` closes before it shuts the machine down.

- `1-network.sh`: `/etc/inet/hosts`, `/etc/inet/netmasks`, `/etc/resolv.conf` with `10.99.0.2`, `hosts: files dns`, `/etc/notrouter`.
- `2-printing.sh`: the LP service had been taken out of the start; the queue `hpm477` is the default. The guest's own filters make
  PostScript of text, and `netstandard` sends it by LPD. Netscape's Print window comes up with `lp` and *Color* already chosen.
- `3-close.sh`: see below.
- `4-session.sh`: the welcome text, the session, the Gaim icon in the drawer above the text editor, two bookmarks.
- Netscape: the globe's address is in `/usr/dt/appconfig/types/C/sdtweb.dt`, not in `preferences.js`. Both, and the action
  `BladeNetscape`, lead to `http://search.retronet/`. The page on the machine itself is a bookmark.

**Trap:** the disk of a golden is not clean, as the snapshot was taken while the machine ran. A cold boot can stop at *RUN fsck MANUALLY*:
Return for the empty root password, `fsck -y -F ufs /dev/rdsk/c0t0d0s0`, then `reboot`.

## Gaim

Gaim 0.59.9, built from source for Solaris 7, 8 and 9 on SPARC: one 32-bit file, GTK+ 1.2.10 and glib inside, only Solaris's own libraries
outside. It started here on Solaris 8 without anything else installed.

- `build-gaim.sh` with the two patches: `gaim-0.59.9-solaris-sparc.patch` (server-side buddy list for the ICQ gateway from tru64's patch, a check of the
  connection every 20 s, sign-in again after 2, 4 ... 60 s without a dialog) and `gaim-0.59.9-window-place.patch`. gcc 3.4.6 also needs an empty
  `G_GNUC_PRETTY_FUNCTION` in `glib.h`, and must not see libiconv's `iconv.h` and `libintl.h`.
- `gaim-install.sh UIN PASSWORD NICKNAME X Y` puts it in `/opt/icq` and writes `/.gaimrc`, readable by root only. The password is in the disk, not in git.
- `gaim-silmukka`, started by the session, brings Gaim back 30 s after a visitor quits it.
- This disk has the build before the window-place patch, so the buddy list moved down 24 pixels at each new sign-in. `Dtwm*positionIsFrame: False` in
  `/.Xdefaults` stops that here.

Measured on the test bench, with the final disk and the gateway's old connection cut first: Gaim had signed in again within 10 s of the restore, and
HiveBot was in the list and answered a message. It stayed there through three
dropped connections and three restarts of Gaim. The saved list does carry `m 4` (block some), which on c3700 made HiveBot disappear; see STATION-c3700.md if it ever does here.

## Closed doors

Three doors stay open in the guest: `rpcbind` (111), the calendar's `rpc.cmsd`, and the X server's 6000, which asks for the session's cookie (this
Xsun has no `-nolisten`; the session says `xhost +localhost`, not `xhost +`). The peer filter hides them from every other station; only the gateway and
the printer could reach them. Everything else in `inetd.conf` is off, telnet, rsh, rlogin, rexec, ftp and ToolTalk's `ttdbserverd` among them, as are
`statd`, `lockd`, XDMCP (`Dtlogin.requestPort: 0`) and syslog over the network (`syslogd -t`).

Port 7788 is the [exec channel](../EXEC-CHANNEL-SPEC.md), for labhost alone.

Without that channel, type `(stty -echo; exec sh) </dev/cua/a >/dev/cua/a 2>&1 &` in the Terminal window: a root shell then listens on the
station's `serial.sock` until the next reset.
