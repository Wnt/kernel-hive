# Xerox Star 8010 "Dandelion" / Pilot + ViewPoint 2.0 — gallery station notes (udp/54138)

Station id `star`, slot 138, UDP 54138, VMID 240, kiosk ssh `127.0.0.1:5840`.
Builder: [`scripts/build-guests/tiles/star.sh`](../../scripts/build-guests/tiles/star.sh).
Registry source: `registry/stations/star.json`.

**Emulator-in-captured-Linux kiosk**, the same shape as `amiga`, `c64` and
its sibling `daybreak`: a thin qcow2 overlay on `/data/vms/bridge/bridge-base.qcow2`
whose `/etc/bridge/launch.sh` runs Darkstar under mono on a bare X root with no
window manager. streamhost captures the Linux framebuffer exactly like every
other station.

This is **not** a duplicate of `daybreak`. That station is the 1985 Xerox 6085
under Dwarf/Draco (Java), from the Dwarf project's own disk. This is the 1981
8010 itself — the machine that introduced the desktop — under a different
emulator, from bitsavers media, with a different processor, a different display
size and a different keyboard idiom.

## Media and licence

| file | sha256 | size | class |
|---|---|---|---|
| `8010_hd_images.zip` (bitsavers) | `d9fb11362229ba7b9dbb7500f2240f9c1e9cdaa9f37bb4431221174483ca438e` | 14 020 559 | preservation-source |
| `ViewPoint-2.0-11-9-1990-18-38.img` (from the pack) | `a7ead97a18d748debd769e5d2358f05ece24f10a5421e9fbc73b598e4a7f7020` | 65 433 601 | preservation-source |
| Darkstar `livingcomputermuseum/Darkstar` @ `7ab55ff3` | — | — | BSD-2-Clause code, Xerox-copyright ROM/microcode inside it |

Xerox never released ViewPoint or Pilot and there is no licence grant, so the
posture is the usual one: **URL + measured sha256 + size + class in
`docs/lab/ASSETS-MANIFEST.md`, never the bits.** The repo is public; the gallery
is passkey-private and streams pixels only, with no download affordance. The
BSD-2 licence on Josh Dersch's emulator does not launder the Dandelion IOP PROM
dumps (`537P030xx.bin`) and CP microcode the same repo ships — those are
preservation material on exactly the same footing as the disk image.

The pack also contains `XDE-5.0.img` and `Interlisp-D-Harmony.img`. Both boot on
this emulator and neither is wired up; they are the obvious second and third
exhibits if the Star ever earns more than one slot.

## Building Darkstar on Debian — three fixes, not two

Darkstar is **.NET Framework 4.5, WinForms, with an SDL2 surface embedded via
`SDL_CreateWindowFrom`**. Mono's WinForms X11 driver is therefore a hard
dependency and `dotnet`/CoreCLR is not an option. Debian bookworm's
**mono 6.8.0.105** builds and runs it fine (the study asked for 6.12; it is not
needed):

```
apt-get install mono-complete mono-xbuild nuget libgdiplus libsdl2-2.0-0
nuget restore D.sln && xbuild /p:Configuration=Release D.sln
```

— 0 errors, seconds, at the pinned commit. Then:

1. **delete the bundled Windows `SDL2.dll`**, or SDL2-CS binds to it and dies;
2. **add `SDL2-CS.dll.config`** with `<dllmap dll="SDL2.dll" target="libSDL2-2.0.so.0"/>`;
3. **start it from `D/bin/Release`.** Darkstar resolves its PROM and microcode
   paths *relative to the CWD* (`Path.Combine("IOP","PROM",name)`), so from any
   other directory it dies with `FileNotFoundException: /IOP/PROM/537P03029.bin`.
   And **`-rompath` is not a tree root** — it replaces the whole `IOP/PROM`
   prefix, so `-rompath .` makes it look for `./537P03029.bin`. Do not pass it.

## The time lock — the number-one boot gotcha

The Xerox software is time-locked ("Product Factoring"). With a 1990 TOD the
boot **stalls at MP 7800 indefinitely** — measured at over 12 minutes, twice.
`star.cfg` pins `TODSetMode = SpecificDateAndTime` / `TODDateTime = 1997/12/01`,
which is the date the emulator's published perpetual option keys are cut for
(ViewPoint 2.0 / Services 11.0: `8 7T78 M8YL LFEQ`). **Do not change it.**
`AltBootMode = Rigid` skips the long power-on memory diagnostic.

## MP codes are not a progress bar

Boot progress is a four-digit **MP (Maintenance Panel) code** — on a real Star, a
front-panel LED. It walks `0910 → 7600 → 7700 → 7800 → 8000`, and each step takes
minutes. Two traps, both of which have cost this project hours:

- **MP 7600 sits for several minutes on a blank white page with zero disk I/O.**
  That is the exact symptom of upstream issue #22 ("Darkstar stuck booting
  ViewPoint on Linux"), and it is not a hang. "No disk I/O" proves nothing here:
  the 65 MB image is fully page-cached after the first pass, so a *healthy* boot
  also shows zero reads.
- **MP 8000 is the RUN state, not a completion signal.** It is reached before the
  Set Time Utility even appears, and the logged-off bouncing-keyboard screen sits
  at 8000 too. Distinguish the three states before diagnosing: a wrong TOD
  wedges, low speed crawls, and a logged-off desktop is just waiting for NEXT.

**Reading the MP code from this station takes one extra step**, because the status
bar is deliberately off-screen (see Display). `/root/starmp.sh` on labhost slides
the window up 26 px, grabs the framebuffer and slides it straight back.

## Display — the captured frame is the Star screen and nothing else

The Star's display is **1024×808 visible inside a 1088×860 DisplayBox**, one bit
per pixel, landscape ≈1.26:1 — squarer than 4:3, so the UI pillarboxes slightly.
None of the Alto's portrait problem.

Measured window geometry under mono, with no WM: the WinForms top level is
**1091×915**, containing a **1091×30 System Menu**, the **1088×860 DisplayBox**,
and a **1088×23 System Status** bar.

The kiosk therefore builds a **custom 1088×860 X mode** — exactly the DisplayBox
— and `launch.sh` moves the window to **(0, −29)**, so the System Menu sits above
the root and the status bar below it. What streamhost captures is the Star screen
edge to edge, with no emulator chrome and no grey gutter. X also runs with
**`-nocursor`**: Darkstar paints the Star's own cursor into its framebuffer, and
the X core pointer would be a second, wrong arrow sitting in the captured frame.

A side effect worth knowing: the off-screen System Menu is also where
`System → Exit` lives, so a visitor cannot quit the emulator.

## Input

### The pointer is absolute, through a patch to Darkstar

The 8010's mouse reports movement in two counters. The I/O processor polls and clears
them, and its firmware adds them to a cursor position in its own RAM. Upstream Darkstar
feeds the counters by measuring how far the host pointer went from the middle of the
window, then puts it back there and skips the next event. Movement that comes in between
is lost: up to 290 px on a quick sweep, measured on this station, and nothing ever
corrects it.

`scripts/build-guests/patches/darkstar-absolute-pointer.patch` answers each poll with the
distance **still missing** between the host pointer and the firmware's cursor position:

| what | where |
|---|---|
| cursor x, y | words at `0x2139`, `0x213b` of the 8085's address space (Domino as loaded by ViewPoint 2.0; the same after every boot) |
| the raster in the DisplayBox | 1024×808 at (32, 28) |

So nothing can be lost, and a cursor that is off for any reason is right again at the next
poll. The rest of the chain is ordinary: `SH_POINTER=abs`, `usb-tablet`, X, the form.

- **A button waits for the cursor.** Positions and button changes go through one queue: a
  press takes effect when the cursor has arrived where the pointer was at the press, and is
  held for at least 60 ms. After 400 ms it goes through anyway.
- **No click is needed to take the mouse**, and Alt or a lost focus lets go of it only
  until the pointer moves again. Both Alt scancodes are remapped all the same
  (`SH_KEY_REMAP`).
- **The mouse says nothing during the power-on tests** (panel codes below 900).
- **Menus open slowly.** Hold a spring-loaded menu button for three seconds, then move.
  While a menu is open the arrow points left, and the row it picks is about 8 px below
  where the ordinary arrow's tip would be.

### X autorepeat must be off

Darkstar wants a ~300 ms key hold, X repeats a held key after 660 ms, and Pilot
does its own repeat on top. Leave autorepeat on and a deliberate hold enters the
character several times — `launch.sh` runs `xset -r`.

### Keys want DWELL — and so does the modifier

A ~12 ms XTEST-shaped press lands **nothing** in Pilot: four presses across four
candidate focus windows produced one advance, which reads as flaky focus and is
not. A **300 ms hold lands every time**. The daemon's ceiling is 250 ms
(`SH_KEY_MIN_HOLD_MS` is clamped there) and that is enough through the QEMU PS/2
path.

Keys must reach the **WinForms top-level window**. The SDL child window lands
nothing — Darkstar handles keys on the form, not on the SDL surface — so
`launch.sh` sets the X input focus explicitly, because with no WM nothing else
will.

**The modifier is a key and needs its own dwell.** Sent in one batch, `Shift`+`;`
produces `;` while `Shift`+`a` still produces `A` — a partially applied shift that
looks exactly like a keymap gap. Led by its own event and held across the key it
produces `:`. Measured on this emulator: a **200 ms lead fails, 350 ms works**.
Since the daemon caps the gap at 250 ms, the reliable path for shifted
punctuation is the UI's **shift latch**, which holds Shift down across a
human-timed pause; machine-speed typing of shifted symbols is not reliable here.

**And it is genuinely flaky rather than simply slow.** Building the exhibit's
own user account needed an XNS three-part name, so the colon was on the critical
path, and the same `Shift`+`;` sent the same way produced `:` sometimes and `;`
other times — through XTEST inside the guest AND through QMP scancodes, at leads
from 200 ms to 700 ms. A run of fifteen shifted characters typed back to back
came out perfectly (`A : " < > ? _ + { } | * ( )`); the same chord embedded in a
word did not. Two things that *do* work, and are worth reaching for before
another timing sweep:

- **Verify the glyph, do not trust the timing.** In this bitmap font a colon and
  a semicolon are one descender pixel apart. The cheap discriminator is that
  `user:star:xerox2` contains no descender letters at all, so *any* ink below the
  baseline in that field is a failed shift. `/root/cell.py` on labhost prints the
  cell as ASCII art.
- **Remapping the X keymap does NOT work.** `xmodmap -e 'keycode 47 = colon
  colon'` makes the bare key produce nothing at all in the guest: Darkstar's own
  table is keyed on the layout it expects, and an unexpected keysym is simply
  dead.
(Dwarf, on the 6085, needs only that the modifier not ride the same event —
150 ms is plenty there. Carry the *rule* between these machines, never the
number.)

### The Xerox Level-V keys

ViewPoint runs on Xerox Level-V verbs — NEXT, OPEN, PROPERTIES, MOVE, COPY, SAME,
AGAIN, FIND, UNDO, HELP, STOP, DELETE, SKIP, DEFAULTS, EXPAND. **`Tab` is not
NEXT**, and the logon sheet cannot be completed without NEXT.

On the Star these are **plain PC keys**, not Daybreak's `Ctrl+letter` layer
(Darkstar README §3.2): `Again F1, Delete F2, Find F3, Copy F4, Same F5, Move F6,
Open F7, Props F8, Defaults NumLock, Skip/Next Home, Undo PgUp, Defn/Expand End,
Stop PgDn, Help Up`. The UI family `xerox-star` in
`spa/src/ui/keyboard/keyboardProfiles.ts` is built from the shared `LEVEL_V_META`
table with a Star-specific binding, so the two Xerox stations share one definition of
what the verbs *are* and differ only in what they emit. The Star's rows are longer
than Daybreak's because SKIP, DEFAULTS and EXPAND exist here.

Note that on the Star **SKIP and NEXT are one key** (Darkstar's table reads
"Skip/Next Home"), so the profile carries only NEXT.

### Driving the guest by hand

`/usr/local/bin/stardrv` is captured into the kiosk overlay and carries all of the
above timing:

```
labctl exec star "su bridge -c '/usr/local/bin/stardrv key Home'"
stardrv key <key>...     press / hold / release / gap, on the top-level window
stardrv shift <key>      one shifted key, modifier led and held
stardrv to <x> <y>       put the pointer there, in framebuffer pixels
stardrv click [x y]      optional move, then a 400 ms button-1 dwell
stardrv adjust           a 400 ms button-3 (ADJUST) dwell
```

`labctl exec star` reaches the **Debian kiosk**, not the Star. There is no shell
inside the emulated machine and no network behind it.

## Cold-boot route (framebuffer-verified)

The checkpoint erases all of this; it is recorded so it can be reproduced.

| step | what you see |
|---|---|
| ~1 min | the **Set Time Utility 2.0** banner, after MP walks `0910 → 7600` |
| five CRs | time-zone offset `-8`, minute offset `0`, first DST day `98`, last DST day `305`, `change the time? N` → `Starting ViewPoint......` |
| MP `7600 → 7700 → 7800` | several minutes each; 7600 is a blank white page |
| MP 8000 | the **logged-off bouncing-keyboard** screen |
| `Home` (= NEXT) | the **Workstation Administration** desktop — grey stipple, a `Free Disk Pages` header, one window offering Desktop Creation / Deletion / Changes. There is no Logon Option Sheet at first: with no XNS Clearinghouse this image wakes straight onto a logged-on administrator's console |
| Desktop Creation | expands into `Name` / `Password` / `Administrator`. The little menu button beside `Name` is spring-loaded and offers the template `user:star:xerox` — which **already exists** on the shipped image, so edit it to something else. The caret in this field always sits at the end: clicking mid-string does not move it, so append rather than insert |
| `Start` | the machine **logs itself out** without asking |
| `Home` again | now the real **Logon Option Sheet** — Xerox 1981-1988 copyright, Name / Password / Default Domain / Default Organization |
| Start | the **ViewPoint user desktop**: grey stipple, the `Free Disk Pages` header with a Help button, and the **Directory** icon bottom-right |

The account is `user:star:xerox3`, password `star`: append `3` to the template. On the
Logon Option Sheet type `user` and the password, and append `3` to the Default
Organization, which still says `xerox`. The machine logs out at the Desktop Creation step
without asking.

A session that ends by *End Session* does not need this again, if `System → Exit` wrote the
disk image back. The checkpoint's own image is still the shipped one, as nothing here is
ever shut down.

## The scene

The checkpoint is the user desktop with **Blank Document** open for editing and the caret on its
page: letters typed appear at once. On the desktop lie a **Laser** printer, the document and the
**Directory** (*OPEN* is F7).
**Help** -> `--READ ME FIRST, How To Use Help` -> **OPEN** shows a formatted document.

### READ ME FIRST needs VP Document Editor, and that is a paid option

**Help** in the header lists `--READ ME FIRST, How To Use Help`. OPEN on it answers
*"The Icon application is not enabled ..."* unless **VP Document Editor** is
RUNNING, and Pilot refuses to run it until its software option has been bought:
"Product Factoring". The checkpoint therefore holds two things, in this order:

1. **Options.** The header's menu button (`[≡]`, 899,38) → *Set Software Options*.
   Type the published perpetual ViewPoint 2.0 key (see the time lock, above) as the
   password and press *Set Options*. Only then do the options react: select them, press
   *Store Options*, and *Close*. The SSN changes when they are stored.
2. **The editor.** Directory → Workstation → Loader → `VP Document
   Editor` → *Run*. The header says `Loading...`, then `Starting...`; this takes
   ten minutes or more on a loaded server. The STATUS column must say RUNNING.

The printer icon was copied from Directory -> Network -> `xerox3` -> `star` -> Printing.

Idle auto-pause is **ON** (`SH_IDLE_PAUSE_SECS=60`, the fleet default; flipped
2026-08-11 — registration shipped `0` for fear of pausing Darkstar
mid-Pilot-tick). The fear was misplaced for a whole-VM pause: QMP `stop` halts
the kiosk's virtual clock together with the emulator, so Pilot sees no
discontinuity on `cont` — and the exhibit already lives on wrong wall time by
design: every `loadvm golden` resumes the kiosk clock from capture day, with
Darkstar's TOD pinned by `star.cfg` at emulator start (see the time lock,
above). Proven on a sandbox clone: 2- and 20-minute QMP stop soaks both resumed
to the intact desktop with the Star cursor still answering.

## The network and the laser printer

A visitor types, presses **Close** (which also saves; the document stays selected), presses **COPY**
(F4), clicks the **Laser** icon and presses **Start** in the sheet that opens. The page
comes out of the printer in the hall. Any document of the Help folder prints the same way.

A page wider than it is high is printed along the long side of a portrait sheet. A document set to
11 X 8 1/2 fills the sheet. **The Help documents do not, and that is right**: Xerox made their pages
the size of the Help window, about 6.3 by 4.5 inches, and they print at full size in the corner of the
sheet. To make a wide document: **Edit**, **Show Structure** in the menu of the page button, select the
small page format character before the first letter, **PROP'S** (F8), 11 X 8 1/2, **Done**, then
**Paginate** in the same menu; until it is paginated it still prints on the old page size.

To check graphics, print Directory -> Workstation -> Basic Icons -> *Basic Graphics Transfer Document*:
lines, curves, frames, a bar, a line and a pie chart with their shadings. The words "Image Name:" in
its image frame are on the screen only; ViewPoint does not send them to the printer.

| step | where |
|---|---|
| ViewPoint finds the printer in the Clearinghouse and sends Interpress over XNS | the Star |
| Darkstar speaks the protocol of Dodo's network hub: `HostPacketInterfaceName = [[ Dodo-Nethub ]]` | `star.cfg` |
| the hub, and the server on it: clearinghouse, time, printing (Dodo) | units `xns@hub`, `xns@dodo` in the kiosk |
| Interpress to PostScript with Xerox's own `IPPROC.PS` and fonts, PostScript to PNG at 1275 by 1650 | Dodo, `laser` (Ghostscript) |
| the pages leave the kiosk one after the other | `/dev/virtio-ports/printer`, `printer.png` in the station's directory |
| the paper | `kh-prints`, `scripts/prints/sources/star.json` ([`MACHINE-PRINTERS.md`](../lab/MACHINE-PRINTERS.md)) |

All of it is in the kiosk, on its loopback, so a reset brings back Dodo's queue, clock and
connections together with the Star's. The server runs as user `xns` with no other right than the port.
`scripts/build-guests/tiles/star-xns/`: `build.sh` fetches and builds, `install.sh` puts it into a
running kiosk, `chs/` is the clearinghouse (domain `star`, organization `xerox3`).

- **Darkstar connects once, when it starts.** Never restart `xns@hub` while it runs. `xns@dodo` may be.
- **The clock.** A network workstation asks the network for the time. `run` lets Dodo say 1997-12-01,
  as the time lock wants.
- **A parallel port is too slow**: 220 microseconds of a core for a byte, minutes for ten pages.

### The shipped disk has no network software

It was installed as a *Standalone* workstation: no Network in the Directory, no printer icon.
Xerox's Installer converts it, with three floppies of `8010_ViewPoint_2.0.6_2Q89.zip`
(bitsavers, [`ASSETS-MANIFEST.md`](../lab/ASSETS-MANIFEST.md)):

1. *Set Software Options* (below), product group **ViewPoint**: *Xerox ViewPoint* and *VP Netcom*, *Store
   Options*. End the session, then `save` (see "Shutting down").
2. `AltBootMode = Floppy` and `FloppyDriveImage = .../130P26301.IMD` (Installer) in `star.cfg`. Main menu
   **4**, then **24**, *Convert RemoteCom or Standalone to NetCom Workstation*. It asks for
   `130P26307.IMD` (NetCom) and `130P26306.IMD` (Essential Applications): give each with an order.
3. It boots and stops at MP 7604, as it says it will. `save`, set `AltBootMode = Rigid`, start again.
   There is no Set Time Utility any more; NEXT gives the logon sheet at once.

## Shutting down

**`xdotool windowclose` is NOT a clean exit and it silently discards the disk
image.** Darkstar writes the image back only from `Program.cs` →
`system.Shutdown()` → `_hardDrive.Save()`, reached after the main form's dialog
returns `DialogResult.OK`. Destroying the X window from outside gets WinForms far
enough to kill the emulation thread and then throws `Cannot call Invoke or
BeginInvoke on a control until the window handle is created`; the process dies
*before* `Shutdown()` and the file's mtime never moves. An hour of desktop-creation
work was lost to this once.

For the station it is mostly moot — the checkpoint is a QEMU RAM+device snapshot, so
Darkstar never has to flush — but **any script that relies on the `.img` must have it written**.
The menu is no way to do it: `System → Exit` saves and then hangs when the network is on, and after
a floppy was changed in the menu no key reaches the Star again. So Darkstar takes orders
(`patches/darkstar-orders.patch`): as the user `bridge`, write one line to a file and move it to
`/tmp/darkstar.order`: `save` writes the image and ends, `floppy PATH` changes the floppy.

## Rollback

The station is a thin overlay with an internal `golden` checkpoint. Never
`rm`/recreate `overlay.qcow2` — the checkpoint lives inside it. To roll the exhibit
back to the captured desktop: `scripts/serve/reset-tile.sh star`, or by hand
`python3 /root/qmp_hmp.py <qmp.sock> 'loadvm golden'` **followed by an explicit
`info status` check** — a checkpoint captured while the VM was stopped restores paused,
which looks perfect and is dead.
