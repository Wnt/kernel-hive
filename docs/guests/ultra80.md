# Sun Ultra 80 (`ultra80`)

Solaris 7 11/99 (kernel patch 106541-08) with CDE, StarOffice 5.1 and Netscape 4.51, for the 3D model of a Sun Ultra 80. Slot 247, UDP 54247, TCG.
Open to visitors since 27 December 2026.

**What the machine is not.** LEMU's `sun4u` is a Sun Ultra 5/10: one UltraSPARC-IIi at 360 MHz, OpenBoot 3.31, ATI Rage Pro, IDE disk. Solaris says
`SUNW,Ultra-5_10`. The Ultra 80 had up to four UltraSPARC II at 450 MHz. The poster says so.

## Emulator

LEMU as in [v120.md](v120.md), with one more patch, in **its own prefix `/opt/qemu-lemu-2`** (sparc64 and `qemu-img` only). The checkpoints of `v120`,
`c3700` and `p5550q` stay on `/opt/qemu-lemu`; prove a restore of each before anybody joins the two.

`0006-sparc64-idle-loop-across-a-page.patch`: LEMU recognises the idle loop of Solaris by its instructions, and puts the processor to sleep there. It
looked at one 8 KB page only. In this kernel the call is at 0x10044014 and the loop begins on the page before, so the idle machine took 100 % of a core.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/ultra80/ultra80-base.qcow2` | 298 046 464 | `25970c63325c6250071637145f2ccd28f487f1484ec16437701e71b61d2d727e` |
| `stations/ultra80/disk.qcow2`, an overlay with the checkpoint, before the first start | 278 790 144 | `ab435a142d8a6a734f32f78c49ba6d1381b68919fc5b430d55dbad3547d3509d` |

Our own installation from Sun's CDs, archive.org item `solaris_7_1199_sparc_202208`:

| Disc | Bytes | Hash |
|---|---|---|
| `Sol7.1199.Sparc.iso` | 647 782 400 | SHA-256 `0ba4420965c13d408698b115a3332979d4c2cf20beec1ef76bff2d537e7aa69b` |
| `Sol7.1199.SoftwareSupplemental.iso` | 176 914 432 | SHA-256 `c5e40fe2ae4a7af0365a53a3862d6fbbea9e3be857d6ba8ad5ea85a289a55021` |
| `StarOffice5.1Sparc.iso` | 652 304 384 | SHA-1 `7d6f6dd58bcbc4a25d5371ba68264c98d351e319` |
| `Sol7.1199.NetscapeCommunicator.4.51Sparcx86.iso` | 290 959 360 | SHA-1 `555b95d356cdc71827d48ee75f0f82c4eaff4ea5` |

No product key was asked for or typed, and StarOffice was never registered. The serial number that OpenBoot prints at a cold start is the emulator's
own dummy. The disks are not in the repo and not ours to pass on; `tiles/ultra80.sh` only checks the hash.

How it was installed: Entire Distribution with 64-bit support, host `ultra80`, `/` 5600 MB, swap 295 MB, `/export/home` 200 MB; root logs in without a
password; `m64config -res 1280x1024x76 -depth 24` (needs `vram-mb=8`); StarOffice with `setup /net` into `/opt/office51` and the user part into
`/Office51`. `/.dt/sessions/sessionetc` opens Netscape on `/export/home/web/index.html`, the Icon Editor, the terminal and Gaim. It runs `xhost +local:`,
because Netscape's static Xlib does not understand the cookie of the session. The base disk alone starts an older session: the last version is in the overlay.

## Checkpoint

Taken on labhost with the station's own binary and device set. An earlier one from an arm64 Mac did not load ("Bad config data: i=0x31", the option
ROM of the card, see the trap in v120.md), so `-global ati-rage-pro.romsize=16384` is part of the device set.

To take it again: delete the snapshot, start without `-loadvm`, log in as `root` with an empty password, wait for the four windows and HiveBot in Gaim's list, check that
`xset q` says "DPMS is disabled", type `(sleep 5; /Office51/bin/soffice) &` in the terminal and click *Two* at once. Close the tips, open
*New Drawing*, and drag the lower edge of the window up to y=930: it opens over the whole screen, and a visitor could not get back to *One*.
Return to *One*, `sync; clear`, click the terminal's text area, `savevm golden`.

**Trap:** a line longer than 256 characters typed into the terminal is cut.

## The front panel

Every item of the panel and of its menus was opened once on 28 December 2026. `guest/5-desktop.sh` repairs what did not work: *Find Web Page*, *Solaris
Support* and *AnswerBook2* point to pages the museum has, *Netscape Communicator* and *Java demos* open a window of the Netscape that runs, and *This Host*
is a plain terminal, because the original asks `dtspcd`, which is off. *Fish Tank* (8-bit screens only), *SunSolve Online*, *Open Floppy* and *Open CD-ROM* are gone, and so are
the items of the Application Manager that need a diskette, a disc, a PC card, `powerd`, `dtspcd` or books on the disk.
The padlock opens with Return: root has no password.

## Network

The retronet and nothing else: `10.99.0.205` on the on-board `hme0`, through the tap `ultra80rn0`. Web, ICQ and printing, the scripts that set the guest
up, and the traps: [`STATION-ultra80.md`](../lab/retronet/STATION-ultra80.md). Root has no password, so nothing in the guest takes a login over the
network: inetd keeps only `rpc.cmsd` (the calendar) and `rpc.rstatd` (the front panel's meter), the login screen answers no XDMCP, and the X server accepts local programs only.

`labctl exec ultra80 "<cmd>"` is a root `/bin/sh` behind the guest's inetd, [`sh_tcp`](../lab/EXEC-CHANNEL-SPEC.md). After a new checkpoint without it:
`scripts/build-guests/unix-exec/enable-exec.py ultra80` on labhost, then recapture.

## Measured on labhost, 27 December 2026

The hidden station with its daemon, driven by `scripts/dev/station-drive.py`, host load about 6:

| What | Result |
|---|---|
| Restore button | 0.9 s, back to the first picture |
| pointer | two points checked on the framebuffer |
| keyboard and a program | `uname -a; dtcalc &` in the terminal, the calculator opened within 15 s; *Two* shows the drawing |
| CPU of one core | 0 % before the first visitor, 12 % idle desktop, 37 % while a program starts |
| memory (RSS) | 440 MB |
| cold start | under three minutes to the login screen at nice 19, with a file system check |

Not measured: a browser, sound (off), and the CPU with a visitor's video stream.
