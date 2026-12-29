# Sun Ultra 45 (`ultra45`)

Solaris 10 6/06 (kernel patch 118833-17) with the Java Desktop System 3 (GNOME), for the 3D model of a Sun Ultra 45. Slot 246, UDP 54246, TCG.
Open to visitors since 27 December 2026.

**What the machine is not.** QEMU's `sun4u` is a Sun Ultra 5/10: one UltraSPARC-IIi at 360 MHz, OpenBoot 3.31, ATI Rage Pro, IDE disk.
The Ultra 45 had one or two UltraSPARC IIIi at 1.6 GHz. The poster and the start page say so, and so does `psrinfo -v`.

**The name is the Ultra 45's.** `uname -i` and `prtconf` say `SUNW,A70` and `prtdiag` says *Sun Ultra 45 Workstation*, as on the real machine:

- `nvramrc`, given with `-prom-env` in the launcher, renames the root node before the boot. It works at a cold start only, and a checkpoint keeps the
  result. The NVRAM itself is not in a checkpoint: `eeprom` before `savevm` and a new process lose it.
- Solaris looks for its modules under the platform's name. `/platform/SUNW,A70` is a copy of `SUNW,Ultra-5_10`, `/usr/platform/SUNW,A70` a link to it,
  and Sun's own, for the real hardware, stand beside them as `SUNW,A70.orig`.

**The screen is 1600x1000**, the shape of the wide display on the 3D model, set with `m64config -res 1600x1000x76 nocheck noconfirm -depth 24`.

**A real Ultra 45 in QEMU** was looked at in December 2026: QEMU knows the UltraSPARC IIIi as a processor only, without its PCI bridges and without a
machine, and no download of the Ultra 45's OpenBoot was found. It would not be faster either, as the processor stays emulated.

## Emulator

`/opt/qemu-museum-8`, the museum's common QEMU ([MUSEUM-QEMU.md](../lab/MUSEUM-QEMU.md)), with the firmware of `/opt/qemu-lemu-2`. 768 MB of memory.
An older build does not take `nvramrc` with `-prom-env`, so it can restore the checkpoint but cannot make the name at a cold start.

**Speed, December 2026.** SPARC64 has no KVM, so every instruction is translated. Solaris lost most of its time around the TLB: the guest has 64 entries,
changes the context at each process switch and each window trap, and QEMU emptied its own table with each. Build 8 keeps the translations the guest has
pushed out, in one bank per context, until the guest removes them, and looks up the next block of code without leaving the translated code.
OpenBoot reads the TLB before it changes a mapping and rewrites only what it finds there, so a read of the TLB drops the kept ones. Host CPU seconds for the
same work from the same checkpoint, single runs on a busy host:

| Work in the guest | build 5 | build 8's patches |
|---|---|---|
| start 20 small programs | 6.5 | 5.3 |
| `digest` of two libraries | 3.6 | 2.1 |
| `find` over 6453 files | 5.4 | 2.3 |
| a Perl loop | 8.2 | 3.7 |
| Terminal, double click to the window | 20 (22 s by the clock) | 14 (15 s) |

StarOffice, from the double click until the document is drawn, by the clock, two runs each on the final checkpoint: 111 and 95 s on build 5, 60 and 56 s
on build 8. Its empty window frame appears 4 to 8 s before that, so a window is not yet a program one can write in.

Solid fills and screen copies of the Rage Pro go a row at a time. 1500 random ones gave the same video memory in both builds.

**Pointer:** `reject-short=on` of `kh-ptr`. The guest is busy right after a restore, and homing sometimes took a stop short of the corner for the corner; every
click was then 40 to 280 pixels off until the next connection. Restores with the arrow off its target: 3 of 24 without it, none of 34 with it, on build 8.
Seen once in a browser, not explained: the first move after a restore, ten quick steps to 1400,300, stopped at 1278,300; the next moves were right. On a clone
it did not come back in 90 restores, 36 of them with the same ten steps.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/ultra45/ultra45-base.qcow2` | 1 158 528 512 | `0cea3010d8ce1a0ae121f294dd6886bcfff7be14a6da3b0dee11afdd0c957f57` |
| `stations/ultra45/disk.qcow2`, an overlay with the checkpoint, before the first start | 1 516 765 184 | `ced9e375a7864630671cfe6272c03f5f4a29f033b8ecd411d7ddf2e19aae15ad` |

Our own installation from Sun's DVD, archive.org item `solaris-10-6-06-enterprise-system`, `Solaris10_606_Sparc.iso`, 4 180 193 280 bytes, SHA-1
`cd61740d2fce9d38852ae3285110de664ede5370` as the item states it. Only the parts that the installation needs were fetched, so the sum of the
whole image was not checked. The disks are not in the repo and not ours to pass on; `tiles/ultra45.sh` only checks the hash.

- Root logs in without a password. The screen is 24 bits (`m64config -depth 24`, needs `vram-mb=8`).
- `/.dt/sessions/lastsession` holds `/usr/dt/config/Xsession.jds` **without a newline**; that makes the Java Desktop System the default.
- Mozilla opens `/usr/share/ultra45/index.html`. `/.gnome2/session-manual` starts `/usr/share/ultra45/autostart`: Mozilla, the terminal with `prstat`, Gaim.
- That autostart, jEdit and the size of the Mozilla window are only in the overlay. The base disk alone opens a small Mozilla window.
- `/.xscreensaver` has mode off and no lock, and `/usr/openwin/bin/xset q` says "DPMS is disabled". A checkpoint tried with a host clock five
  months ahead kept its picture.
- **StarOffice 7** (Product Update 6, part of the Solaris disc). The first start showed Sun's Binary Code License, accepted with the approval of the
  museum's owner. The user data fields are empty, the installation is the *Workstation* type into `/.staroffice7`, and the registration window was
  answered with *Never register*. No key was asked for. `/Desktop/star.desktop` starts `staroffice private:factory/swriter`, an empty document; Sun's own icon opened
  the list of templates (`slot:5500`).

## Checkpoint

Called `golden`, taken on labhost on 29 December 2026 after a cold start with the name of the Ultra 45. A checkpoint from an arm64 Mac loads here too, because
`ati-rage-pro.romsize=16384` is set on both sides (the trap is in v120.md).

To take it again: start without `-loadvm`, log in as `root` with an empty password, wait for Mozilla, the `prstat` terminal and Gaim with HiveBot, drag
Mozilla by its title bar to the right of the icons and click the title of the terminal, check that
`/usr/openwin/bin/xset q` says "DPMS is disabled". Start Java once: `HOME=/ DISPLAY=:0 /usr/sfw/bin/mozilla -remote "openURL(file:///usr/jdk/instances/jdk1.5.0/demo/applets/Clock/example1.html,new-window)"`,
wait for the clock and close that window; `java_vm` stays. Drag the Buddy List to x 1149 and its bottom edge up to
y 235: the window manager then puts HiveBot's conversation, which opens by itself about two minutes after a restore, below the list. With the list in the corner and
450 pixels tall there was no room, and the conversation covered the heading of the start page. Close HiveBot's conversation and click the empty desktop at 1040,640. Over the exec channel, let
`arp -d` for `10.99.0.1` and `10.99.0.2` and a `sync` run a few seconds after the connection has closed, then `savevm golden`.

**Gaim waits longer after each lost connection.** If it was cut off several times before the checkpoint, restart it first, or a restored machine takes
minutes to sign in. It notices the lost connection at its next message, one a minute. So: restore, see with `tcpdump` on the tap when the first packet to port 5190 leaves (46 s
in the last round), restore again, wait ten seconds less than that, save again. The machine then signs in 21 s after a restore.

**Why Java is already running:** on a slow host the first applet leaves its page empty while the Java machine starts. With the emulator held to a tenth of the
time on a Mac, the *Spreadsheet* page was still empty after 60 s and complete after 90 s. No trial left it empty for good, so a slow start is
the likely cause of the empty page visitors saw, not a proven one. With `java_vm` in the checkpoint, all nine applets were there within 45 s at 12 % of the time,
and *Spreadsheet* within 6 s at full speed. Idle load on the Mac stays at 3 to 5 % of a core.

**Menus, December 2026:** every desktop icon, panel button and Launch menu entry was opened once. Removed, because they showed only an error or nothing: On-Screen
Keyboard, Keyboard (accessibility), New Login in a Nested Window, Update Manager (menu and panel), SmartCard Console, the two Java IM demo links, Performance Meter,
Screen Resolution, Lock Screen, the `printers:///` entry, and Mozilla's bookmark folder *Java Desktop System*. The commands are in
[`ultra45-retronet.sh`](../../scripts/retronet/guest/ultra45-retronet.sh).

## Network

On the retronet at `10.99.0.206`, a fixed address without a default route: Mozilla opens the museum's web, Gaim has HiveBot on its list, and `lp`, Mozilla
and StarOffice print on [`hpm477`](hpm477.md). Solaris' own IP Filter lets nothing in but ping and, from the host alone, the exec channel; telnet is off.
`labctl exec ultra45 '<command>'` runs it as root.
How it is made, and how to take the checkpoint again: [`STATION-ultra45.md`](../lab/retronet/STATION-ultra45.md).

## Measured on labhost, 27 December 2026

The station with its daemon, host load 10 to 13. The browser was a headless Chrome on a Mac in the same network:

| What | Result |
|---|---|
| Restore | 1.9 s for the request; the first picture is back in the browser after 2.0 s |
| pointer from the browser | twelve moves, six of them after a restore: seen after 67 to 302 ms, and it settles on the target |
| dragging from the browser | a window moved with the pointer, text selected in the terminal |
| keyboard from the browser | a sentence with quotation marks in StarOffice, `uname -a` and `\| ~ { } @ # $` in the terminal, all correct |
| StarOffice 7 | an empty document after 61 s in the sandbox rig, 96 s in the browser test |
| terminal | about half a minute to open |
| CPU of one core | 0 % before the first visitor, 15 % idle with `prstat`, 40 to 60 % with a visitor's video, 100 % while StarOffice or Java starts |
| memory (RSS) | 860 to 950 MB with StarOffice open |

Earlier in a sandbox rig: `loadvm` 1.2 s, the Java 2D Demo opened after more than a minute, and a host clock five months ahead kept the picture.
Not measured: sound (off).

A window that comes to the front has a grey title bar for about three seconds. That is the slow guest, not a fault of the picture: a full redraw of the
emulator changes nothing.

**Trap:** Return pressed before a new terminal has the focus goes to the selected desktop icon and opens the program once more.
