# besm6 guest

The museum's BESM-6 (Moscow, 1968) with the DISPAK operating system. In the 3D hall the exact model `besm6` still
stands for it, without a screen (see [In the hall](#in-the-hall)).

- Slot / UDP / display: `233` / `54233` / `:233`; container uid base 2949120
- What runs here: Xvfb 1280x960, `glass` (the window) and SIMH's `besm6`, in a systemd-nspawn container without a network
- Input: keys over XTEST; no pointer
- Reset: relaunch from a fresh copy of the system disk; DISPAK is up in about 5 s, the first listing in about 19 s
- Builder: `scripts/build-guests/tiles/besm6.sh`; assets `/data/vms/streamhost/assets/besm6` (68 MB)
- Credentials: none; the jobs and the game use the cipher 419999 of the disk images
- State: open to visitors, `/os/besm6`

## The container's Debian tree is the PERQ's

`BESM6_ROOTFS` points at `assets/perq/rootfs`, which has Xvfb and libSDL2 and spares about 300 MB. nspawn puts a
throwaway overlay over it, so nothing is written there and no owner changes. **Do not remove or replace that tree
without starting this station afterwards.**

## What is emulated

- [besm6/simh](https://github.com/besm6/simh) 9f456069 with `scripts/besm6/patches`, which writes the registers for the lamps.
- DISPAK, the compilers and the game from the disk images of [besm6.github.io](https://github.com/besm6/besm6.github.io).
- `scripts/besm6/glass`: the window. It starts SIMH, feeds jobs to the tape reader, and draws the job or the
  Videoton-340 terminal, the printer's paper, the operator's typewriter and the lamps.
- `scripts/besm6/machine`: SIMH's script and the museum's example jobs.

glass starts the emulator again if DISPAK does not come up in 25 s, so the emulator's pid can change. The daemon therefore
stops glass, and a loop in `nspawn-inner.sh` stops and continues the emulator with it, within a second.

## What it prints

Both papers lie in the 3D hall ([`MACHINE-PRINTERS.md`](../lab/MACHINE-PRINTERS.md)):

- `work/output.txt`, SIMH's `prn0`: the listings, UTF-8, 128 columns, blank lines instead of form feeds. Every one ends
  with a line that has `*АЦПУ-0`. The source `besm6` lays it on the model `acpu128`.
- `work/consul.txt`, written by glass: what DISPAK types at the operator's typewriter, from the moment it is up. The
  source `besm6.consul` lays it on the model `consul254`.

glass deletes both when it starts the emulator again.

## Load

Measured on labhost. The emulator never idles: SIMH's `idle` garbles what is typed at the terminals, so the throttle in
`besm6.ini` sets the cost.

| `set throttle` | emulator at rest, of one core | first listing after the start |
|---|---|---|
| 8M | 50 % | 15.7 s |
| **4M** | 26 % | 18.7 s |
| 2M | 15 % | 23.5 s |

glass takes 2 to 4 %, Xvfb under 1 %. Paused, all are at 0. Memory (RSS): emulator 52 MB, Xvfb 19 MB, glass 10 MB.

## The desk's keys

| Key | Button of the model | What it does |
|---|---|---|
| F5 | `button_generator` | stops the machine's clock and starts it again; the lamps stand still. After a minute it starts by itself |
| F6 | `button_reset` | sets all to zero: the emulator starts again and DISPAK is loaded, in 6 s |
| F7 | `button_request` | the operator's request, an interrupt. The desk's switches hold the command to set the clock, so DISPAK writes date and time on the operator's typewriter |

`glass` stops and kills the emulator's process for the first two. For the third it writes a 1 into the lamps' file, which
the emulator takes (`scripts/besm6/patches`).

## The lamps

The emulator writes its registers into `work/lamps.bin`, 250 times a second. The daemon reads them by `SH_REGISTER_LAMPS` in
`station.env` and sends them to the hall ([HQ-LIVE-PARTS.md](../lab/HQ-LIVE-PARTS.md)).

## What does not work

- The date is wrong in the year: the listing says 09. The cause is not known.
- The machine's own messages are in Russian; only the museum's help is in English.
- DISPAK's clock stands still while the station is paused.

## Rights

The source of the disk images and of the VT-340 font states no licence for them. Neither they nor `glass/font.h`, which is
made from the font, are in this repo; the builder fetches them.

## In the hall

Listed since 26 December 2026. `/posters/besm6/desktop.webp` is the picture of the screen, `machine.webp` that of the whole
machine. The model has no screen of its own yet, so the picture opens on a page.

## Paper guide

`spa/src/museum/manuals/besm6.json`. Every step in it was tried on a copy of the machine on 26 December 2026.
