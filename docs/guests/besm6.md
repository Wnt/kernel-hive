# besm6 guest

The museum's BESM-6 (Moscow, 1968) with the DISPAK operating system. The visitor sits at a user terminal, a Videoton-340:
the picture is the glass of its tube and nothing else.

- Slot / UDP / display: `233` / `54233` / `:233`; container uid base 2949120
- What runs here: Xvfb 1280x960, `glass` (the terminal) and SIMH's `besm6`, in a systemd-nspawn container without a network
- Input: keys over XTEST; no pointer
- Reset: relaunch from fresh copies of the system disk and the KRAB disk; DISPAK is up in about 6 s, the terminal answers about 2 s later
- Builder: `scripts/build-guests/tiles/besm6.sh`; assets `/data/vms/streamhost/assets/besm6` (68 MB)
- Credentials: the cipher 419999 of the disk images; its key in KRAB is 1968, set by the museum and printed in the paper guide
- State: open to visitors, `/os/besm6`

## The container's Debian tree is the PERQ's

`BESM6_ROOTFS` points at `assets/perq/rootfs`, which has Xvfb and libSDL2 and spares about 300 MB. nspawn puts a
throwaway overlay over it, so nothing is written there and no owner changes. **Do not remove or replace that tree
without starting this station afterwards.**

## What is emulated

- [besm6/simh](https://github.com/besm6/simh) 9f456069 with `scripts/besm6/patches`, which writes the registers for the lamps.
- DISPAK, the compilers and the game from the disk images of [besm6.github.io](https://github.com/besm6/besm6.github.io).
- `scripts/besm6/glass`: the terminal. It starts SIMH, draws 16 lines of 80 characters in the VT-340's own dots, 5 by 7, and
  types what the visitor types: Russian letters for the Latin ones that sound alike, and Latin ones after Tab. It also
  holds the line of the operator's typewriter, whose first order it types: `ДАЙ А0`, which gives the machine its printer.
- `scripts/besm6/machine`: SIMH's script, the museum's example programs (`decks`) and `seed-krab.py`.

glass starts the emulator again if the terminal does not answer in 25 s, so the emulator's pid can change. The daemon
therefore stops glass, and a loop in `nspawn-inner.sh` stops and continues the emulator with it, within a second.

Three things about the lines, all measured:

- A line that is connected early in the emulator's start stays dumb. glass waits until the lamps have stepped 500 times.
- The first characters after the start are noise. The picture begins with the line that has the terminal's name, `Т002`.
- What is typed while the machine writes is lost. After Return glass holds the next characters until the answer has ended.

## KRAB

КРАБ (version 19, 1992) is the dialogue system of the computing centre of Moscow University, on the disk with the volume
number 2063. With it one wrote, kept and ran programs at a terminal; its texts of help are in
`sources/krab/doc` of besm6.github.io.

The disk comes with no programs of ours. The builder starts the emulator and `seed-krab.py` types each deck in, reads it
back, compares and saves it, and sets the key. KRAB stops with `ОШИБКА МД` when its disk is read-only.

| Typed | On the screen | What it does |
|---|---|---|
| `krab` | КРАБ | opens the system |
| `na;`, 419999, 1968 | НАЧ | signs in |
| `ktl` | КТЛ | the catalogue: ВОЛНА, КРУГИ, ФЕРЗИ, АЛГОЛ, МАДЛЕН, КОД, ПРОБА |
| `imq volna` | ИМЯ ВОЛНА | takes a program, or begins a new one |
| `vyd`, `vyd 13` | ВЫД | shows its lines, 14 at a time; Enter goes on |
| `kzm /0.05/0.01/` | КЗМ | puts one text in the place of another; answers how many: ЗАМЕН 000001 ШТ. |
| `zam 14`, `vst 14`, `otm 14`, `dop` | ЗАМ, ВСТ, ОТМ, ДОП | replaces, inserts before, deletes a line; adds lines at the end, an empty one ends |
| `zap` | ЗАП | saves; Enter for no password |
| `for pak` | ФОР ПАК | hands the program to DISPAK as a job. The file must have the whole job in it, passport and all |
| `kon` | КОН | signs out; a second one leaves |

A file name has at most six letters. One that begins with S is refused (`НЕ ИМЕЕТЕ ПРАВА`): those are the system's own.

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

| `set throttle` | emulator at rest, of one core |
|---|---|
| 8M | 50 % |
| **4M** | 26 % |
| 2M | 15 % |

glass took 2 to 4 % when it still drew the lamps, Xvfb under 1 %. Paused, all are at 0. Memory (RSS): emulator 52 MB, Xvfb 19 MB, glass 10 MB.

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

- The year is wrong, and differently in each place: `ВРЕ` says 96, a listing 09. The cause is not known.
- The machine's messages are in Russian; only the paper guide is in English.
- DISPAK's clock stands still while the station is paused.
- DISPAK does not finish its start if it is told a time from 00.00 to 00.59. The patch tells it 01 for the hour, and glass sets the clock right with a request as soon as the terminal answers.

## Rights

The source of the disk images and of the VT-340 font states no licence for them. Neither they nor `glass/font.h`, which is
made from the font, are in this repo; the builder fetches them.

## In the hall

Listed since 26 December 2026. `/posters/besm6/desktop.webp` is the picture of the screen, `machine.webp` that of the whole
machine. The picture is on the glass of the Videoton (`vt340`); the lamps are on the desk, the listings on the АЦПУ-128 and
the operator's typewriter on the Consul-254.

## Paper guide

`spa/src/museum/manuals/besm6.json`. Every step in it was tried on a copy of the machine on 27 December 2026.
