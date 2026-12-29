# Printers that belong to a machine

A machine of the museum can have a printer of its own day beside it in the 3D hall, and what
the machine prints comes out of that. The office printer `hpm477` is something else: a whole
emulated printer that other machines reach over the network ([`hpm477.md`](../guests/hpm477.md)).

## From the guest to the paper

| step | where |
|---|---|
| the emulator writes what its guest prints to a file in the station's own directory | the station's launcher |
| `kh-prints.service` watches the file, cuts it into printouts, and draws the printer's language as pages | `scripts/prints/keeper.py`, one `scripts/prints/sources/<station>.json` a station, one `scripts/prints/as_pages/<name>.py` a printer language |
| the printouts | `/run/kh-prints/<station>/<ms>-<NAME>.txt`, or a folder `<ms>-<NAME>/` with `1.png`, `2.png`…; the last 10 |
| the web server gives them to whoever may use the station | `GET /prints/<station>`, `scripts/serve/station_prints.py` |
| the hall asks every 3 s while one is in the room | `spa/src/museum/useMachinePrints.ts` |
| which model prints for which station, and on what paper | `spa/src/museum/hall/machinePrinters.ts`, `forms.ts` |
| the paper: it comes out, it lies there, one takes it in hand | `spa/src/museum/hall/paperwork.ts`, `printout.ts` |
| everybody in the room hears it print | [PRINTER-SOUNDS.md](PRINTER-SOUNDS.md) |
| the visitor takes it along, to read anywhere and to lay in the office printer's scanner | `spa/src/museum/pocket.ts`, `Carried.tsx` |

The Cray's keeper cuts its own printouts ([`CRAY-MACHINE.md`](CRAY-MACHINE.md)); from the web server on it is the same.

A station is one machine for everybody, so its paper is too. When the machine is reset, its
file is made anew, and the paper is taken away: one visitor's letters are not the next one's business.
What a visitor has taken along stays with that visitor until the page is closed. For everybody else the paper still
lies there. A new printer needs nothing for this: `drawSheet` has two folded forms on one sheet in the proportions
of A4, so the widest listing fills a page of the scanner ([hpm477.md](../guests/hpm477.md)).

**A machine with two printers** has a second source, `sources/<station>.<printer>.json`: `besm6` is the
BESM-6's line printer, `besm6.consul` its operator's typewriter. The second is served as `/prints/<station>.<printer>`,
and is closed to a visitor when the machine is.

A source is read as latin-1 unless it says `"code": "utf-8"`. Printouts are UTF-8.

The service talks to no machine and has one right, to read. What it reads was written by a
guest a stranger may be sitting at: no link is followed, and a page renderer gets bytes it must
not trust. Bound every length, and allocate nothing by a number that comes from the data.

## Where a printout ends

- **`idle`**: when nothing has come for some seconds, or after five minutes; `longest` gives a slow printer more.
  Where every printout ends with the same line, `ends` names it, and no pause before that is an end.
  A page renderer with `unfinished(data)` can say that a page is not done, as when a machine nobody looks at was stopped in it.
- **`jobs`**: at the page a mainframe's JES2 prints after each job (`scripts/prints/jobs.py`). The printout has the
  job's name. A printer may stop in the middle of a job for as long as it likes. A job of more than
  4 MB is left out.
- **`log`**: never, as it is a console's paper.

A line that was printed over, after a return without a line feed, is laid together as one.

## A machine that prints stays awake

A visitor prints and leaves. A minute later the machine would be paused in the middle of the job.
`kh-awake.service` (`scripts/prints/awake.py`) prevents it. It watches the files above, but not a
console's log, and asks the HP printer whose jobs it receives, holds or prints. It holds the wake lease
of those machines, and of the printer: no sleep, no idle reset, no restart by a fleet rollout. The
lease ends 90 s after the last sign of printing. A job that hangs holds its machine for half an hour
at the most. What a guest does before the first byte leaves it cannot be seen from outside; the
minute of grace after the visitor covers it. `journalctl -u kh-awake` says who printed, and for how long.

## Four kinds of paper

- **`roll`**: paper that runs out of a slot. The model has a mesh `paper`, `out` millimetres of it.
  Of the last page of pictures only what is printed comes out, and `clear` more, which is where the printer's cover and
  paper doors leave the line in sight: a whole form would push
  a few lines at its top out of sight, and the printer would seem to have printed nothing.
  A row says `down` when the paper hangs from the slot with the top of a page at it; new paper then pushes the old down.
- **`tray`**: the last sheet lies in a tray, on a mesh `paper`. A page that comes out top first lies
  upside down for who stands in front; its row says `turned`, and it turns on its way into the hand.
- **`console`**: a printing terminal that is the machine's console. The source is a `log`: one text
  that grows. The lines are typed on the model's own picture of paper (material `terminal.paper`), so
  such a model needs no change; `area` says where on that picture the printed sheet is. A terminal that is a
  machine of its own in the hall has a mesh `paper` instead, and neither `joined` nor `area`.
- **`desk`**: a pile of folded forms that lies on the machine's table; `at` is the place in the model, in metres. The page itself
  has the text, not the server: only the IBM 7094 has one ([`IBM7094.md`](IBM7094.md)).

**Folded forms.** `FANFOLD` in `forms.ts` is a line printer's paper, 14 7/8 by 11 inches: a form has a `page`
length, a form feed goes to the next fold, a page of more than 66 lines goes on over it. In the hand
a sheet is two forms with the fold between them. Of a long job the last eight forms are seen coming
out, and the first 80 can be read.

## What a model needs

One mesh and node named exactly `paper`, in the near and the far file, with a material of its own
and not joined to anything else. `TEXCOORD_0` fills 0 to 1: u from the left edge to the right as seen
from the front, glTF's v=0 at the end that came out first (the top of a sheet) and v=1 at the slot
(the other way round for a row that says `down`),
even along the length of the paper, round bends too. No print and no holes in its picture: the
code draws them. Its width is that of the whole form, pin holes included.

## Pages as pictures

`pages(data: bytes) -> list[bytes]` gives a PNG a page (`scripts/prints/png.py`; the service has no
other library). A page is as wide as the whole paper, not as the printed line, and its dots are square: a
printer with others has them stretched before. White is paper. 1,000 to 1,700 dots across are enough.

Commodore's small needle printers share their paper, `as_pages/needles.py`: 480 dots a line at 60 to the inch. One on
the IEEE-488 bus (`cbm8032`) needs the secondary address of each byte, `VICE_PRINTER_RAW_SA=1` in `station.env`.

An emulator that writes a file a page has `"cut": "pages"`, and `file` is the folder: a page is
laid out at once, and those that follow within `idle` seconds join it.

A guest that draws its pages itself sends PNG files one after the other (`"as": "pngs"`, the Star):
greys, at most 1700 by 2200. Each is unpacked, checked and made anew; a wrong one is left out.

A station that is reset by `loadvm` keeps its emulator, and so its file. `SH_RESET_EMPTY=<file>` in
`station.env` makes `reset-tile.sh` and `labctl reset` empty it; the emulator must write with `append=on`.

## Try it

`python3 -I scripts/prints/keeper.py --stations <folder> --out <folder>` runs against a clone's
directory. `python3 -m unittest scripts/test_prints_keeper.py scripts/test_prints_awake.py scripts/test_station_prints.py` are the tests.
On a new host, once: `useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin kh-prints`,
then `systemctl enable --now kh-prints`. A new source file needs `systemctl restart kh-prints`.
On labhost: `journalctl -u kh-prints`, `ls /run/kh-prints/*`.
