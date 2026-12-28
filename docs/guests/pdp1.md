# pdp1 guest

The museum's DEC PDP-1: the processor of the PiDP-1 project and four paper tapes, seen on the round tube of
the Type 30 display. In the 3D hall the exact model `pdp1` stands for it (see [In the hall](#in-the-hall)).

- Slot / UDP / display: `231` / `54231` / `:231`; container uid base 2818048
- What runs here: Xvfb 1920x1088 and `pdp1view`, in a systemd-nspawn container without a network
- Input: keys, and an absolute pointer (the light pen) over XTEST
- Reset: relaunch, under a second to the window
- Builder: `scripts/build-guests/tiles/pdp1.sh`; assets `/data/vms/streamhost/assets/pdp1` (0.5 MB)
- Credentials: none
- State: open to visitors, `/os/pdp1`

## The container's Debian tree is the CDC 6600's

`PDP1_ROOTFS` points at `assets/cdc6600/rootfs`, which spares 363 MB of disk. nspawn puts a throwaway
overlay over it, so nothing is written there and no owner changes. The tree's files belong to the CDC 6600's block
of uids; this container has a block of its own, so to it they are nobody's and it reads what all may read. That is
enough for Xvfb and the libraries (libX11, libXext, libfreetype, libpng16).

**Do not remove or replace that tree without starting this station afterwards.** `pdp1` needs from it
`/usr/bin/Xvfb` and those libraries.

## What is emulated

[PiDP-1](https://github.com/obsolescence/pidp1) (Angelo Papenhoff's processor, MIT licence), commit 47fec76c. The
project's own set-up is several processes with network ports, OpenGL and a front panel. Here
`scripts/pdp1/src/pdp1view.c` is all of that in one process and one X11 window: tube and typewriter.
`pdp1-type30.patch` gives the machine a plain Type 30 display, 50 µs a dot, where upstream assumes the character
generator Type 33 (Snowflake stops at it).

The window is 1920x1088. Its left square of 1088 is the glass one sees in the hood, 251 mm, of which the raster of
1024x1024 dots takes 235; the other 832 pixels are the paper of the console typewriter, the line typed last at its foot.
One dot is one pixel. Colours and decay are those of the project's p7sim; the brightness is the museum's choice.

## Keys

| key | what happens |
|---|---|
| `1` `2` `3` `4`, or F1 to F4 | Spacewar!, Minskytron, Snowflake, Expensive Typewriter (there only F1 to F4) |
| A D W S, Q | the Needle turns, thrusts, fires; hyperspace |
| J L I K or arrows, U | the Wedge |
| space | Minskytron: new switches. Snowflake: sense switch 2 |
| C | in the 3D hall: to the operator's console, and back |
| Esc | back from the console |
| F5 to F12 | two of them are the number of a switch, see below |

Nothing of this is written on the glass (since 28 December 2026): the paper guide says it, and a phone has F1 to F4
with the names of the tapes on the second page of its keyboard.

In Expensive Typewriter: `w` Enter writes the text, `a` Enter adds lines until Enter and Backspace, `2l` one line,
`2d` deletes it, `2c` changes it, `k` clears all.
What a visitor types while the machine writes waits until it is done.
Commands are typed in red, text in black. A letter that is no command gets a red `X` from the program itself (`742772`, upper
case x, in `et_eng.mac`), and a line that is wrong gets a `?`: `good` without `a` Enter first comes out as `gXoXoXd`, or
`gooXXXd` when typed fast. That is how the program answers, not a fault of the station.

A tape is read at full speed, in 0.2 to 0.7 s; the lever READ IN on the console reads it at the real 400 characters a second.
The tape `minskytron.rim` is the one of the submodule blincolnlights; the one in PiDP-1's `tapes/` has no program
at its start address.

## The console

It is not drawn on any screen: it is the one of the model in the 3D hall. The key C sets the lamp word `console`, for which
the hall takes the visitor there (`WINDOWS` in `spa/src/museum/hall/surfaces.ts`), and Expensive Typewriter sets `typewriter`, for
which it shows the paper. A click on a switch of the model arrives as two of the keys F5 to F12, the digits of the switch's
number to the base of 8, from 0 (EXTEND) to 49 (READ IN): `onswitch` in `pdp1view.c` and `spa/src/museum/buttonKeys.ts` have the
same order. How the switches stand goes back as `lever_...`, so the model also shows those that a tape or the space bar
sets. A lever of the ledge is held for five pictures, 1/6 s. Not on the model: POWER, READER, TAPE FEED.

A visitor of the 2D page has no console; all four programs run without it.

## The lamps

`pdp1view` writes what its console and in-out panel show into `work/lamps.bin`, 250 samples a second of the machine's
time; the daemon reads them by `SH_REGISTER_LAMPS` in `station.env` and sends them to the hall
([HQ-LIVE-PARTS.md](../lab/HQ-LIVE-PARTS.md)). All 168 lamps of the model have a source; which flip-flop lights which
is that of the project's own `panel1.c`. `pdp1view -lamps` prints the line. The lamps stand still while a tape is read.
`strikes` is no lamp: it counts what the typewriter prints, and the hall plays a stroke for each
([PRINTER-SOUNDS.md](../lab/PRINTER-SOUNDS.md)).

## Load

Measured on labhost at 30 frames a second, the machine's own time at 1.000 of real time in all four:

| | pdp1view, of one core | Xvfb |
|---|---|---|
| Spacewar! | 6 % | 1 % |
| Minskytron | 21 % | 3 % |
| Snowflake | 14 % | 2 % |
| Expensive Typewriter | 11 % | |

On the station the video costs more than the machine: with Spacewar! Xvfb takes 15 % and the daemon 20 % of a core.

`PDP1_STATS=1` in the container's environment writes speed and load to `work/pdp1view.log` every five seconds.

## In the hall

Listed since 26 December 2026. `/posters/pdp1/desktop.webp` is the picture of the screen, `machine.webp` that of the whole
machine.

## Paper guide

`spa/src/museum/manuals/pdp1.json`. Every step in it was tried on a copy of the machine on 28 December 2026.
