# octane on the retronet: the web, ICQ and the printer

The SGI Octane (IRIX 6.5.30) opens the museum's web in Mozilla, has HiveBot on Gaim's list and prints to `hpm477`.
The guest has a static address and no default route.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The station:
[`../../guests/octane.md`](../../guests/octane.md). The same way out of the container: [`STATION-indyr4400.md`](STATION-indyr4400.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.202/24`, **static**, above the DHCP pool |
| MAC | box-local, `RN_OCTANE_MAC` in `registry/local.env`; `rn-tapnet.sh` has the placeholder `02:00:00:00:00:ca`. It keeps SGI's prefix |
| tap / bridge | `octanern0` on `vmbr-rn`, made and guarded by `streamhost/stations/octane/rn-tapnet.sh up` on every start |
| guard chain | `OCTANERN-IN` |
| peers | the gateway and the printer only (nft bridge table `rn_octane`); no other station reaches this one, nor it them |
| ICQ | UIN `63000`, nickname `octane`; the password is `RETRONET_ICQ_OCTANE_PASS` in `local.env` and on the station's disk |
| joined | 2026-12-27 |

## The wire

```
IRIX ef0 -> IOC3 Ethernet in Iris -> run/net.sock -> rn-wire.py (host) -> tap octanern0 -> vmbr-rn
```

The Octane's binary has the stream backend already, so it did not change. `rn-wire.py` is the O2's file without its
broadcast rule, which IOC3 does not need. It resets connections from before the restore, so Gaim signs in again.
`IRIS_NET=retronet` in `station.env` turns it on, `off` unplugs the port. The snapshot names the port's device, so a
golden made with the port empty does not fit.

## In the guest

As root on the serial console: `scripts/octane/guest/retronet-bake.sh`, then `icq-bake.sh`; a cold boot and one login;
then `retronet-finish.sh`, which clears left-over windows and halts. The emulator's `cow commit` then writes the disk.

- **Address**: `/etc/hosts`, a /24 mask, `nameserver 10.99.0.2`, no route out.
- **Web**: Mozilla 1.7.12, on the disk already. Its home page is `http://www.sgi.com/octane/`, set for every account in
  `defaults/pref/aa-museum.js`: IRIX reads that folder in reverse order, so the name must sort first. The value is
  `data:text/plain,browser.startup.homepage=http://…`: Mozilla takes a plain address there for a file with the setting in it
  and shows an empty page. `scripts/sgi/web-home.sh` repairs an older disk, and puts the desktop's `Web_Browser` into the
  Icon Catalog in place of two Mozilla icons, which asked for a profile when a Mozilla was running. `/usr/local/bin/web`
  opens a window in the running Mozilla or starts one; the desktop's `Web_Browser` and the Toolchest use it.
- **Printing**: the disk's `lp` and `lpr` belong to ESP Print Pro (CUPS), whose own converters want a licence. The queue
  `hpm477` therefore has an interface script, `/etc/cups/interfaces/hpm477`: PostScript goes as it is, text through IRIX's
  `lptops`, SGI pictures through `imgcopy`, to the printer's port 9100. `cupsd` listens on 127.0.0.1 only.
- **Printing from programs**: `scripts/sgi/print-apps.sh`, run in the guest as root, gives `hpm477` to the programs with
  settings of their own: xpdf (also as `acroread`) and GSview. Each had an empty or a wrong print command.
  jot, NEdit, ImageView and Mozilla use the queue as it is.
- **Screen**: 24 bits for every program (`scripts/octane/guest/desktop-24.sh`). With 256 shared colours, Gaim, the desktop
  and the background used them all, and xpdf's toolbar was white on white.
- **OpenOffice** is not on this disk. Its icons in the Icon Catalog led nowhere and are gone.
- **ICQ**: Gaim 0.64 as on the O2 ([`STATION-o2.md`](STATION-o2.md), "Gaim"), started at login and by the desktop's `Gaim`.
- **Closed**: every service of inetd but the desktop's file monitor, IRIX's `lpsched` and XDMCP. Open: the port mapper
  (111), the file monitor's port and X (6000), which refused a stranger. `root` and `demos` have no password.

`stopgfx` also switches the desktop off for the next boot; `retronet-finish.sh` switches it on again.

## Measured on the test bench, 2026-12-27

On a Mac, against the museum's own web and ICQ server and a stand-in for the printer.

| | |
|---|---|
| `ping` 10.99.0.2 and 10.99.0.50 | replies |
| `ping` 1.1.1.1; default routes | Network is unreachable; 0 |
| `search.retronet` in Mozilla | shown, also after a restore; a second double-click opens a second window |
| `www.sgi.com` in Mozilla | shown |
| `lp` of a text, a PostScript file, an SGI picture; Print in Mozilla | PostScript came out at port 9100; the text also after a restore |
| Restored in a new process, old connections cut | connected again after 22 s, HiveBot on the list, no error window |
| "hello from the Octane" to HiveBot | an answer in the window |
| Idle after a restore, desktop with Gaim | 2.3 % of one M5 core |
| Stopped, 3000 broadcasts to its port, resumed; the same with `LOADST golden` | answers `ping` in 3 of 3; 3 of 3, also when the asker had forgotten its address |

## Measured on labhost, 2026-12-28

In a sandbox beside the station, one core, with the launcher, `rn-tapnet.sh` and `rn-wire.py` of this branch and the
real gateway and printer. The golden was made there from a cold boot. The station itself has not been switched yet.

| | |
|---|---|
| Restored in a new process, twice in a row | 3.9 s and 3.8 s; Gaim signed in and HiveBot answered both times |
| `lp` of a text straight after a restore | on `hpm477`'s tray 18 s after the restore |
| `search.retronet` in Mozilla | shown; its code is in `state/jit` |
| `LOADST golden` in the running machine | 0.8 s; answers `ping` after it |
| Stopped, 3000 broadcasts, resumed | answers `ping`, 4 of 4 |
| Pointer at four places after a restore | on the spot |
| Idle, desktop with Gaim | 10.5 % of one core |
| From the guest: gateway 80 and 5190, printer 9100 | open |
| From the guest: 10.99.0.1:22 and :8443 | no answer, also with a default route added; the host itself reaches both |
| From the guest: the LAN | unreachable; with a default route added, no answer |
| From the guest: 1.1.1.1:443 | unreachable; not seen with a default route added (the output was cut) |

The console is IOC3 UART A, port 8880 in the station's network namespace. After a restore its first answer can be late:
wait for `login:` before typing.

## On labhost, once

1. `RN_OCTANE_MAC` in `registry/local.env`; the new disk beside the old one in `assets/octane/disk`; `tiles/octane.sh`.
2. In a sandbox: a cold boot with `IRIS_NET=retronet IRIS_STATE= IRIS_STATE_RW=1`, Gaim signed in, each demo and
   Mozilla once for `state/jit`, then `SAVEST golden` (`docs/guests/octane.md`, "Baking the golden").
3. From the guest: 10.99.0.1:22 and :8443, the LAN and 1.1.1.1 are closed, also after root adds a default route.
4. `scripts/retronet/bot/install-bot.sh --apply`, so that HiveBot greets 63000.

Rollback: the old disk, the old golden and `IRIS_NET=off` go back together.
