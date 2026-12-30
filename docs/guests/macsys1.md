# macsys1 guest

A Macintosh 512K of 1984 with System 1.0 and Finder 1.0, two drives, four 400K diskettes
and an ImageWriter. Host-native MAME 0.289, driver `mac512k` (until 2026-12-30 `mac128k`, two diskettes); public ID and station directory
`macsys1`, slot 199, UDP 54199.

| what | where |
|---|---|
| the emulator: its patches, ROMs and gates | `scripts/build-guests/emulators/native.d/macsys1.sh`, run by `build-mame-native.sh macsys1` |
| its command line, disks and input settings | `streamhost/stations/macsys1/station.env.fixture` |
| the checkpoint | `stations/macsys1/sta/mac512k/golden.sta`: the Finder's desktop with four disks, the window of Write/Paint open |
| Restore | in-process: fresh media, then `LOADST golden` ("Fresh media" below) |

## Four diskettes in two drives

| Disk | What is on it | Changed by us |
|---|---|---|
| System Disk | System 1.0, Finder 1.0, `Imagewriter` | no |
| Write/Paint | MacWrite, MacPaint | `Hello picture`, and `Letter with picture`, a MacWrite letter with that drawing in it; no System Folder |
| Multiplan Master | Multiplan 1.02 | `Budget`, a small sheet with a total; no System Folder |
| PageMaker | Aldus PageMaker 1.2 and its Quick Tour | see below |

System 1.0 was kept: Multiplan 1.02 and PageMaker 1.2 both run on it. PageMaker was made for 512 KB.

**The disk box.** `MAME_NATIVE_DISK_BOX` names the diskettes that are in no drive. When the Mac ejects one, `media-hook.sh`
puts another in a second and a half later: the one the Mac asks for, else the next in turn. So a visitor
opens a program on a grey (ejected) disk with a double-click, and File > Eject brings the next disk.

**How the hook knows what the Mac asks for.** The ROM writes 30 (`dsReinsert`) to `DSErrCode` ($AF0) as it draws "Please
insert the disk", and at that write `ReqstVol` ($3EE) points at the volume. Read them at the write, not later:
measured, `ReqstVol` belonged to another call 40 ms afterwards, and $AF0 keeps its 30 when the box has gone. A poll
therefore put in the wrong disk, and the Mac went round between two of them for ever.

**The disks come back after a program.** As it starts, Finder 1.0 calls `UnmountVol` for each volume that is in no drive, so after
Quit only the disks in the two drives had an icon. That is the Finder of 1984, not the disk box. When the Finder has come up after
a program and waits, the hook therefore presses Command-E (Eject) for the visitor and puts in a disk the Mac does not know, until
all four are back, about 40 s after Quit. The desktop can be used meanwhile: a visitor who opens a program in the middle gets it,
and the rest of the disks come after the next Quit. Patching the Finder to keep the volumes also worked, but cost five or six more disk swaps
at each Quit.

**One System only.** Write/Paint and Multiplan Master came with a System Folder each, and with those PageMaker, opened after
MacPaint, could stop at "Please insert the PageMaker Master disk". They are gone, as owners of two drives did it. Two things had to stay on the disks:
the `Imagewriter` driver, invisible, which the programs look for on their own disk ("There is no printing resource"), and Multiplan's
font Seattle, which came in its System and is now inside the program.

**The PageMaker disk.** Aldus's Program disk as published by macintoshgarden.org, with three changes. The old `DeskTop` file is
gone, as Finder 1.0 drew the disk's icon from it as a blank; the Finder made a new one. The volume is called PageMaker, as the
old name did not fit. Times and Helvetica (`FONT` resources of Aldus's own Startup disk) are inside the program: System 1.0
has neither, the Quick Tour is set in them, and without them its text ran over the edge of the paper.

**Disks and checkpoint belong together.** The four templates in `assets/macsys1/media/mac512k/` were copied out of the
drives at the moment `golden.sta` was saved. The Finder writes on every disk it sees, so other copies would not match
its memory. A plain `LOADST golden` after disk writes gives a bomb with ID 27: always restore through the media hook.

**Why it feels slow.** The machine runs at real speed (35 ms from pointer to picture on a rig). What one waits for is
the diskette: MacPaint opens in 12.5 s, with 128K the same, Multiplan in about 25 s and PageMaker's Quick Tour in 65 s; its two pages print for 3 minutes.

**Checked on a rig on another machine (2026-12-30).** Each program opened from its grey disk; a Multiplan sheet saved and gone
after Restore; prints from Multiplan and PageMaker, whole; both drives emptied and filled again; 40 Restores,
each followed by opening MacPaint. After Quit from each of the four programs all four disks came back, on the rig; on the station,
after MacPaint. Rollback of that change: the four disks, `media-hook.sh` and `golden.sta`, each beside the live file as `*.pre-disks`; put all six back together.

## The ImageWriter

**What a visitor does.** Open the `Write/Paint` disk and MacPaint, draw, and choose File > Print: the
page comes at once, MacPaint asks nothing. Or open MacWrite, type, choose File > Print..., pick a
quality and press OK. High strikes every line twice half a dot apart, Standard once, and Draft uses
the printer's own letters with the wide gaps between words that Draft always had. Several pages and
copies are one printout. A drawing takes about 15 s, a full page longer.

**How it works.** MAME's own `printer` device sits on the Mac's printer port (`-printer printer`) and
writes each byte it receives to `-prin`, the station's `printer.bin`. `kh-prints` reads that file
(`scripts/prints/sources/macsys1.json`) and `scripts/prints/as_pages/imagewriter.py` draws the pages:
9.5 x 11 inch pin-feed paper at 144 dots an inch. Both disks already carry Apple's `Imagewriter`
file. The spool fits: with 48K free on Write/Paint, a MacPaint page filled with patterns (34 KB to
the printer) came out whole.

**Sources.** Codes, pitches and letters: *Imagewriter User's Manual, Part I: Reference* (Apple
030-0730-B, archive.org item `imagewriter-user-manual-reference-030-0730-b`), chapters 4 and 5,
appendixes B and D. The place of the first dot on the paper is the driver's own: MacWrite's print
record has rPage 0,0,752,640 and rPaper -36,-20,756,660 at 72 x 80 dots an inch, so the head starts half an
inch below the perforation and a quarter inch from the sheet's left edge. Not drawn: vertical tabs,
national letters, and the shapes of the printer's proportional letters. MacPaint and MacWrite do not use them.

**Two faults of MAME's `mac128.cpp`** kept every print from working;
`mame-mac128-printer-port.patch` corrects both.

- CTS reached the serial chip upside down, so the Mac waited for ever for a printer that was ready.
- The serial chip ran on 3.9168 MHz. The Mac's clock for it is 3.672 MHz, so "9600 baud" was 10200, the
  printer read the stop bit as bit 7, and one of the eight wires printed nothing.

**An emptied file at every start and Restore.** The third entry of `MAME_NATIVE_DISK_TEMPLATE` is an
empty file, `assets/macsys1/media/imagewriter-empty.bin` (mode 444). A start and a Restore copy it over
`printer.bin` as a new file, and `kh-prints` then takes the last visitor's paper away.

**The checkpoint belongs to the printer.** `-printer printer` changes the savestate signature
(`87d97500`, 2883 entries, to `be5bad35`, 2928). The new binary still loads the older
checkpoint when the printer is left out, so binary, `station.env` and checkpoint go back together, or
the last two alone. To capture it anew: start with `MAME_NATIVE_BAKE=1`, wait for the desktop, click Write/Paint once,
put the pointer at guest 13,13, then `PAUSE`, `SAVEST golden`, `RESUME` on `ctl.sock`. Since the disk box a cold
start first takes in all four disks (about 55 s): wait for that, eject PageMaker with Command-E, open Write/Paint, and copy
the four disks out of the drives with the checkpoint.

**Live since 2026-12-26.** Checked on a clone: MacPaint, all three qualities of MacWrite, a two-page letter, a
full drawing, a print after 20 s of stopped processor. Checked live: a MacPaint and a MacWrite print, and
Restore, which takes the paper away. Rollback: `mac128`, `station.env` and `golden.sta`, each beside the live file
as `*.pre-imagewriter`; put all three back together.

**Now and then a Restore takes 10 s instead of one.** MAME loads no savestate while one of its short timers
is pending, and `LOADST` then answers "state did not load" (1 of 40 tries). The Restore falls back to a
restart of the station, which ends in the same place.

## Keyboard (2026-10-04)

The M0110 keyboard is its own emulated device: an i8021 MCU scans its matrix
and clocks keycodes to the Mac. Measured on a rig of this station's binary
and golden, through a sandbox daemon, typing a new name for the selected
Write/Paint disk (`A+B*C(D)E$!"1+2*3`; a Mac name cannot hold `:`) at 150 ms
a character with Shift and its key back to back, which is how `typeText()`
types: labctl, the on-screen keyboard's character keys, and any capital a
visitor types without holding Shift.

**Shift was lost on every shifted character.** The live binary typed
`a=b8c9d0e41'1=28`. The `ctlsock` module put Shift and the key into the
matrix in one drain pass, and the i8021 scanned the key first. The modifier
lead (`SH_KEY_MOD_LEAD_MS`) holds the key press until Shift has been in the
matrix that long, in emulated time:

| Lead | Shifted characters |
|---|---|
| 0, 1, 2, 5 ms | lost (2 runs each) |
| 10, 20, 50 ms | exact (2 runs each) |
| 20 ms with `MAME_CTL_KEY_EXCL=:ROW` | exact |

The threshold is between 5 and 10 ms, about one i8021 scan period, against 1
to 2 ms on the QL and the Oric. The station ships **20 ms**. The golden is
pixel-identical under the new binary, and the savestate signature is
unchanged (`87d97500`, 2883 entries). Exclusive scan is not set: it changed
nothing.

**The phantom `]` (fixed 2026-12-24).** Now and then a key nobody pressed
arrived, `]` or `}` and once `8`, and the Finder renamed the selected disk with
it. MAME puts an M0120 keypad between the Mac and the keyboard, and the
keypad's own 8021 passes the keyboard's bytes on by polling its clock line. The
two microcontrollers ran in slices coarser than that loop, so the keypad
sometimes lost a bit: the "no key" reply `0x7B` became `0x3D`, a press of `]`,
and a Shift press `0x71` became an `8`. The wire between the keypad and the Mac
was never at fault. `mame-m0120-keyboard-lockstep.patch` runs all processors in
lockstep while a byte is on that wire. From the golden with nobody typing, 51
of 2905 polls were wrong before and none of 1086 after. Live: a typed name
stayed exact for 45 s in the open name field, and the disk opened under its own
name. The golden is unchanged. Rollback:
`assets/macsys1/mame-native/mac128.pre-lockstep-20261224`.

**Fresh media per start (2026-10-05).** The station mounts per-start COPIES of
immutable templates (`MAME_NATIVE_DISK_TEMPLATE`, mode 444, never handed to
MAME): MAME opens its media read-write, and before this a visitor's saved file
landed in the shared asset and outlived Restore. A start copies both `.dc42`
floppies to `stations/macsys1/media/`. Restore stays the in-process `LOADST
golden`, but LOADST restores CPU, RAM and device registers, not media (a
floppy's track data lives in the drive's memory, a hard disk is the file), so
the Restore path pauses MAME, has the launcher's companion `media-hook.sh`
(emitted as an aux file, a Lua hook entering through `-pluginspath`) unload,
re-copy and reload every image, then LOADSTs and resumes. Without the armed
hook a Restore takes the service restart, which copies fresh media at its
start: never a plain LOADST. Mechanism:
`streamhost/stations/mame-native/x11-runtime.sh` and `media-hook.sh`.

**Proof.** Rig: renaming the selected disk to `KHPROOF` and clicking the
desktop committed it to the image (hash changed); Restore 396 ms brought back
Write/Paint, the golden frame pixel-identical, image hashes pristine, and the
disk opened normally afterwards (6 items). Live: the gallery Restore answered
in 601 ms, in-process.

Evidence:
`/data/vms/streamhost/stations/macsys1/evidence/media-reset-2026-10-05/` (rig
frames and live frames). Rollback: `station.env.pre-mediareset-20261005` and
`x11-runtime.sh.pre-mediareset-20261005` in the station dir.

**Live since 2026-10-04.** Through the real SPA keyboard, bare characters (so
the SPA adds a synthetic Shift, the shape that failed): the selected disk's name
became `A+B(D)E$!"1+2=3` exactly, uncommitted, and Restore to golden brought
back Write/Paint. Both floppy images hashed identical before and after
(`evidence/.../floppy-guard/`).

Evidence: `/data/vms/streamhost/stations/macsys1/evidence/shift-lead-2026-10-04/`.
Rollback: `assets/macsys1/mame-native/mac128.pre-shiftlead-20261004` and
`station.env.pre-shiftlead-20261004`.

