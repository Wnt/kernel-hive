# The sound of the drives

In the 3D hall a visitor hears the floppy, hard disk and CD drives of a machine at work. Every sound is cut from a
recording of a real drive; nothing is synthesised, and the server sends no audio for it. Six drives are heard as they
were recorded. For the others no free recording exists: each is derived from a recorded relative, with its own speeds,
frame and case ([Every machine its own sound](#every-machine-its-own-sound)).

## From the emulator to the ear

| Step | Where |
|---|---|
| The emulator says what the drive does | a line `EV DRIVE <ms> <fd0\|fd1\|hd\|hd1> <motor\|step\|seek> <a> <b>` on its control socket, to those who asked for `LAMPS` |
| The station sends it to its viewers | `streamhost/streamhost/src/drives.rs`: `KIND_PARAMS` subtype 6, sent every 50 ms while there is something to tell |
| The page reads it | `spa/src/three/streamClient/drives.ts` |
| The motions become a voice | `spa/src/museum/drives/machine.ts` puts them on the clock of the sound, `voice.ts` plays the recordings as `machines.ts` says for this machine |
| The voice gets a place | `hear.ts`: from the drive's lamp in the model, quieter with distance, duller inside a case |

`ms` is the machine's own time. `motor` has `a` 1 or 0. `step` has the half track the head leaves and −1 or 1.
`seek` has the cylinders it goes from and to; a hard disk gives them as 1/1024 of the disk.

These emulators tell motions: VICE (`vicectl_drive_motion`) and 86Box
(`streamhost/86box-patches/0002-drive-motions.patch`). Until their new builds run,
these too are heard by their lamps. Every other machine tells only whether a drive is busy, for its
lamp ([HQ-LIVE-PARTS.md](HQ-LIVE-PARTS.md)). While that lamp is lit the page lets the motor turn and the head move at
irregular intervals. Such a machine sounds like its drive, but the single steps are not the ones the guest made.

The sounds start after the first press or key, as browsers demand. One button in the bar of the
hall silences every sound of the museum: the drives, the machines themselves, the music of the Atari ST and the printers ([PRINTER-SOUNDS.md](PRINTER-SOUNDS.md)).
The choice stays in the browser (`museumSound.ts`, and `spa/src/three/hush.ts`, which a new source of sound must ask too).

## A kit

`spa/src/museum/drives/kits/<name>.flac` holds all cuts of one drive one after another (mono, 32 kHz), and
`<name>.json` says where each one is, as `[start, length]` in seconds.

| Key | Meaning |
|---|---|
| `source` | the recording, its maker and licence |
| `rpm` | how fast the recorded hard disk turned |
| `start`, `loop`, `stop` | the motor starts, turns (without a seam) and stops |
| `step`, `pace` | one step of the head, for each track or one for all; seconds between the steps of a longer way |
| `seek` | whole ways over `tracks` tracks, inwards (`up`) and outwards (`down`) |
| `one` | single short movements, chosen at random |
| `open`, `close` | the tray of a CD drive, heard when the guest moves it |
| `go`, `land` | the arm of a hard disk leaves and arrives |

`machines.ts` names the kit of each drive of each type of machine, and its stations. A machine that is not there is silent, because it
has no moving disk (a phone, an SSD, a cassette machine) or because no recording fits.

To add a drive: find a recording whose licence allows publishing it, cut the pieces, level them so that the
loudest 10 ms of a step is about 0.16 and the motor about 0.012 (RMS), write the `source`, add a row below and name
the kit in `machines.ts`; a test fails when a kit is left over or two machines sound the same. A video on the web is for comparing only.

## Every machine its own sound

`machines.ts` gives each type of machine its drives. What a derived drive changes in the recording of its relative:

| Key | What it does | Where the number comes from |
|---|---|---|
| `rpm` | the hum of a hard disk runs faster or slower than recorded | the drive's data where the drive is known, else usual for its year |
| `turn` | how fast a disc turns beside that of the recorded CD drive | an estimate, in the order of the years |
| `seek` | when the arm lands, for the next track and on average | as above |
| `step` | milliseconds between the steps of a diskette drive's head | as above |
| `head` | the pitch of the head: a slow, heavy arm lower, a light one higher | an estimate, in the order of the seek times |
| `body` | the frame of the drive rings at this frequency, Hz | an estimate, spread so that relatives can be told apart |
| `level` | brings unequal recordings nearer to each other | measured |

The `box` of a machine is its case: `ring` is where its panels ring, 60 divided by the area of the largest panel of the
model in square metres, `lid` what the case swallows, `level` how much it dampens. The areas are the models' own; that the
panels ring there, and `lid` and `level`, are estimates.

**Genuine** below is a recording of that very kind of drive, changed only by the case and the level. **Derived** is a
relative. A drive named by a make and model is the one in the model of the machine or in its papers; a drive named only
by its kind or year is an estimate, and so are its numbers.

| Machine | Drive | What it is | Kit | Sound | Speeds | Head, body |
|---|---|---|---|---|---|---|
| Commodore 1541 | fd0 | Newtronics mechanism | `newtronics` | genuine | as recorded | as recorded |
| Commodore 1541 with the VIC-20 | fd0 | a worn 1541 | `newtronicsold` | genuine | as recorded | as recorded |
| Commodore 1571 | fd0 | double-sided, heard from an Alps 1541 | `alps1541` | derived | 12 ms a step | 1, 1810 |
| Commodore 1551 | fd0 | the 1541 mechanism | `newtronicsold` | derived | as recorded | 1, 1810 |
| Commodore 8050 | fd0 | Micropolis, 100 tracks an inch | `bem525` | derived | 5 ms a step | 1.22, 2600 |
| Commodore 8050 | fd1 | Micropolis, 100 tracks an inch | `bem525` | derived | 5 ms a step | 1.16, 2990 |
| Commodore 8250 | fd0 | 100 tracks an inch | `ju475` | derived | 5 ms a step | 0.82, 300 |
| Commodore 8250 | fd1 | 100 tracks an inch | `ju475` | derived | 5 ms a step | 0.78, 340 |
| Commodore 2040 | fd0 | Shugart SA390 | `sa400` | derived | 30 ms a step | 0.82, 300 |
| Commodore 2040 | fd1 | Shugart SA390 | `sa400` | derived | 30 ms a step | 0.78, 340 |
| Amiga 1000 | fd0 | 880 KB drive | `amiga` | derived | 3 ms a step | 1, 300 |
| Amiga 1000 | fd1 | A1010 | `amiga` | derived | 3 ms a step | 0.95, 340 |
| Amiga 500 | fd0 | 880 KB drive | `amiga` | genuine | 3 ms a step | as recorded |
| Amiga 500 | fd1 | A1010 | `eib35` | derived | 3 ms a step | 0.82, 300 |
| Amiga 3000 | fd0 | Chinon FB-354 | `fdddosbox` | derived | 3 ms a step | 1, 1810 |
| Amiga 3000 | hd | Quantum ProDrive | `ps55` | derived | 3662 rpm, seeks 5 to 19 ms | 0.99, 3800 |
| Amiga 4000 | fd0 | high density drive | `mitsumid359` | derived | 3 ms a step | 0.82, 300 |
| Amiga 4000 | hd | IDE disk of 1993 | `hdddosbox` | derived | 4500 rpm, seeks 4 to 12 ms | 0.94, 490 |
| Apple Disk II | fd0 | Alps 2124A | `disk2` | genuine | as recorded | as recorded |
| Apple Disk II | fd1 | Alps 2124A | `disk2` | derived | as recorded | 0.95 |
| Apple 3.5 Drive | fd0 | Sony 800 KB | `ju256` | derived | 6 ms a step | 0.82, 300 |
| Atari 1050 | fd0 | Tandon or World Storage mechanism | `fd55` | derived | 20 ms a step | 1.22, 880 |
| Atari ST | fd0 | 720 KB drive | `format35` | derived | 3 ms a step | 0.82, 300 |
| BBC Micro | fd0 | a drive of a BBC Micro | `bbc525` | genuine | as recorded | as recorded |
| Acorn ARM Evaluation System | fd0 | a drive of a BBC Micro | `bem525` | derived | 6 ms a step | 0.82, 300 |
| Acorn Archimedes | fd0 | the 3.5 inch drive of an Acorn | `bem35` | derived | as recorded | 1, 2600 |
| Acorn Archimedes | hd | ST-506 disk | `ps1` | derived | 3600 rpm, seeks 8 to 28 ms | 1.11, 1720 |
| Amstrad CPC 6128 | fd0 | 3 inch drive of a CPC 6128 | `cpc3` | genuine | as recorded | as recorded |
| Philips NMS 8250 | fd0 | 720 KB drive | `ju256` | derived | 3 ms a step | 1, 2600 |
| Spectravideo SVI-738 | fd0 | 360 KB drive | `eib35` | derived | 12 ms a step | 1.22, 880 |
| Panasonic FS-A1GT | fd0 | Panasonic drive | `ju256` | derived | 6 ms a step | 1.22, 880 |
| SAM Coupe | fd0 | Citizen slim drive | `format35` | derived | 6 ms a step | 1.22, 2600 |
| SAM Coupe | fd1 | Citizen slim drive | `format35` | derived | 6 ms a step | 1.16, 2990 |
| FM TOWNS | fd0 | 1.2 MB drive | `teacfd235a` | derived | 3 ms a step | 1, 1810 |
| FM TOWNS | fd1 | 1.2 MB drive | `teacfd235a` | derived | 3 ms a step | 0.95, 2080 |
| FM TOWNS | cd | single speed drive | `cdrom` | derived | turns 0.75 times as fast | 0.82, 300 |
| Kaypro II | fd0 | Tandon TM100-1 | `fd55` | derived | 6 ms a step | 0.82, 300 |
| Kaypro II | fd1 | Tandon TM100-1 | `fd55` | derived | 6 ms a step | 0.78, 340 |
| TRS-80 Model III | fd0 | Tandon, 40 tracks | `sa400` | derived | 6 ms a step | 1.22, 2600 |
| TRS-80 Model III | fd1 | Tandon, 40 tracks | `sa400` | derived | 6 ms a step | 1.16, 2990 |
| IBM PC XT | fd0 | 5.25 inch drive of an IBM PC | `ibm525` | derived | as recorded | 1, 2600 |
| IBM PC XT | hd | Seagate ST-412 | `ps1` | derived | 3600 rpm, seeks 17 to 85 ms | 0.7, 350 |
| Compaq Deskpro 386 | fd0 | 1.2 MB drive | `ju475` | derived | 3 ms a step | 1.22, 2600 |
| Compaq Deskpro 386 | hd | 40 MB disk of 1987 | `ps55` | derived | 3600 rpm, seeks 8 to 29 ms | 0.7, 350 |
| IBM PS/2 Model 80 | fd0 | 1.44 MB drive | `alps` | derived | as recorded | 1.22, 2600 |
| IBM PS/2 Model 80 | hd | 70 MB ESDI disk | `ps1` | derived | 3600 rpm, seeks 8 to 30 ms | 0.88, 3800 |
| IBM PS/2 Model 77 | fd0 | 2.88 MB drive | `ps1fd35` | derived | as recorded | 0.82, 300 |
| IBM PS/2 Model 77 | hd | IBM 0661 | `hdddosbox` | derived | 4316 rpm, seeks 2.5 to 13 ms | 0.85, 2700 |
| IBM PS/ValuePoint | fd0 | 1.44 MB drive | `teacfd235c` | derived | 3 ms a step | 0.82, 300 |
| IBM PS/ValuePoint | fd1 | 1.2 MB drive | `fd55` | derived | 3 ms a step | 1, 2600 |
| IBM PS/ValuePoint | hd | IDE disk of 1993 | `ps55` | derived | 3600 rpm, seeks 4 to 15 ms | 1.4, 1150 |
| Compaq Deskpro 2000 | fd0 | 1.44 MB drive | `mitsumid359` | derived | 3 ms a step | 1.22, 2600 |
| Compaq Deskpro 2000 | hd | WD Caviar 23200 | `wd102aa` | derived | 5400 rpm, seeks 2 to 11 ms | 0.83, 3800 |
| Gateway 2000 | fd0 | 1.44 MB drive | `samsungsfd321` | derived | 3 ms a step | 1.22, 2600 |
| Gateway 2000 | hd | IDE disk of 1995 | `hdddosbox` | derived | 4500 rpm, seeks 3 to 11 ms | 1.15, 3800 |
| Gateway 2000 | cd | drive of 1995 | `cdrom` | derived | turns 0.95 times as fast | 0.89, 2030 |
| BeBox | fd0 | 1.44 MB drive | `eib35` | derived | 3 ms a step | 1, 2600 |
| BeBox | hd | Quantum Fireball | `wd102aa` | derived | 5400 rpm, seeks 3 to 12 ms | 0.7, 350 |
| BeBox | cd | drive of 1995 | `cdrom` | derived | turns 1 times as fast | 0.9, 490 |
| Hitachi Flora Prius 330J | fd0 | 1.44 MB drive | `mitsumid359` | derived | 3 ms a step | 1.15, 2600 |
| Hitachi Flora Prius 330J | hd | IDE disk of 1998 | `wd102aa` | derived | 5400 rpm, seeks 2 to 11 ms | 0.9, 2050 |
| Hitachi Flora Prius 330J | cd | drive of 1998 | `cdrom` | derived | turns 1.25 times as fast | 1.05, 1340 |
| IBM PC 300PL | fd0 | 1.44 MB drive | `alps` | derived | as recorded | 0.82, 300 |
| IBM PC 300PL | hd | IBM Deskstar DPTA-373420 | `deskstar` | derived | 7200 rpm, seeks 2.2 to 9 ms | 0.7, 350 |
| IBM PC 300PL | cd | drive of 1999 | `cdrom` | derived | turns 1.3 times as fast | 1.08, 1340 |
| Dell Dimension XPS T500 | fd0 | 1.44 MB drive | `necfd1231a` | derived | 3 ms a step | 1.22, 2600 |
| Dell Dimension XPS T500 | hd | IDE disk of 1999 | `toshibahdwr` | derived | 7200 rpm, seeks 2 to 9 ms | 0.75, 910 |
| Dell Dimension XPS T500 | cd | drive of 1999 | `cdrom` | derived | turns 1.38 times as fast | 1.15, 420 |
| Compaq Presario 5000 | fd0 | 1.44 MB drive | `samsungsfd321` | derived | 3 ms a step | 0.82, 300 |
| Compaq Presario 5000 | hd | IDE disk of 2000 | `wd102aa` | derived | 5400 rpm, seeks 2 to 9.5 ms | 1.18, 2090 |
| Compaq Presario 5000 | cd | DVD drive | `cdrom` | derived | turns 1.32 times as fast | 1.1, 330 |
| Compaq Deskpro EN | fd0 | 1.44 MB drive | `necfd1231b` | derived | 3 ms a step | 1, 1270 |
| Compaq Deskpro EN | hd | Seagate Barracuda ATA III | `deskstar` | derived | 7200 rpm, seeks 1.2 to 8.9 ms | 0.94, 490 |
| Compaq Deskpro EN | cd | drive of 2000 | `cdrom` | derived | turns 1.35 times as fast | 1.11, 750 |
| Silicon Graphics 540 | fd0 | 1.44 MB drive | `necfd1231b` | derived | 3 ms a step | 1, 1270 |
| Silicon Graphics 540 | hd | SCSI disk of 2000 | `deskstar` | derived | 7200 rpm, seeks 1.2 to 8.9 ms | 0.9, 620 |
| Silicon Graphics 540 | cd | drive of 2000 | `cdrom` | derived | turns 1.35 times as fast | 1.11, 750 |
| Dell Dimension 8100 | fd0 | 1.44 MB drive | `necfd1231c` | derived | 3 ms a step | 1, 1810 |
| Dell Dimension 8100 | hd | IDE disk of 2001 | `toshibahdwr` | derived | 7200 rpm, seeks 1.5 to 9 ms | 0.7, 350 |
| Dell Dimension 8100 | cd | drive of 2001 | `cdrom` | derived | turns 1.45 times as fast | 1.22, 1230 |
| HP Compaq dc5800 | hd | SATA disk of 2008 | `toshibahdwr` | derived | 7200 rpm, seeks 1 to 8.5 ms | 0.8, 2360 |
| HP Compaq dc5800 | cd | DVD drive | `cdrom` | derived | turns 1.42 times as fast | 1.2, 540 |
| Siemens SIMATIC Microbox PC | hd | 2.5 inch disk | `wd102aa` | derived | 5400 rpm, seeks 2 to 12 ms | 0.76, 1150 |
| Compaq ProLiant DL380 | fd0 | 1.44 MB drive | `teacfd235c` | derived | 3 ms a step | 1.22, 2600 |
| Compaq ProLiant DL380 | hd | SCSI disk | `toshibahdwr` | derived | 10000 rpm, seeks 0.6 to 5.2 ms | 1.22, 3800 |
| Compaq ProLiant DL380 | cd | slim drive | `cdrom` | derived | turns 1.12 times as fast | 0.94, 630 |
| IBM RS/6000 40P | fd0 | 1.44 MB drive | `necfd1231a` | derived | 3 ms a step | 0.82, 300 |
| IBM RS/6000 40P | hd | SCSI disk | `wd102aa` | derived | 5400 rpm, seeks 2 to 10 ms | 0.99, 2820 |
| IBM RS/6000 40P | cd | Toshiba XM-4101B | `cdrom` | derived | turns 0.82 times as fast | 0.85, 1580 |
| Macintosh Quadra 800 | hd | SCSI disk of 1993 | `hdddosbox` | derived | 4500 rpm, seeks 3 to 12 ms | 1.04, 1370 |
| Macintosh Quadra 800 | cd | double speed drive with a caddy | `cdrom` | derived | turns 0.85 times as fast | 0.86, 380 |
| Power Macintosh G3 All-in-One | hd | Quantum Fireball SE | `wd102aa` | derived | 5400 rpm, seeks 2 to 9.5 ms | 1.4, 1550 |
| Power Macintosh G3 All-in-One | cd | drive of 1998 | `cdrom` | derived | turns 1.18 times as fast | 0.99, 810 |
| Power Mac G4 | hd | IDE disk of 2000 | `deskstar` | derived | 7200 rpm, seeks 2 to 9 ms | 0.77, 970 |
| Power Mac G4 | cd | DVD drive | `cdrom` | derived | turns 1.24 times as fast | 1.03, 1040 |
| Power Mac G4 Cube | hd | IDE disk of 2000 | `wd102aa` | derived | 5400 rpm, seeks 2 to 9.5 ms | 1.28, 470 |
| Power Mac G4 Cube | cd | slot drive | `cdrom` | derived | turns 1.15 times as fast | 0.96, 1450 |
| Power Mac G5 | hd | SATA disk of 2005 | `toshibahdwr` | derived | 7200 rpm, seeks 1 to 8.5 ms | 0.86, 440 |
| Power Mac G5 | cd | DVD writer | `cdrom` | derived | turns 1.4 times as fast | 1.17, 960 |
| Xserve | hd | SATA disk of 2007 | `toshibahdwr` | derived | 7200 rpm, seeks 1 to 8.5 ms | 1.06, 560 |
| Xserve | cd | slim drive | `cdrom` | derived | turns 1.16 times as fast | 0.97, 350 |
| NeXTstation | hd | Seagate ST1480N | `hdddosbox` | derived | 4412 rpm, seeks 2.5 to 14 ms | 0.7, 350 |
| Sony NEWS | fd0 | Sony drive | `ps1fd35` | derived | 3 ms a step | 1.22, 2600 |
| Sony NEWS | hd | Seagate ST1480N | `hdddosbox` | derived | 4412 rpm, seeks 2.5 to 14 ms | 0.77, 970 |
| SGI Indy | hd | SCSI disk of 1993 | `wd102aa` | derived | 5400 rpm, seeks 2 to 10.5 ms | 0.91, 860 |
| SGI Indigo2 | hd | SCSI disk of 1993 | `hdddosbox` | derived | 5400 rpm, seeks 2.5 to 11 ms | 1.1, 2050 |
| SGI O2 | hd | SCSI disk of 1996 | `deskstar` | derived | 7200 rpm, seeks 1 to 9 ms | 0.85, 2700 |
| SGI O2 | cd | drive of 1996 | `cdrom` | derived | turns 1.02 times as fast | 0.91, 1130 |
| SGI Octane | hd | SCSI disk of 1997 | `deskstar` | derived | 7200 rpm, seeks 1 to 8.5 ms | 1.04, 1370 |
| SGI Fuel | hd | SCSI disk of 2002 | `toshibahdwr` | derived | 10000 rpm, seeks 0.6 to 5 ms | 1.31, 720 |
| SGI Fuel | cd | DVD drive | `cdrom` | derived | turns 1.28 times as fast | 1.06, 580 |
| SPARCstation 5 | hd | SCSI disk of 1994 | `wd102aa` | derived | 5400 rpm, seeks 2 to 10 ms | 1.08, 640 |
| SPARCstation 5 | cd | Toshiba XM-4101B | `cdrom` | derived | turns 0.8 times as fast | 0.83, 690 |
| Sun Ultra 20 | hd | SATA disk of 2005 | `toshibahdwr` | derived | 7200 rpm, seeks 1 to 8.5 ms | 0.92, 1150 |
| Sun Ultra 20 | cd | DVD writer | `cdrom` | derived | turns 1.41 times as fast | 1.18, 2200 |
| Sun Ultra 45 | hd | SATA disk of 2006 | `toshibahdwr` | derived | 7200 rpm, seeks 1 to 8.5 ms | 0.99, 2990 |
| Sun Ultra 45 | cd | slot drive | `cdrom` | derived | turns 1.36 times as fast | 1.13, 1720 |
| Sun Ultra 80 | hd | SCSI disk of 1999 | `toshibahdwr` | derived | 10000 rpm, seeks 0.6 to 5.5 ms | 1.14, 1460 |
| Sun Blade 1000 | hd | 18 GB Fibre Channel disk | `deskstar` | derived | 10000 rpm, seeks 0.6 to 5.5 ms | 1.15, 3800 |
| Sun Blade 1000 | cd | DVD drive | `cdrom` | derived | turns 1.22 times as fast | 1.02, 450 |
| Sun Fire V120 | hd | Seagate ST336607LC | `deskstar` | derived | 10000 rpm, seeks 0.4 to 4.7 ms | 1.4, 1920 |
| Sun Fire V120 | cd | slim drive | `cdrom` | derived | turns 1.1 times as fast | 0.93, 2600 |
| HP B160L | hd | SCSI disk of 1996 | `hdddosbox` | derived | 5400 rpm, seeks 2 to 10 ms | 1.27, 690 |
| HP B160L | cd | drive of 1996 | `cdrom` | derived | turns 0.92 times as fast | 0.87, 880 |
| HP workstation c3700 | hd | IBM Ultrastar | `deskstar` | derived | 10000 rpm, seeks 0.6 to 4.9 ms | 1.27, 690 |
| HP workstation c3700 | cd | DVD drive | `cdrom` | derived | turns 1.25 times as fast | 1.05, 2390 |
| HP Workstation zx6000 | hd | 73 GB SCSI disk | `toshibahdwr` | derived | 15000 rpm, seeks 0.4 to 3.8 ms | 1.35, 2350 |
| HP Workstation zx6000 | cd | slim drive | `cdrom` | derived | turns 1.12 times as fast | 0.95, 760 |
| AlphaServer GS320 | hd | SCSI disk of 1998 | `hdddosbox` | derived | 7200 rpm, seeks 1 to 8 ms | 1.4, 1920 |
| AlphaServer GS320 | cd | drive of 1999 | `cdrom` | derived | turns 1.2 times as fast | 1, 1870 |
| AlphaServer ES40 | hd | SCSI disk of 1998 | `hdddosbox` | derived | 7200 rpm, seeks 1 to 8 ms | 1.4, 1920 |
| AlphaServer ES40 | cd | drive of 1999 | `cdrom` | derived | turns 1.2 times as fast | 1, 1870 |
| IBM System p5 550Q | hd | SCSI disk of 2005 | `toshibahdwr` | derived | 10000 rpm, seeks 0.4 to 4.7 ms | 1.4, 1860 |
| Apollo workstation | hd | ESDI disk | `ps1` | derived | 3600 rpm, seeks 5 to 18 ms | 1.4, 780 |

## Recordings

| Kit | Drive | Source | Licence |
|---|---|---|---|
| `alps1541` | Commodore 1541, Alps | [github.com/piciji/denise](https://github.com/piciji/denise) | CC BY 4.0 |
| `alps` | Alps DF354H148F, 3.5" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `amiga` | Amiga 500, 3.5" | [github.com/FrodeSolheim/fs-uae](https://github.com/FrodeSolheim/fs-uae) | GPL-2.0 |
| `bbc525` | 5.25" drive of a BBC Micro | [github.com/mattgodbolt/jsbeeb](https://github.com/mattgodbolt/jsbeeb) | GPL-3.0 |
| `bem35` | 3.5" drive | [github.com/stardot/b-em](https://github.com/stardot/b-em) | GPL-2.0 |
| `bem525` | 5.25" drive | [github.com/stardot/b-em](https://github.com/stardot/b-em) | GPL-2.0 |
| `cdrom` | CD-ROM drive | [github.com/barotto/IBMulator](https://github.com/barotto/IBMulator) | GPL-3.0 |
| `cpc3` | Amstrad CPC 6128, 3" | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:CPC6128_loading_Turbo_Esprit_from_floppy_disk.flac) | CC BY-SA 4.0 |
| `deskstar` | IBM Deskstar, a defective one | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:Sound_of_defective_IBM_Deskstar.ogg) | CC BY-SA 3.0 |
| `disk2` | Alps 2124A, Apple Disk II | [github.com/openemulator/libemulation](https://github.com/openemulator/libemulation) | GPL-3.0 |
| `eib35` | 3.5" drive | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:Floppy.ogg) | CC BY-SA 4.0 |
| `fd55` | Teac FD-55GFR, 5.25" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `fdddosbox` | diskette drive | [github.com/dosbox-staging/dosbox-staging](https://github.com/dosbox-staging/dosbox-staging) | GPL-2.0 |
| `format35` | 3.5" drive that formats | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:Floppy_drive_sounds.ogg) | CC0 |
| `hdddosbox` | hard disk | [github.com/dosbox-staging/dosbox-staging](https://github.com/dosbox-staging/dosbox-staging) | GPL-2.0 |
| `ibm525` | 5.25" drive | [github.com/barotto/IBMulator](https://github.com/barotto/IBMulator) | GPL-3.0 |
| `ju256` | Panasonic JU-256, 3.5" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `ju475` | Panasonic JU-475-5, 5.25" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `mitsumid359` | Mitsumi D359M3D, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `necfd1231a` | NEC FD1231H of 2000, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `necfd1231b` | NEC FD1231H of 2005, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `necfd1231c` | NEC FD1231H of 2007, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `newtronics` | Commodore 1541, Newtronics | [github.com/piciji/denise](https://github.com/piciji/denise) | CC BY 4.0 |
| `newtronicsold` | Commodore 1541, worn disk | [github.com/piciji/denise](https://github.com/piciji/denise) | CC BY 4.0 |
| `ps1` | hard disk of an IBM PS/1 | [github.com/barotto/IBMulator](https://github.com/barotto/IBMulator) | GPL-3.0 |
| `ps1fd35` | IBM PS/1, 3.5" | [github.com/barotto/IBMulator](https://github.com/barotto/IBMulator) | GPL-3.0 |
| `ps55` | hard disk and fan of an IBM PS/55 | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:IBM_PS55_5551_boot_sound.ogg) | CC BY 4.0 |
| `sa400` | Shugart SA400, 5.25" | [github.com/openemulator/libemulation](https://github.com/openemulator/libemulation) | GPL-3.0 |
| `samsungsfd321` | Samsung SFD-321B, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `teacfd235a` | Teac FD-235HF-A291, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `teacfd235c` | Teac FD-235HF-C291, 3.5" | [shiru.untergrund.net/files/flopster.zip](http://shiru.untergrund.net/files/flopster.zip) | CC BY |
| `toshibahdwr` | Toshiba HDWR480 | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:TOSHIBA_HDWR480_spinup_and_spindown_sounds.wav) | CC BY 4.0 |
| `wd102aa` | WD Caviar WD102AA | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:WD102AA_Scratched_area_read_retries.ogg) | CC0 |

The makers: Trackers-World.NET (Denise), Andrés del Campo (RetroDriveSounds), Shiru (Flopster), Marco Bortolin
(IBMulator), and on Wikimedia Commons Morn, Darklanlan, TheDragonFire300, AlepouTheFox, Malenki and Eib. The pieces are cut,
levelled, high-pass filtered and looped. A kit keeps the licence of its recording
([NOTICE.md](../../spa/src/museum/drives/kits/NOTICE.md), beside the sounds). A new kit gets a row there too.

Not used: the sounds of 86Box (no clear licence) and `MaverickUK/HDDSynth_Samples` (nine good hard disks, no licence).
