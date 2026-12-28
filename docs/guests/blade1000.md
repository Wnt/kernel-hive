# Sun Blade 1000 (`blade1000`)

Solaris 8 7/03 (kernel patch 108528-22) with CDE, the GIMP 1.0.4, GNU Emacs 20.6, Ghostscript 5.10, StarOffice 7 and
Netscape Communicator 4.76, for the 3D model of a Sun Blade 1000. Slot 245,
UDP 54245, TCG. Open to visitors since 27 December 2026.

**What the machine is not.** LEMU's `sun4u` is a Sun Ultra 5/10: one UltraSPARC-IIi at 360 MHz, OpenBoot 3.31, ATI Rage Pro, IDE disk. Solaris says
`SUNW,Ultra-5_10`. The Blade 1000 had one or two UltraSPARC III. The poster says so.

## Emulator

`/opt/qemu-lemu-2`, the package of [ultra80.md](ultra80.md), with patch 0006 for the idle loop. 512 MB of memory.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/blade1000/blade1000-base.qcow2` | 476 286 976 | `4cc4ebe9256b92f5733c7e47b46227c9c10e732be14e917b24f2ade76ecf6dec` |
| `stations/blade1000/disk.qcow2`, an overlay with the checkpoint `golden` | 1 028 784 359 | `af650cd5e50b08b1cda5eb11bd4ceb378050428590badf46d46e0523e76444bf` |

Our own installation from Sun's CDs, archive.org:

| File | Bytes | SHA-256 | Item |
|---|---|---|---|
| Solaris 8 HW 7/03 SPARC, disc 1 | 617 984 000 | `f3091fa9a85dc4fe09b54e3ad754ec34df995637a2440547f799e2b958b77741` | `solaris8_703sparc` |
| the same, disc 2 | 263 761 920 | `2badb4cf445d432a60c3bf9328fbdf9ead40ba1ca2d43e9145485973f8e450ca` | `solaris8_703sparc` |
| Solaris 8 Software Companion, June 2000 (7z) | 313 715 010 | `9854e91867f08a71b5fcfac83bc521c0d32d7c9fbe4c331afedc38d0315645dc` | `solaris-8-software-companion-sparc-intel-jun-2000-rev-a.-7z` |
| StarOffice 7 Product Update 5 (zip) | 253 162 864 | `a19d599ee331da2c11ffe7cd7b6e46865828c6f512ae45ca7c233e90e81fde2d` | `star-office-7.0.5-sunwsom` |

The disks are not in the repo and not ours to pass on; `tiles/blade1000.sh` only checks the hash.

- Root logs in without a password. The screen is 24 bits (`m64config -depth 24`, needs `vram-mb=8`). The violet backdrop and palette are our own.
- `/.dt/sessions/sessionetc` opens the GIMP with `/export/home/docs/tiger.bmp`, Emacs with `welcome.txt`, the terminal and Gaim.
- `/etc/dt/appconfig/types/C/blade.dt` and `blade.fp` put programs in the drawer above the text editor icon.
- StarOffice is in `/usr/staroffice7`, its user part in `/staroffice7` (`/.sversionrc` points there). The museum's owner accepted its licence and
  Netscape's. Registration was declined (*Never register*), and the user data fields are empty.
- Netscape came with Solaris. The globe in the front panel ignored the home page in `/.netscape/preferences.js` and showed the version page, so line 40
  of `/usr/dt/appconfig/types/C/sdtweb.dt` gives `sdtwebclient` the address, now `http://search.retronet/`; the page on the machine itself, `file:/export/home/web/index.html`, is a bookmark. `sessionetc` removes a stale
  `/.netscape/lock`.
- **Trap, Ghostscript from the front panel:** `gs` waits for Return after a page. An action without a terminal has no standard input, so `gs`
  went on at once, erased the page and left a white window for good. The action therefore reads from a pipe that never has anything in it:
  `mkfifo /export/home/docs/.wait`, then `gs -r72 tiger.ps <>/export/home/docs/.wait`. An idle `gs` stays behind when its window is closed.
- **Trap, power saving:** see v120.md. The session runs `xset -dpms; xset s off; xset s noblank`.

## Checkpoint

A snapshot saved on an arm64 Mac loads here, because `ati-rage-pro.romsize=16384` was set on both sides from the start (the trap is in v120.md).
The final one, with the network, was saved on an arm64 Mac.
After a login the GIMP needs about a minute and a half. Then drag its picture to the right of the tools. Emacs, the terminal and the buddy list come up in place. In the
terminal start `/usr/staroffice7/program/soffice /export/home/docs/newsletter.rtf &` with `LD_LIBRARY_PATH` unset, and click *Two* before its window
appears: it opens in the workspace that is showing, after about two minutes. If a recovery question comes, answer *No*. Close the style list with F11 if it shows, and drag the window up, clear of the front
panel. Back in *One* click the terminal's text area, `sync; clear`, and save. The final snapshot is called `golden`.

**Trap, ARP:** a checkpoint remembers the MAC addresses of the gateway and the printer. Saved on a test bench, it is cut off for minutes on the real
retronet. So take the port off the bridge, run `arp -d 10.99.0.2; arp -d 10.99.0.50` in the guest, `clear`, and save at once.

## Network

On the retronet at `10.99.0.207` since 27 December 2026: the museum's web in Netscape, ICQ with Gaim, printing on `hpm477`, no route out.
[STATION-blade1000.md](../lab/retronet/STATION-blade1000.md) has the setup and what is closed. Root has no password, so telnet stays shut.

`labctl exec blade1000 "<cmd>"` is a root `/bin/sh` behind the guest's inetd, [`sh_tcp`](../lab/EXEC-CHANNEL-SPEC.md). After a new checkpoint without it:
`scripts/build-guests/unix-exec/enable-exec.py blade1000` on labhost, then recapture.

Measured on the test bench (M5 Mac) after a restore of this disk: Gaim signed in within 10 s, the globe's page was open within 40 s of the click, a page printed
from Netscape reached the printer, idle CPU 2 % of one core. StarOffice's print button also reached the printer.

On labhost, 28 December 2026, a clone of the station on one core at nice 19, load 8 to 14: start with the checkpoint 3.9 to 4.2 s; ICQ signed in 11 to
18 s after the start and again when Gaim was restarted; HiveBot answered; one page on `hpm477`; 7 % of a core idle; 400 MB. The pointer was right to the
pixel after four `loadvm` in a row with one client attached.

## Measured on labhost, 27 December 2026, before the network

The station with its daemon, and a visitor in a headless Chrome on another machine:

| What | Result |
|---|---|
| pointer, from the mouse to the drawn picture | twelve points: 101 to 200 ms |
| keyboard | terminal and StarOffice, special characters included |
| the GIMP, StarOffice, a window drag | a brush stroke, a line of text and bold text, all as drawn |
| Netscape from the globe | the whole page 31 to 32 s after the click, in two runs; the window comes a little earlier and is empty until then |
| Restore to golden | picture back in 1.6 s |
| CPU of one core | 0 % before the first visitor, 12 to 23 % idle, 100 % while StarOffice or Netscape starts to work |
| memory (RSS) | 571 to 612 MB |

After a click on *Two*, wait until the window is drawn before clicking in it: in one test a click and typing about two seconds later never reached
StarOffice, four seconds later they did.

A sandbox rig at nice 19 on two cores, host load 4 to 11, with test snapshots. Not the station with its daemon:

| What | Result |
|---|---|
| start with a snapshot | 1.3 s; `loadvm` in the same process 0.4 to 0.6 s |
| a host clock five months ahead | the picture stays |
| pointer, straight through `kh-ptr` | ten points: 0 px error, 26 to 382 ms |
| keyboard | commands typed in the terminal |
| CPU of one core | 5 % idle desktop, 60 % while Ghostscript draws, 100 % in a GIMP filter |
| GIMP filters | Apply Canvas was ready within 15 s; Cubism was a quarter done after two minutes |
| memory (RSS) | 231 MB after the start, 565 MB with a filter running |
