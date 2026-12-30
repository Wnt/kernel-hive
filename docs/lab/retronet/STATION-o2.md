# o2 on the retronet: the web, ICQ and the printer

The SGI O2 (IRIX 6.5.30) opens the museum's web in Mozilla, has HiveBot on Gaim's list and prints to `hpm477`.
The guest has a static address and no default route.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The station:
[`../../guests/o2.md`](../../guests/o2.md). The same way out of the container: [`STATION-indyr4400.md`](STATION-indyr4400.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.201/24`, **static**, above the DHCP pool |
| MAC | box-local, `RN_O2_MAC` in `registry/local.env`; `rn-tapnet.sh` has the placeholder `02:00:00:00:00:c9`. It keeps SGI's prefix |
| tap / bridge | `o2rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/o2/rn-tapnet.sh up` on every start |
| guard chain | `O2RN-IN` |
| peers | the gateway and the printer only (nft bridge table `rn_o2`); no other station reaches this one, nor it them |
| ICQ | UIN `63200`, nickname `o2`; the password is `RETRONET_ICQ_O2_PASS` in `local.env` and on the station's disk |
| joined | 2026-12-27 |

## The wire

```
IRIX ec0 -> MACE MAC-110 in Iris -> run/net.sock -> rn-wire.py (host) -> tap o2rn0 -> vmbr-rn
```

The O2's binary has the stream backend already, so it did not change. `rn-wire.py` is the Indy's file with one addition: it
hands broadcasts to the guest by its own address, because this Iris drops frames to the broadcast address.
It also answers the first segment of a connection older than itself with a reset to both ends. Two restores in a row
otherwise left Gaim on a dead connection for minutes, because the server still had the same one from the restore before.
`IRIS_NET=retronet` in `station.env` turns it on, `off` unplugs the port. The snapshot names the port's device, so a
golden made with the port empty does not fit.

## In the guest

`scripts/o2/guest/retronet-bake.sh`, then `icq-bake.sh`, both as root on the serial console; boot afterwards.

- **Address**: `/etc/hosts`, a /24 mask, no `static-route.options`, `routed` and `timed` off, `nameserver 10.99.0.2`.
- **Web**: Mozilla 1.7.12, on the disk already. Its home page is `http://www.sgi.com/`, set for every account in
  `defaults/pref/aa-museum.js`. `/usr/local/bin/web` opens a window in the running Mozilla or starts one; the
  desktop's `Web_Browser` and the Toolchest use it. `scripts/sgi/web-home.sh` repairs a disk where the home page opened
  empty ([`STATION-octane.md`](STATION-octane.md), "Web").
- **Screen**: 8 bits, unlike the Octane and the Fuel. xpdf complains about colours here too, but its buttons and fields can be read.
  It is 1600x1024 and the PROM's is 1280x1024, so a restore changes the size, and Iris then makes a new `fb.shm`. A
  daemon that had the first one open showed black (2026-12-30, 4 starts of 12). `x11-runtime.sh` now ends only when the
  file has the station's size (7 starts of 7), and `streamhost` follows a new file by itself (`capture/shm.rs`).
- **Printing**: the disk's `lp`, `lpr` and `lpstat` belong to ESP Print Pro (CUPS), whose own converters want a licence.
  The queue `hpm477` therefore has an interface script, `/etc/cups/interfaces/hpm477`: PostScript goes as it is, text
  through IRIX's `lptops`, to the printer's port 9100. `cupsd` listens on 127.0.0.1 only.
- **Printing from programs**: `scripts/sgi/print-apps.sh`, run in the guest as root, gives `hpm477` to the programs with
  settings of their own: OpenOffice, xpdf (also as `acroread`) and GSview. Each had an empty or a wrong print command.
  jot, NEdit, ImageView and Mozilla use the queue as it is.
- **OpenOffice**: `scripts/sgi/openoffice-profile.sh` gives `demos` a profile that is past its first start, so nobody meets the
  address book pilot or the registration question.
- **ICQ**: Gaim 0.64 (below), started at login by `.sgisession` and by the desktop's `Gaim`.
- **Closed**: every service of inetd but the desktop's file monitor, IRIX's `lpsched` and XDMCP. X still listens on
  port 6000, but `xhost` lets in only the machine itself. `root` and `demos` have no password; nothing takes a login.

## Gaim

SGI Freeware's build, n32 with GTK2. It was taken from the `irix` station's disk, only what it loads: 17 MB in
`/usr/freeware`, a path that is compiled in. GTK's `gdk-pixbuf.loaders` is made by the bake; without it there are no icons.

A restored machine finds its connection dead. Gaim's `autorecon.so` signs in again, but Gaim first put up a "Connection
Error" window. `scripts/o2/guest/gaim-no-dialog.py` turns that code into a branch. So a wrong password shows no window either.

`blist_pos` in `.gaimrc` counts only when the file has its `sound_files` and `pounce` blocks too.

## Measured on labhost, 2026-12-28

In a sandbox beside the station, one core, host load 8 to 15:

| | |
|---|---|
| Cold boot to the desktop; Gaim signed in | 222 s; 17 s later |
| Restore in a new process | 2.6 to 2.8 s, answers `ping` at once |
| Gaim after a restore, twice in a row without cutting the old connection | signed in after 57 s and 55 s |
| "hello from the O2 station" to HiveBot | an answer in the window |
| Desktop at rest | 19 to 31 % of one core |
| `lp` of a text | one page on `hpm477`, the picture is right |
| `ping` 10.99.0.2 and .50; 10.99.0.46 | replies; 100 % loss |
| 10.99.0.1:22 and :8443, the LAN, 1.1.1.1 | closed, also with a default route |
| Mozilla from its icon to `search.retronet` | about 3 minutes: its code was still being recompiled. With two cores: not measured |

## Measured on the test bench, 2026-12-27

On a Mac, against the museum's own web and ICQ server and a stand-in for the printer.

| | |
|---|---|
| `ping` 10.99.0.2 and 10.99.0.50 | replies |
| `ping` 10.99.0.1; 1.1.1.1 | 100 % loss; Network is unreachable |
| default routes | 0 |
| `www.sgi.com` and `search.retronet` in Mozilla | shown, also after a restore |
| `lp` of a text; Print in Mozilla | 6.7 KB and 726 KB of PostScript came out at port 9100 |
| Restored in a new process, old connections cut | signed in after 37 s, HiveBot on the list, no error window |
| "hello from the O2" to HiveBot | an answer in the window |
| Idle, desktop with Gaim | 7 % of one M5 core |

## On labhost, once

1. `RN_O2_MAC` in `registry/local.env`; the new disk beside the old one in `assets/o2/disk`; `tiles/o2.sh`.
2. In a sandbox: a cold boot with `IRIS_NET=retronet IRIS_STATE= IRIS_STATE_RW=1`, Gaim signed in, each demo and
   Mozilla once for `state/jit`, then `SAVEST golden` (`docs/guests/o2.md`, "Baking the golden").
3. From the guest: 10.99.0.1:22 and :8443, the LAN and 1.1.1.1 are closed, also after root adds a default route.
4. `scripts/retronet/bot/install-bot.sh --apply`, so that HiveBot greets 63200.

Rollback: the old disk, the old golden and `IRIS_NET=off` go back together.
