# Sun Ultra 45 (`ultra45`)

Solaris 10 6/06 (kernel patch 118833-17) with the Java Desktop System 3 (GNOME), for the 3D model of a Sun Ultra 45. Slot 246, UDP 54246, TCG.
Open to visitors since 27 December 2026.

**What the machine is not.** LEMU's `sun4u` is a Sun Ultra 5/10: one UltraSPARC-IIi at 360 MHz, OpenBoot 3.31, ATI Rage Pro, IDE disk. Solaris says
`SUNW,Ultra-5_10`. The Ultra 45 had one or two UltraSPARC IIIi at 1.6 GHz. The poster and the start page say so.

## Emulator

`/opt/qemu-lemu-2`, the package of [ultra80.md](ultra80.md), with patch 0006 for the idle loop. 768 MB of memory.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/ultra45/ultra45-base.qcow2` | 1 158 528 512 | `0cea3010d8ce1a0ae121f294dd6886bcfff7be14a6da3b0dee11afdd0c957f57` |
| `stations/ultra45/disk.qcow2`, an overlay with the checkpoint, before the first start | 1 550 647 455 | `68c5bcad43b6e6aa285572a95e51c289d95de2710b554a6c852c07d23b419ac7` |

Our own installation from Sun's DVD, archive.org item `solaris-10-6-06-enterprise-system`, `Solaris10_606_Sparc.iso`, 4 180 193 280 bytes, SHA-1
`cd61740d2fce9d38852ae3285110de664ede5370` as the item states it. Only the parts that the installation needs were fetched, so the sum of the
whole image was not checked. The disks are not in the repo and not ours to pass on; `tiles/ultra45.sh` only checks the hash.

- Root logs in without a password. The screen is 24 bits (`m64config -depth 24`, needs `vram-mb=8`).
- `/.dt/sessions/lastsession` holds `/usr/dt/config/Xsession.jds` **without a newline**; that makes the Java Desktop System the default.
- Mozilla opens `/usr/share/ultra45/index.html`. `/.gnome2/session-manual` starts `/usr/share/ultra45/autostart`: the terminal with `prstat`.
- That autostart, jEdit and the size of the Mozilla window are only in the overlay. The base disk alone opens a small Mozilla window.
- `/.xscreensaver` has mode off and no lock, and `/usr/openwin/bin/xset q` says "DPMS is disabled". A checkpoint tried with a host clock five
  months ahead kept its picture.
- **StarOffice 7** (Product Update 6, part of the Solaris disc). The first start showed Sun's Binary Code License, accepted with the approval of the
  museum's owner. The user data fields are empty, the installation is the *Workstation* type into `/.staroffice7`, and the registration window was
  answered with *Never register*. No key was asked for. `/Desktop/star.desktop` starts `staroffice private:factory/swriter`, an empty document; Sun's own icon opened
  the list of templates (`slot:5500`).

## Checkpoint

Called `golden`, taken on labhost with the station's own binary and device set, from a session that was first saved on an arm64 Mac. That works because
`ati-rage-pro.romsize=16384` was set on both sides from the start (the trap is in v120.md).

To take it again: start without `-loadvm`, log in as `root` with an empty password, wait for Mozilla and the `prstat` terminal, check that
`/usr/openwin/bin/xset q` says "DPMS is disabled", `sync`, close the extra terminal, click the empty desktop, wait half a minute, `savevm golden`.

## Network

`-nic user,restrict=on`, no forward. The guest has telnet and a root without a password, so it must stay unreachable. It is not on the retronet: a tap
needs a new checkpoint.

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
