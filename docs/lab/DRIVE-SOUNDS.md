# The sound of the drives

In the 3D hall a visitor hears the floppy and hard disk drives of a machine at work. Every sound is cut from a
recording of a real drive. Nothing is synthesised and nothing is pitch shifted; the server sends no audio for it.

## From the emulator to the ear

| Step | Where |
|---|---|
| The emulator says what the drive does | a line `EV DRIVE <ms> <fd0\|fd1\|hd\|hd1> <motor\|step\|seek> <a> <b>` on its control socket, to those who asked for `LAMPS` |
| The station sends it to its viewers | `streamhost/streamhost/src/drives.rs`: `KIND_PARAMS` subtype 6, sent every 50 ms while there is something to tell |
| The page reads it | `spa/src/three/streamClient/drives.ts` |
| The motions become a voice | `spa/src/museum/drives/machine.ts` puts them on the clock of the sound, `voice.ts` picks the recordings |
| The voice gets a place | `hear.ts`: from the drive's lamp in the model, quieter with distance, duller inside a case |

`ms` is the machine's own time. `motor` has `a` 1 or 0. `step` has the half track the head leaves and −1 or 1.
`seek` has the cylinders it goes from and to; a hard disk gives them as 1/1024 of the disk.

These emulators tell motions: VICE (`vicectl_drive_motion`) and 86Box
(`streamhost/86box-patches/0002-drive-motions.patch`). Until their new builds run,
these too are heard by their lamps. Every other machine tells only whether a drive is busy, for its
lamp ([HQ-LIVE-PARTS.md](HQ-LIVE-PARTS.md)). While that lamp is lit the page lets the motor turn and the head move at
irregular intervals. Such a machine sounds like its drive, but the single steps are not the ones the guest made.

The sounds start after the first press or key, as browsers demand. One button in the bar of the
hall silences every sound of the museum: the drives, the machines themselves, the music of the Atari ST and the printers.
The choice stays in the browser (`museumSound.ts`, and `spa/src/three/hush.ts`, which a new source of sound must ask too).

## A kit

`spa/src/museum/drives/kits/<name>.flac` holds all cuts of one drive one after another (mono, 32 kHz), and
`<name>.json` says where each one is, as `[start, length]` in seconds.

| Key | Meaning |
|---|---|
| `source` | the recording, its maker and licence |
| `start`, `loop`, `stop` | the motor starts, turns (without a seam) and stops |
| `step`, `pace` | one step of the head, for each track or one for all; seconds between the steps of a longer way |
| `seek` | whole ways over `tracks` tracks, inwards (`up`) and outwards (`down`) |
| `one` | single short movements, chosen at random |
| `go`, `land` | the arm of a hard disk leaves and arrives |

`DRIVES_OF` in `kits.ts` names the kit of each drive of each station. A machine that is not there is silent, because it
has no moving disk (a phone, an SSD, a cassette machine) or because no recording fits.

To add a drive: find a recording whose licence allows publishing it, cut the pieces, level them so that the
loudest 10 ms of a step is about 0.16 and the motor about 0.012 (RMS), write the `source`, add a row below and name
the kit in `DRIVES_OF`. A video on the web is for comparing only.

## Recordings

| Kit | Drive | Source | Licence |
|---|---|---|---|
| `alps` | Alps DF354H148F, 3.5" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `alps1541` | Commodore 1541, Alps | [github.com/piciji/denise](https://github.com/piciji/denise) | CC BY 4.0 |
| `amiga` | Amiga 500, 3.5" | [github.com/FrodeSolheim/fs-uae](https://github.com/FrodeSolheim/fs-uae) | GPL-2.0 |
| `bbc525` | 5.25" drive of a BBC Micro | [github.com/mattgodbolt/jsbeeb](https://github.com/mattgodbolt/jsbeeb) | GPL-3.0 |
| `bem35` | 3.5" drive | [github.com/stardot/b-em](https://github.com/stardot/b-em) | GPL-2.0 |
| `cpc3` | Amstrad CPC 6128, 3" | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:CPC6128_loading_Turbo_Esprit_from_floppy_disk.flac) | CC BY-SA 4.0 |
| `disk2` | Alps 2124A, Apple Disk II | [github.com/openemulator/libemulation](https://github.com/openemulator/libemulation) | GPL-3.0 |
| `fd55` | Teac FD-55GFR, 5.25" | [github.com/andresdelcampo/RetroDriveSounds](https://github.com/andresdelcampo/RetroDriveSounds) | CC BY 4.0 |
| `hdddosbox` | hard disk | [github.com/dosbox-staging/dosbox-staging](https://github.com/dosbox-staging/dosbox-staging) | GPL-2.0 |
| `ibm525` | 5.25" drive | [github.com/barotto/IBMulator](https://github.com/barotto/IBMulator) | GPL-3.0 |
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
(IBMulator), and on Wikimedia Commons Morn, Darklanlan, TheDragonFire300 and AlepouTheFox. The pieces are cut,
levelled, high-pass filtered and looped. A kit keeps the licence of its recording.

Not used: the sounds of 86Box (no clear licence) and `MaverickUK/HDDSynth_Samples` (nine good hard disks, no licence).
