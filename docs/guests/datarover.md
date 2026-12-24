# datarover guest: General Magic DataRover 840 (Magic Cap 3.1.2)

**Guest:** General Magic's **DataRover 840** (February 1998), the last Magic Cap
communicator, running from its own ROM in MAME's `datarover840` driver. Host-native: no QEMU,
no bridge guest, no exec channel. The museum's other Magic Cap, [`magiccap`](magiccap.md), is
the 1995 Windows simulator of an earlier version.

## Identity and source

- Public ID / station directory: `datarover`; slot `229`, UDP `54229`, vmid label `229`
- Archetype `touch-phone`, 480x320, pen and keyboard, sound
- ROM: `magiccap-usa.image`, 4,528,151 bytes, sha256
  `94785cb334f14eac00ed200af014c35972b4f25694103bc6a49b3afa280a6f1b`, from
  `MagicCap-USA.zip` at `joshcarter.com/magic_cap/packages`. It lives in
  `/data/assets-staging/datarover/roms/` and is never committed.
- Emulator: `github.com/ddanila/mame`, a fork of MAME 0.289, at the commit pinned in
  `scripts/build-guests/emulators/native.d/datarover.sh`. The research behind the driver is in
  `github.com/ddanila/magic-cap-emulator`.

## Build and device set

- `scripts/build-guests/tiles/datarover.sh` checks the ROM.
- `scripts/build-guests/emulators/build-mame-native.sh datarover <work> <out>` builds the
  emulator. The museum's own patches, each with its reason in its header:

| Patch | What it does |
|---|---|
| `mame-datarover-modules-order` | lets the shared patch stack apply to the fork |
| `mame-datarover-museum-settings` | the machine's defaults for the museum |
| `mame-datarover-sib-frames` | the real pace of the frames between processor and pen/phone chip; a new call starts with an empty sound queue |
| `mame-r3900-fast-path` | a shorter path for cached fetches and loads |
| `mame-posix-socket-relisten` | the telephone's sound socket takes a new caller after the last one leaves |

- Machine: Toshiba TMPR3902U (MIPS R3900) at 36.9 MHz, 4 MB RAM, 8 MB ROM. It keeps real time
  and takes about an eighth of a core on a still desk, half of one while scenes change, and
  most of one during a fax.
- `-view LCD` gives the bare screen. The driver's default view puts a serial terminal beside it.
- Binary and rompath: `/data/vms/streamhost/assets/datarover/mame-native/`.

## The cell

The emulator runs as uid 900229 with no root, no network and none of the server's files:
`streamhost/stations/mame-native/cell.sh`, switched on by `MAME_NATIVE_UID` in the station's
environment. It sees the system's libraries, its own binary, ROM and golden (all read-only),
and one directory it may write, `<station>/cell/`, which is new at every start. In there are
`fb.shm`, `ctl.sock`, `audio.fifo` and `phone.sock`. The shared launcher's pidfile and freezer
work as for any other MAME station.

## Golden

`<station>/sta/datarover840/golden.sta`, restored with `-state golden` at start and by an
in-process `LOADST` at a visitor's reset. **MAME refuses a savestate made with other sound or
serial devices**, so the golden must be made in the cell, by the same launcher and binary:

```
MAME_NATIVE_BAKE=1 bash <station>/x11-runtime.sh     # cold start, with the station's environment
python3 scripts/coldboot/datarover-golden.py <station>
```

The script does what a new owner does: the first tap, the three calibration targets, the
museum as dialling location (area code 408), "answer as a fax after two rings", the owner's
card (Museum Visitor), and a name card for the printer and for each machine with a title in
`scripts/phone/exchange.json`. It waits in the machine's own seconds and checks each card. The
pictures to look at are in `<station>/bake/`. It takes about a quarter of an hour. Do it in a copy
of the station, then put the state in the live one. `checkpoint-guard` does not handle MAME.

Make a new golden when the emulator, its arguments or the telephone book changes.

## Input

- **Pen:** `:TOUCH_X`/`:TOUCH_Y` are light-gun fields, 0..0xffff over the glass. `MAME_CTL_ABS=1`
  writes them from the surface pixel, and the calibration was done with the same map.
- **Keyboard:** an AT keyboard on the Magic Bus. Alt is the machine's Option button.
- **Reset** brings back the desk. The machine's clock starts at 6 January 1998.

## Telephone and fax

The modem is a program on the machine's processor. Its line is sound, 16-bit samples at 7200 a
second on `phone.sock`, and `scripts/phone/soundmodem.py` in the museum's exchange listens and
answers at the other end. Number **408 555 0184**. How it works, and the exchange's line of
configuration: [`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md).

- To receive: the telephone rings twice, "Receiving fax" shows, and the fax is in the In box.
- To send: the postcard, a name (HP Printer), accept, write or draw, **send**. "Sending fax" shows
  the number it dials. The page has the postcard with its postmark and fax stamp.
- The exchange keeps a fax and passes it on, so "sent" comes before the other machine rings.
- A call takes 25 to 40 s of the machine's time. On a busy host the machine is slower than the
  wall clock; both directions were proven at 0.4 of real time.
- Without the exchange the line is dead.

## Not there

- The web browser and the network PC Card. The driver can emulate the card; the station does not
  use it.

## Paper guide, for the day it has a place in the hall

`spa/src/museum/manuals/datarover.json` needs a spot from the 3D model
(`manualSpots.json`), so the text waits here. Each step was tried on the golden.

1. **A desk in your hand.** Your pointer is the pen. Touch a thing once to use it. *Steps:* Touch the
   notebook, then the keyboard in the bottom row, and type a note. Touch the desk, at the bottom
   left, to come back. Touch the hand at the top right: the hallway. Again: downtown.
2. **Send a fax.** *Steps:* Touch the postcard. Choose HP Printer (the letter tabs are quicker) and
   touch accept. Write with the pen or type, then touch send. The museum's exchange keeps the
   fax and passes it on; go to the machine you wrote to.
3. **Get a fax.** Others can fax this machine at 555-0184. It rings twice and answers by itself.
   Touch the In box, then the fax, then the small page to see it whole.

## Rollback

Everything the station needs is its binary, its ROM and `golden.sta`. Keep the three together:
an older binary needs the golden that was made with it.
