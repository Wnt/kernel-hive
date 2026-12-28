# pdp7 guest

The museum's DEC PDP-7 with the first Unix (1969) and Space Travel. In the 3D hall the models `pdp7` and `graphic2`
show it (see [In the hall](#in-the-hall)).

- Slot / UDP / display: `232` / `54232` / `:232`; container uid base 2883584
- What runs here: Xvfb 1920x1080, `pdp7-glass` (the window) and SIMH's `pdp7`, in a systemd-nspawn container without a network
- Input: keys over XTEST; no pointer
- Reset: relaunch from a fresh copy of the disk; the prompt stands on the paper in under 7 s
- Builder: `scripts/build-guests/tiles/pdp7.sh`; assets `/data/vms/streamhost/assets/pdp7` (5 MB)
- Credentials: the window logs in as `ken`, password `ken`, both of the pdp7-unix project
- State: open to visitors, `/os/pdp7`

## The container's Debian tree is the CDC 6600's

As for [`pdp1`](pdp1.md): `PDP7_ROOTFS` points at `assets/cdc6600/rootfs`, read-only under a throwaway overlay.
**Do not remove or replace that tree without starting this station afterwards.** It needs `/usr/bin/Xvfb`, libX11,
libutil and libm from it.

## What is emulated

- [Open SIMH](https://github.com/open-simh/simh) 87eb7d5e as a PDP-7 with 8K words, EAE and an RB09 disk.
- [pdp7-unix](https://github.com/DoctorWkt/pdp7-unix) 555eb30: kernel, shell, editor, assembler and games from the scanned
  listings in the archive of the Unix Heritage Society, with some commands written by the project.
- `scripts/pdp7/patches/simh-graphic2.patch`: SIMH knows only the text of the GRAPHIC-2 display. The patch draws the
  display list of a program too, after Bell Labs' memo on the device, and publishes the lines in shared memory.
- `scripts/pdp7/patches/simh-lamps.patch`, on top of it: the registers for the lamps, below.
- `scripts/pdp7/glass`: the window. It starts SIMH, logs in, prints the paper and draws the scope. Both
  are always in the same places: the paper at the left, 840 x 972 with the carriage below it, the scope at the right, 1080 x 1080.
- `scripts/pdp7/machine`: SIMH's script and the disk's layout, with `hello.b`, `make` and `notes` of the museum.

`PDP7_CPS` is the Teletype's speed (30; a Model 33 did 10), `PDP7_KIPS` the thousands of instructions a second in Unix
(1200; the real machine did about 300, an estimate from its 1.75 µs cycle). Space Travel always runs at 300.
`PDP7_ZOOM` is the number of steps of scale taken at the start of the game, without which the Earth is a dot.

When the daemon stops the window, SIMH misses its heartbeat and stops itself.

## The lamps

SIMH writes the registers of its console and indicator panel into `work/lamps.bin`, about 250 times a second; the daemon
reads them by `SH_REGISTER_LAMPS` in `station.env` and sends them to the hall ([HQ-LIVE-PARTS.md](../lab/HQ-LIVE-PARTS.md)).
The order of the words is `LAMP_TABLE` in the patch. 137 of the 179 lamps of `pdp7` have a source, and so have the eight push buttons of `graphic2`. The rest stay dark: the
core's timing (`read_1` to `write_2`), the interrupt channels of a Type 172 that this machine does not have, the binary
mode of reader and punch, and the switches single step, single instruction and repeat.

## Load

Measured on the station on labhost, no browser watching, percent of one core. The window draws 15 pictures a second and
sends the X server only the rectangle that changed; before that it sent the whole paper or the whole tube each time.

| | window | Xvfb | SIMH | daemon | all | before |
|---|---|---|---|---|---|---|
| Unix at the prompt | 0 | 0 | 3 | 0 | 3 | 4 |
| the Teletype prints | 2 | 5 | 3 | 19 | 30 | 92 |
| Space Travel, on the ground | 9 | 3 | 1 | 11 | 24 | 125 |
| Space Travel, in flight | 9 | 6 | 1 | 24 | 41 | 121 |

SIMH does 1 153 000 instructions a second in Unix and 294 000 in Space Travel, before and after.
`PDP7_FPS` in the window's environment changes the 15.

The table was measured with the window of 1440x1080. That of 1920x1080, alone in the sandbox on 27 December 2026: window and SIMH
together 6 at the prompt and 15 in Space Travel, on a host with a load of 9. The daemon's share is not measured again yet.

Memory (RSS): window 16 MB, Xvfb 20 MB, SIMH 9 MB.

## What does not work

- `dttt`, tic-tac-toe on the display, needs a light pen, which is not made.
- There is no sound.
- The kernel folds what the Teletype sends to lower case, so capitals cannot be typed into a file.
- Keys typed while a command prints mix with its output on the paper, as on the real one.

## Rights

The README of pdp7-unix says that the rights to the scanned listings are Micro Focus', and the rest is GPL-3.0.

## In the hall

Listed since 26 December 2026. `/posters/pdp7/desktop.webp` is the picture of the screen, `machine.webp` that of the whole
machine.

One stream feeds two things there: `spa/src/museum/hall/surfaces.ts` says which part of the picture lies on the `paper` of
the Teletype (model `pdp7`) and which on the `screen` of the GRAPHIC-2 (model `graphic2`). A picture that is not 16:9
fills the tube alone, as before, so the page and the station can be released in either order.

A visitor sits at the Teletype. When a program takes the scope, or Tab sends the keyboard there, the window sets `scope`
in the shared memory; it goes out with the lamps (bit 8 of the word that holds the eight push buttons) and the eye moves to the tube.
Above it are four bits, `strikes`, in which the window counts what the Teletype prints: the hall plays a stroke for each
([PRINTER-SOUNDS.md](../lab/PRINTER-SOUNDS.md)).
In Unix's own hands the lamps of the push buttons are dark.

## Paper guide

`spa/src/museum/manuals/pdp7.json`. Every step in it was tried on a copy of the machine on 26 December 2026.
In Space Travel, R starts anew only after a crash.
