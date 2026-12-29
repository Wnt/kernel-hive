# v120 on the retronet: web, ICQ and printing

Solaris 9 with CDE opens the museum's web in Firefox 2, signs in to the ICQ gateway with Pidgin 2.2.1 and prints to
[`hpm477`](../../guests/hpm477.md). Measured on 2026-12-28 in a sandbox on labhost, on the real retronet; the station itself has not been swapped yet. The guest itself: [`v120.md`](../../guests/v120.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.204`, **static**: after a restore the clock jumps, and a DHCP lease would have run out |
| MAC | real value in the box's `registry/local.env` as `RN_V120_MAC`; the repo has the placeholder `02:00:00:00:00:cc`. It is in the checkpoint, so changing it needs a cold boot |
| tap, guard | `v120rn0` on `vmbr-rn`, chain `V120RN-IN`, and the peer filter `rn_v120` (nft, bridge): the port talks only to the gateway `10.99.0.2` and the printer `10.99.0.50`. All by `streamhost/stations/v120/rn-tapnet.sh up` from the launcher |
| NIC | `-net nic,model=sunhme,netdev=rn0`: the hme on the board, `hme0`. `-device sunhme` would add a second card and leave the first without a cable. The MAC is also the IDPROM's, where Solaris takes it from |
| ICQ | UIN `12000`, password in `registry/local.env` as `RETRONET_ICQ_V120_PASS` |
| default route | none. `in.routed` and `in.rdisc` are renamed `.off`: without a default route Solaris starts them and would believe any router |

## How the disk was made

The scripts of `streamhost/stations/v120/guest/`, as root and in this order: `network.sh`, `programs.sh`, `session.sh`, `services.sh`, `dead-entries.sh`, `desktop-links.sh`; then `init 5`,
a cold boot, a login, the windows in place and `savevm golden`.

- **Printing.** The LP filters were not registered ("There is no filter to convert the file content"), so `network.sh` runs `lpfilter`. `lp`, `/usr/ucb/lpr` and Firefox's Print dialog go to `hpm477` as PostScript over port 9100.
- **Pidgin** is the SunFreeware package for Solaris 9, with the GTK+ 2.12 it needs. `pack-pidgin.py` makes the tar for the CD. The libraries are in `/opt/pidgin/lib`, for Pidgin alone; `/usr/local/bin/icq` starts it.
  Traps: without the link `liboscar.so.0` the account vanishes without a word; without its own `fonts.conf` it finds no fonts; it needs `LC_ALL=iso_8859_1`, the only 8-bit locale here, and a `charset.alias`.
- **X** no longer listens on TCP. `S98lemugfx` copies `Xservers.m64` over `Xservers` at every boot, so both are changed.

The packages are from archive.org, item `sunfreeware_20120304`, folder `sparc/9` in its tar:

| Package | SHA-256 |
|---|---|
| `atk-1.18.0-sol9-sparc-local.gz` | `21c066f68ac9bd139d82581d6d2de5fee1853658f052fb5f57d1c931fe9fe5d9` |
| `cairo-1.4.10-sol9-sparc-local.gz` | `35b6935610a938e1a66b2482ff9763870a09cae91562fd2ebd0bc8137d1befb5` |
| `expat-1.95.5-sol9-sparc-local.gz` | `ac24ceb012aa5fe38a79e4b5bfa4c81fc5e1186217e1734e6abad58626b6af1f` |
| `expat-2.0.1-sol9-sparc-local.gz` | `612dfec3c1b6316d35a78c5192c59c57031eee9c4c3b8d888925cfbc10f4a1a3` |
| `fontconfig-2.4.2-sol9-sparc-local.gz` | `43e9c086da805e736aea84a66febc6ce782b05bf1ed6a99a160ded5862382084` |
| `freetype-2.3.1-sol9-sparc-local.gz` | `7aa7eb65cb3e2621d0de819537322c5fe20b13ba1c558a324cb7f89d8ce4e987` |
| `glib-2.14.1-sol9-sparc-local.gz` | `62bfb6930bccec20ac913011e9e3ae2c31091654b111fa5e543ea412f54e894a` |
| `gtk+-2.12.0-sol9-sparc-local.gz` | `9396025ca62f858ceeaf3d86a6ff266ba37f9f092054b512dcf027bc8c76b062` |
| `jpeg-6b-sol9-sparc-local.gz` | `de533e495fb55d4cbd14efd6be20eb69017c1a775174e61accae80bf00c024ba` |
| `libgcc-3.4.6-sol9-sparc-local.gz` | `09e9caeefe2a701269e6835929b6531e1c25e5139627e45e957466f9fdd99016` |
| `libiconv-1.11-sol9-sparc-local.gz` | `c88b6a51db0a69496481659fdc83431e179ad97315e8b593d1f8b36b9195fd18` |
| `libintl-3.4.0-sol9-sparc-local.gz` | `e9d4345da7ef18c0db3d4a85dc9b70b1a08907a55c62aef77c832c6a9ff58b5c` |
| `libpng-1.2.20-sol9-sparc-local.gz` | `892e3ee4d67e6d112294c272e5a63a38d8c1c7aa4c41969bf6ed7d5990f4ebe0` |
| `libxml2-2.6.30-sol9-sparc-local.gz` | `cc9e1007d47297a2a0e7286a07f6554d175f21e14348b558341e36e69a0d7d65` |
| `ncurses-5.6-sol9-sparc-local.gz` | `6e034eb1bf55937133ac3507a17ead5e6ecbf86e0b9399357b31dc8e839253be` |
| `pango-1.18.2-sol9-sparc-local.gz` | `a6c276a0bda7139eed32979cd28a5909b87b8c8508a4bdd1f77c1e9c72073c45` |
| `pidgin-2.2.1-sol9-sparc-local.gz` | `9ce204ce663a6796e5e3be438e60c019a738d5e2e9631fba8077ec2e288d8b4e` |
| `xrender-0.8.3-sol9-sparc-local.gz` | `706c1847d141edd32e19d3498eff88c87d1c1ec09e81f42fb06e5a4665a2a025` |
| `zlib-1.2.3-sol9-sparc-local.gz` | `d505fbbd9b8a372bb2321fe37e41aa5fe17523a7913182149920f0d3733d4c13` |

## Measured on labhost

A copy of the station from its own launcher, one core, 2026-12-28:

| What | Result |
|---|---|
| restore into a new process | 2 to 6 s until it runs |
| ICQ after a restore | signs in again by itself in 33 to 60 s (109 s once, before the checkpoint was mended), also at the second of two restores in a row; HiveBot answered a message |
| printing 15 s after a restore | the page was in `hpm477`'s tray 31 s after the restore |
| Firefox | `http://www.sun.com/` from the museum's web |
| `10.99.0.1:22` and `:8443`, labhost's LAN address, the router, `1.1.1.1` | no answer or no route; the same after `route add default 10.99.0.1` |
| `10.99.0.46`, another station | no answer to `ping`, while labhost got one |
| idle load | 14 to 15 % of a core |

On the bench on the Mac: a stop of a minute with the ICQ connection cut, a new one 11 s after `cont`; 3000 broadcasts while stopped do not jam the hme (4 of 4).

**Traps of the checkpoint.**

- It remembers hardware addresses. A page sent right after the restore of a checkpoint that came from the bench never arrived. `ifconfig hme0 down; ifconfig hme0 up; ping hpm477` before
  `savevm`, on the real network, cured it.
  On the bench: `set_link rn0 off`, `ifconfig hme0 down; ifconfig hme0 up`, check with `netstat -pn` that only the machine's own address is left (`arp -a` hangs on the name server), `stop`, `set_link rn0 on`, `savevm`.
- It holds an open ICQ connection. For about 10 minutes after `savevm` the gateway still has the other end, and a restore in that time looks signed in but is not, until the gateway gives up. Wait 15 minutes before the first restore.

Services that listen in the guest: 80 (Apache), 111 (rpcbind and the few RPC services of the desktop), 7100 (fonts), 898 and 5987 (the server of the Solaris
Management Console). The last is a login, and root has no password; without it the console here would be empty. 7788 is the
[exec channel](../EXEC-CHANNEL-SPEC.md), for labhost alone. The peer filter lets only the gateway and
the printer reach these ports, no other station. Closed in the guest: telnet, ftp, rsh, rlogin, rexec, ssh, dtspcd, lpd, X11.

Not measured: whether another station can reach this one. The filter is the same table as for the way out.
