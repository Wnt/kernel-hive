# Inside the rhapsody station

What the museum added to Rhapsody DR2 for Intel. The station is described in
[`docs/guests/rhapsody.md`](../../../docs/guests/rhapsody.md).

| Here | In the guest | What it is |
|---|---|---|
| `kh-serial.c` | `/usr/local/bin/kh-serial`, started by init for `ttyda` in `/etc/ttys` | the root shell on COM1 for `labctl exec` |
| `insession.c`, `gopen`, `inlogin`, `gkill` | `/usr/local/bin` | from that shell: open a program on the visitor's desktop, run a command in the visitor's session, end a program |
| `sndplay.m` | `/usr/local/bin/sndplay` | plays sound files through the SoundKit |
| `2650_Disks` | `/etc/startup/2650_Disks` | checks and mounts the two SCSI disks |
| `bochsfb/` | `/private/Drivers/i386/BochsFB.config` | display driver for QEMU's standard VGA card, up to 1600x1200 in 32 bits; `mk.sh` builds and installs it |
| `ps2fix.pl` | run once as root | repairs Apple's PS/2 mouse and keyboard drivers, which made a held mouse button let go |
| `clockfix.pl` | run once as root | repairs the kernel's clock, which stepped back by 10 ms many times a second; films then jumped to their end |
| `desktop/` | `/Local/Library/Backgrounds/Rhapsody.tiff`, `Default.WSShelf` of `Viewer.app` | the background picture (`backdrop.py` in Blender, `glow.py`, `to_tiff.py`) and where the icons stand |
| `moviekeys/` | `/usr/local/lib/MovieKeys.dylib`, loaded by `QuickTimePlayer.app` | a full screen that keeps the film's shape, plays without gaps and that Esc leaves; `mk.sh` builds it in the guest and adds it to the player |
| `hivecut/` | `/Local/Applications/HiveCut.app` | the video editor |
| `hiveoffice/` | `/Local/Applications/HivePaint.app`, `HiveWrite.app` | the paint program and the word processor; `tools/pack.sh` makes the archive for the guest |

`golden/bake.sh` runs on the server and makes the station's start state again from the clean disks and the parts above;
`docs/guests/rhapsody.md`, "A new golden", has the steps.

`ptraddr.py <station dir>` runs on the server: it finds the address of the guest's pointer for
`kh-ramabs` after a new golden, in about half a minute.
