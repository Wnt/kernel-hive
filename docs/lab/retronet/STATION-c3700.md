# c3700 on the retronet: web, printing and ICQ

HP-UX 11i v2 on the hp workstation c3700. Mozilla 1.7 opens the museum's web, HP-UX's own `lp` prints to the
museum's HP printer ([`hpm477`](../../guests/hpm477.md)), and Gaim 0.59.9 signs in to the ICQ gateway with HiveBot in its list.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md).
The guest itself: [`docs/guests/c3700.md`](../../guests/c3700.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.209`, **static** in `/etc/rc.config.d/netconf`, DNS `10.99.0.2` |
| MAC | the real one is `RN_C3700_MAC` in the box's `registry/local.env`; the launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:d1`. It is in the checkpoint, so a change needs a new one |
| tap / bridge | `c3700rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/c3700/rn-tapnet.sh up`, which the launcher runs before the guest |
| guard | chain `C3700RN-IN` toward labhost, and the bridge table `rn_c3700`: the port passes traffic to and from `10.99.0.2` and `10.99.0.50` only |
| ICQ | UIN `37000`, nickname `c3700`, password in `registry/local.env` as `RETRONET_ICQ_C3700_PASS`; only HiveBot on the server-side list (`"ssiContacts": "bot"`) |
| NIC | `-device tulip`, `lan0` in the guest |
| default route | none (`ROUTE_COUNT[0]=""`) |

The gateway's DNS answers every name with its own address, so `/etc/nsswitch.conf` says `files [NOTFOUND=continue] dns` and
`/etc/hosts` has `c3700` and `hpm477`.

## Making the disk

Everything in the guest is made by `bake.sh` in `scripts/build-guests/tiles/c3700-retronet/`. It comes in on a CD, because the guest has no other way in:

```sh
mkiso.sh DIR_WITH_GAIM PASSWORD_FILE bake.iso    # the CD holds the password: never publish it
# start the guest with one more drive, for the build only:
#   -drive if=scsi,bus=0,index=2,media=cdrom,readonly=on,file=bake.iso
# in the guest, as root (the serial line has a login too):
mkdir -p /cdk; mount -F cdfs -o cdcase /dev/dsk/c0t2d0 /cdk; sh /cdk/bake.sh /cdk
```

Then a cold boot without the CD and a new checkpoint. The old one cannot be kept: it holds a user-mode network card.

## Web

Mozilla opens the start page of the machine itself, with links to `http://search.retronet/` and to a few sites of the time.
The personal toolbar has *Search*, *Hewlett-Packard* and *This machine*.

## Printing

One queue, `hpm477`, the system default. Its interface script (`hpm477.lp`) gives each file to `hpsend`, the museum's filter for the
raw port 9100, so there is no banner page. Mozilla prints with `lp -dhpm477`, and a visitor can type `lp FILE`.
The image had the start link of the scheduler renamed to `xS720lp`; `bake.sh` puts it back.

## Messenger

Gaim 0.59.9 with the patch of [`tru64`](ICQ-STATION-tru64.md) (server-side list, and signing in again by itself after a lost connection), built
in a throwaway copy of the guest with `build-gaim.sh`. GTK+ 1.2.10 is HP's own, in `/opt/gnome`; only gcc 4.1.1 was brought in, and it is not on
the station's disk. HP-UX 11.23 has no `hstrerror()`, so the script adds one.
The screen has 256 colours: `cmaphold` keeps Gaim's colours allocated and `.gtkrc` pins them, as on `tru64`.

`/.dt/sessions/sessionetc` starts Gaim after Mozilla. The yellow figure on the front panel starts it again if a visitor closes it.

## Containment

Root has no password, so nothing may come in. Two filters see to it, and neither needs the other.

On labhost, `rn-tapnet.sh` lets the port talk to the gateway and the printer only, in both directions. No other station reaches this one, and it reaches
none of them, whatever root changes in the guest.

In the guest, IPFilter (`/etc/opt/ipf/ipf.conf`) blocks every new TCP connection and all UDP
except the answers of the DNS on `lan0`. It keeps no state, so a restored checkpoint has nothing to forget. `inetd` no longer
starts telnet, ftp, the r-commands or the small services, and `sshd` is off. X11 (6000) and the desktop's RPC services still listen, behind the filter.

## Measured on the test bench, 27 December 2026

A copy of the station on an M5 Mac, on a small retronet with the museum's own web behind it, a stand-in for the printer, and a local copy of the
ICQ server. The numbers from labhost are below.

| What | Result |
|---|---|
| restore into a new process, the ICQ server had dropped the old connection | signed in after 9 s, HiveBot's greeting 5 s later, an answer to a typed line |
| web after the restore | `http://search.retronet/`; before it `http://www.hp.com/` |
| print after the restore | Mozilla: 40 073 bytes of PostScript; `lp /etc/issue`: the file and nothing else |
| from the guest | `10.99.0.2` and `10.99.0.50` answer; no default route; `1.1.1.1` does not |
| into the guest | 15 TCP ports tried (21, 22, 23, 80, 111, 512 to 515, 6000, 6112 and others): none opens |
| idle desktop | 2.7 to 5.4 % of a core |
| two restores in a row, each in a new process, the old connection left open at the server | three pairs: signed in every time after 1 to 15 s; HiveBot greeted and answered a typed line five times of six, the first time it kept to its cooldown |
| paused for 60 s, connection cut at the server, resumed | signed in again after 2 s by itself; HiveBot visible |
| paused, 3 000 broadcasts sent to the port, resumed | network card answers 4 of 4 pings; three times plain, three times with a restore |

Before the local ICQ server was in use, Gaim signed in to the museum's own gateway and showed HiveBot too.

## Measured on labhost, 28 December 2026

A copy of the station in a sandbox on the real retronet, one core; the station itself still ran its old disk.

| What | Result |
|---|---|
| restore into a new process and start | 3.4, 4.2 and 8.1 s, the last at a load of 13 |
| ICQ on the museum's own gateway | signed in 17 to 22 s after the start, also at a second restore right after the first; HiveBot in the list, and it answered a typed line |
| paused, connection cut at the server, resumed | signed in again after 13 and 21 s by itself, HiveBot in the list; a message after that was not tested (the keys went to the buddy list) |
| web | `http://search.retronet/` from the start page |
| print | Mozilla: one page, delivered by `hpm477` (its `/api/pages`) |
| idle desktop | 14 to 15 % of the one core, 622 MB |
| network 4.5 min after a restore | gateway (80, 5190) and printer (515) open |
| isolation, without and with a default route set by root | labhost 22 and 8443, its LAN address, the router, 1.1.1.1 and `indyr4400` closed; from labhost itself 22 and 8443 answer |

## Traps

- **Take the checkpoint while Gaim dials, not while it is signed in.** A checkpoint with a live connection brings back old TCP sequence numbers. If the
  server still holds the connection from the restore before, Gaim does not notice, never signs in and loses what the visitor types. Load a
  checkpoint while the server drops new SYNs to port 5190 and its end of the connection is cut, then go on with the next point.
- **No neighbours of the bench in the checkpoint.** The gateway and the printer have other MACs there, and the network would stop about 3 min after a
  restore. Take the machine's port off the bridge, `arp -d` both addresses, check each with `arp ADDRESS` (`arp -an` prints nothing here, even when there
  is an entry), wait until Gaim starts a new dial (a burst of ARP questions 9 s after the one before; retries come 12, 24 and 48 s apart), `savevm`.
- **HiveBot does not greet c3700** until its row in `roster.json` is `onboarded` and `install-bot.sh --apply` has run. Until then a visitor opens the chat
  by a double click on HiveBot.
- **Text typed in the first seconds after a pause can stay unsent**: the buddy list takes the focus when Gaim signs in again.
- **HiveBot missing at the second sign-in.** The server's list sets the privacy mode 4 (block some). Gaim saves it, and at the next sign-in, also after a
  restore, it sends an empty block list; the gateway then hides everybody. `bake.sh` changes one format string in the program (`m %d` to `m 1`) so that it
  always saves "allow all". Other stations with this Gaim may have the same fault.
- **The buddy list moves by one window frame** (6 and 27 pixels) every time Gaim signs in again. `.gaimrc` starts it a little too high for that reason.
- **Doubled letters came from the repeat delay.** The X server sets the USB keyboard driver to repeat after 250 ms, and a key held for 190 ms
  (a slow typist) typed twice about once in 40. On a clone the driver's own 500 ms gave 0 doubles in 400 keys held for 190 ms, and 0 in 80 each at 300
  and 400 ms. [`kbdelay`](../../../scripts/build-guests/tiles/c3700-retronet/kbdelay) sets it at login. The checkpoint of 29 December has the value written
  straight into its saved memory, so nothing else in it changed; its disk does not have `kbdelay` yet, so a cold boot of that disk is back at 250 ms.
- **HP-UX neither writes over nor removes a running program**, so `bake.sh` stops Gaim and `cmaphold` first.
- **Mozilla asks for a profile** if the disk comes from a checkpoint, because its lock is still there. `sessionetc` removes the lock.
- `perl -0` cannot match a zero byte; `bake.sh` uses `-0777`.
