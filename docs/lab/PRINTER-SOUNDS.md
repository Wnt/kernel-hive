# The sound of the machines' printers

When a machine's own printer ([MACHINE-PRINTERS.md](MACHINE-PRINTERS.md)) prints in the 3D hall, everybody in the room
hears it from where it stands, whoever printed. Every sound is cut from a recording of a real printer. No free
recording of the museum's own models was found, so each is a relative of the same kind, at the pace of the model.

| Printer | Kit | Recorded | How it is played |
|---|---|---|---|
| CBM 4022 (CBM 8032) | `matrix80` | an old dot matrix printer that prints both ways | as recorded |
| MPS-803 (C64) | `starlc10` | Star LC-10 | 0.88 times as fast |
| ImageWriter (Macintosh) | `matrix120` | a fast dot matrix printer | as recorded |
| LA120 (VAX) | `serial` | a serial IBM matrix printer | 1.25 times as fast |
| LA36 (ITS) | `serial` | the same | 0.85 times as fast |
| IBM 3211 (MVS) | `line2200` | an IBM line printer, 1100 lines a minute, laid over itself | 2000 lines a minute, dull behind its cover |
| CDC 501 | `line1100` | the same line printer | 1000 lines a minute, a little dull |
| АЦПУ-128 (BESM-6) | `line430` | single lines of it, 7 a second | about 400 lines a minute |
| IBM 716 (IBM 7094) | `line430` | the same | 0.75 times as fast; a short burst for each line, 150 a minute. The real one struck with type wheels |
| Consul 254 (BESM-6) | `typebars` | strokes of an electric typewriter, 10 a second | as put together |
| Typewriter of the PDP-1 | `strokes` | single strokes of the same typewriter | one for each stroke of the machine |
| Teletype of the PDP-7 | `strokes` | the same | 0.8 times as fast, a little dull |
| Gould 5000 (CRAY) | `motor` | the motor of a laser printer: this one has no hammers | quiet |
| Xerox laser printer (Star) | `laser` | the last sheet of a job, and the motors running down | 0.9 times as fast |
| Dover (Alto) | `laser` | the same | as recorded: a copier of its day, louder than the Star's |
| LBP-CX (PERQ) | `smalllaser` | the same of a small one | as recorded |

The pace of the needles, hammers and strokes is the printer's; the paper in the hall may run faster than that.

## How it works

| Step | Where |
|---|---|
| A printer prints for as long as its new paper moves, or 0.5 s for a sheet that falls into a tray | `works` and `printing` in `spa/src/museum/hall/paperwork.ts` |
| Which recording, how fast, how loud, and behind what cover | `sound` in `hall/machinePrinters.ts` |
| The page looks ten times a second who prints and where that is | `usePrinterSound.ts`, `printers/hear.ts` |

What was printed before one came into the room is not heard. A loop ends when the paper stops; the laser printers' sound
is played once to its end. With reduced motion the paper is there at once, and the printer is heard all the same.
A recording is fetched when its printer first prints.

The button that silences every sound of the hall ends these too: the page then keeps no sound of a printer at all
(`useMuseumSound`). They start after the first press or key, as browsers demand.

## Typewriters in the machine's picture

The paper of the PDP-1 and the PDP-7 is a part of their picture, so it says nothing to the page. Instead `pdp1view` and
`pdp7-glass` count every stroke, in four bits among the machine's lamps (`strikes:0-3` in `SH_REGISTER_LAMPS`). The page
hears the count ten times a second and plays as many strokes as it grew by (`printers/typewriter.ts`). It hears it from the
machine one sits at or stands before, like the drives.

## A new printer

Give its row in `machinePrinters.ts` a `sound`; `printers/hear.test.ts` fails when a kit is missing or left over, or when two
printers sound the same. For a new kit add its recipe to `scripts/dev/printer-sounds.py`, run that with the folder of
recordings, and add a row to [`NOTICE.md`](../../spa/src/museum/printers/kits/NOTICE.md). Only recordings whose licence
allows publishing them. The loudest 5 % of a kit is brought to 0.16 (RMS of 10 ms).
