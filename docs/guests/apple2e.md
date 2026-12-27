# Apple //e (enhanced, 1985) — ProDOS boot menu station (:54185)

**Guest:** a **host-native** MAME 0.289 station — the daemon runs the emulator
directly on the host (drawshm frames, ctlsock keys, FIFO audio), no bridge VM,
no guest OS, no QMP. MAME's **`apple2ee`** driver (`src/mame/apple/apple2e.cpp`)
emulates an **Apple //e (enhanced), 1985**, 65C02 @ 1 MHz with 128 KB, drawn at
560×192 with aspect correction on the published 1024×768 surface. See
**`docs/guests/mpf2.md`** for the closest sibling recipe (same `apple/` driver
family) and `streamhost/docs/BRIDGE.md` is NOT applicable here — this station
has no bridge kiosk at all.

**The Machine:** the Apple II most people actually used, not the 1988 GEOS
desktop the sibling `apple2` station shows. This station boots **ProDOS 8**
into a one-keypress Applesoft **STARTUP** menu — the Apple II's own
`AUTOEXEC.BAT` — reaching **AppleWorks 3.0** (the 80-column productivity
suite) and **Dazzle Draw 1.2** (double hi-res paint), the two period-typical
programs the 8-Bit Guy's *"How the Apple ][ Works!"* names as the machine's
signature use cases. `apple2e` and `apple2` are siblings that show the same
hardware two ways: as it was used, and as it was later persuaded to look.

**Build scripts:** `scripts/build-guests/emulators/native.d/apple2e.sh` builds
the host-native `apple2ee` MAME binary (device set, ROM staging, boot gate);
`scripts/build-guests/tiles/apple2e.sh` composes the `/HIVE` ProDOS hard-disk
volume (`hive.hdv`) that the emulator boots from, fetching pinned media with
`a2kit` and writing the tokenized `STARTUP.bas` menu onto it.

**Station dir (host):** `/data/vms/streamhost/stations/apple2e/` —
`ctl.sock`, `apple2e.keymap`, `station.env.fixture`, `audio.fifo`,
`sta/apple2ee/golden.sta` (the savestate reset restores).

## License / provenance
- **MAME `apple2ee`** — emulation driver in `src/mame/apple/apple2e.cpp`,
  GPLv2 licensed, `MACHINE_SUPPORTS_SAVE` (unlike `mpf2`, no skip-warnings
  patch or checkpoint workaround is needed — the shared launcher's checkpoint
  restore applies unmodified).
- **Apple //e ROMs** — `342-0265-a.chr`, `342-0304-a.e10`, `342-0303-a.e8`,
  `341-0132-d.e12` (main driver), plus sub-device ROMs the Disk II controller
  (`341-0027-a.p5`, `d2fdc`) and the Mouse Card's MC68705 sub-CPU
  (`m68705p3` bootstrap) need — the latter two are not folded into
  `apple2ee`/`a2diskiing`/`a2mouse`'s own `-listxml` `<rom>` lists; found only
  by running the staging gate and reading its "NOT FOUND" lines (2026-09-08).
  ROM staging lives under `/data/assets-staging/apple2e/roms/`; the built
  binary installs to `/data/vms/streamhost/assets/apple2e/mame-native/`.

## Device set
- **Slot 4:** Apple II Mouse Card (`-sl4 mouse`) — the mouse ioports (below).
- **Slot 6:** Disk II NG controller (`-sl6 diskiing`, the driver's own
  default, set explicitly so a future MAME default change can never silently
  drop it).
- **Slot 7:** CFFA 2.0 (`-sl7 cffa2`, 65C02 firmware) — the ProDOS hard-disk
  volume boots from here (`-hard1 hive.hdv`); the //e scans slots 7→1, so a
  slot-7 hard disk wins over the empty slot-6 floppy.
- **Aux slot:** `ext80` (default, 128 KB) — 80-column card, required for
  AppleWorks' 80-column display.

## Boot volume (media stream)
`hive.hdv` is a 32 MB ProDOS-order raw-block image, composed by
`scripts/build-guests/tiles/apple2e.sh` with `a2kit` from pinned Asimov-mirror
media:

| Content | Source image | SHA-256 |
|---|---|---|
| ProDOS 2.4.2 kernel + BASIC.SYSTEM | `masters/prodos/ProDOS_2_4_2.dsk` | `d1e6fab8d9a25acf6e10ffa15e4120a616898c0…` (full hash in the builder / `docs/lab/ASSETS-MANIFEST.md`) |
| AppleWorks 3.0 (`/HIVE/AW`) | `Appleworks30.2mg` | see `docs/lab/ASSETS-MANIFEST.md` |
| Dazzle Draw 1.2 (`/HIVE/DAZZLE`) | `Dazzle Draw v1.2 (Broderbund-1988).dsk` | see `docs/lab/ASSETS-MANIFEST.md` |

ProDOS 2.4.2 (John Brooks) was picked over Apple's own 2.0.3 because it
already carries `BASIC.SYSTEM`, the program ProDOS auto-boots into, which in
turn auto-runs a root-level Applesoft program named `STARTUP` — the Apple
II's `AUTOEXEC.BAT`. Exact file lists and every sha256/size are in
`scripts/build-guests/tiles/apple2e.sh` and `docs/lab/ASSETS-MANIFEST.md`.

**Angry Birds is NOT staged.** 8-Bit Shack's free 2023 download is gone (the
site now sells it for $35); the builder carries `ANGRYBIRDS_DSK_URL` /
`ANGRYBIRDS_DSK_SHA256` hooks and a `@BIRDS@` token in `STARTUP.bas` that the
build substitutes with `1`/`0` — at `0` the `[3]` menu line, key and prompt
digit all disappear rather than advertise a missing entry. See
`docs/lab/APPLE2E-WAVE.md` for the open item.

## The STARTUP menu (`scripts/build-guests/assets/apple2e/STARTUP.bas`)
A tokenized Applesoft program (loads at $0801), the Apple II's version of the
FreeDOS station's `MENU.BAT`: `HOME`, a boxed 40-column list, `GET K$`, and
per choice `PRINT CHR$(4);"PREFIX /HIVE/AW"` then
`PRINT CHR$(4);"-APLWORKS.SYSTEM"` (the `-` command runs SYS/BIN/BAS files).
Choices: **[1]** AppleWorks 3.0, **[2]** Dazzle Draw 1.2, **[B]** BASIC
prompt (`RUN STARTUP` returns to the menu). Reset (relaunch) always lands
back on the menu.

## Curated metadata (for the UI placard)
- **Year:** **1985** (Apple //e enhanced).
- **Lineage:** Apple II / ProDOS. MOS 65C02 @ 1 MHz, 128 KB.
- **One line:** *"The Apple II most people actually used: ProDOS, a
  40-column boot menu, AppleWorks in 80 columns and Dazzle Draw in double
  hi-res on a 128 KB //e."*
- **Iconic era software:** AppleWorks, Dazzle Draw, Applesoft BASIC.
- **Current archetype:** `beige-tower-crt`.

## Ports (assigned)
- streamhost UDP (WebTransport): **54185** (slot 185).
- No SSH/exec port and no QMP — host-native, no guest OS to reach.
- UI web port / VMID: **185**.

## Keyboard
The //e's keyboard is its own hardware encoder chip, **not** a CPU-scanned
matrix like `mpf2`'s — so unlike `mpf2`, `MAME_CTL_KEY_EXCL` is not expected
to be required, and the live proof agrees. Pacing is the fleet default:

- **`SH_KEY_MIN_HOLD_MS=40`**, **`SH_KEY_MIN_GAP_MS=40`** — not `mpf2`'s
  bisected 32/32; this driver's own hardware key encoder tolerates the
  fleet-floor pacing.

MEASURED on a live rig 2026-09-08 (golden stream): 40/40 ms with no
`MAME_CTL_KEY_EXCL` drives the entire visitor path with no dropped or
duplicated character — the menu selector, AppleWorks' one-time
`GETTING STARTED` date prompt (`Type today's date or press Return:`,
pre-filled `4/08/11`; Return reaches the Main Menu), and Dazzle Draw's title
screen (Space) and launcher panel (`Input Device: Mouse` / `File System:
Professional File`; Return reaches the canvas with the File/Tools/Edit/
Goodies/Undo bar). Rollover/overlap is not stress-tested.

**Until 2026-10-04 the keymap had no Shift, no Control and no Apple keys.**
`apple2e.keymap` was generated from a `KEYDUMP` filtered to the matrix ports
`:X0`..`:X8`; the modifiers live on `:keyb_special` (`Left Shift`, `Right
Shift`, `Control`, `Caps Lock`, `Open Apple`, `Solid Apple`, `RESET`), so the
daemon counted every Shift edge as `unmapped` and the //e never saw one. Every
shifted character a visitor or a typist sent arrived unshifted: `print
6502*2` came out as `PRINT 650282`, and a REM holding
`!@#$%^&*()_+` listed as `1234567890-=`. Letters looked right only because the
//e boots with CAPS LOCK down. The keymap is now regenerated over every port
(`mame-keymap.py <sock> --tags :`): Left/Right Shift, Control (so Ctrl-C stops
a running program), Open/Solid Apple on Left/Right Alt (AppleWorks' commands),
Caps Lock, and RESET on F12. With Shift mapped, the old binary typed a
10-line listing with 110 shifted characters exactly at 120 ms per character.
It was the keymap, not timing, that the earlier "`*` arrives as `8`" report
had seen.

**Modifier lead `SH_KEY_MOD_LEAD_MS=10`.** The //e's own encoder reads Shift
when it latches a key, so it never lost one to timing on the old binary. It
gets the fleet's 10 ms lead anyway (`../TYPE-IN-EDITOR.md`, "Shifted
characters"). It needs the module from 2026-10-04 that keeps the ordering
barriers on whenever a lead is set. With the first build of the lead, which
kept them only under EXCL, Shift's release overtook the deferred key and `(`
landed as `9`.

**Exclusive scan after all: `MAME_CTL_KEY_EXCL=:X` (2026-10-04).** The
type-in editor sends one character per `perCharMs`, but on the live station
its keys reached the daemon in bunches whenever the browser's timer slipped:
`[key-tel mamesock] recv` (`SH_INPUT_TELEMETRY=1`) put 7 of 482 presses within
0 to 6 ms of the one before. Without EXCL the module then had two different
keys down at once, and the //e's encoder reported them in its own scan order.
The live editor typed `GUESS` as `UGESS`, `"Y" THEN` as `Y"T HEN`, and once
`":` as `";`. On a rig, a listing with every second character sent together
with the one before swapped every such pair without EXCL (2 of 2 runs) and
typed exactly with `:X` (2 of 2). With EXCL the stress listing and all three
examples typed exactly again, twice each. `:X` matches the encoder's matrix
ports `:X0`..`:X8`; Shift, Control and the Apple keys live on `:keyb_special`
and stay exempt.

## Type-in editor

The //e is in the editor (`typeIn`: `applesoft`, `unshifted`, `perCharMs`
120). The ProDOS menu is in the way, so the `hint` asks the visitor to press
**B** first ("Press B on the boot menu for the Applesoft ] prompt first."). B
leaves `STARTUP` in memory, and the editor's `NEW` clears it before a listing.
CAPS LOCK is down at power-on, so every letter arrives upper case whichever
way it is sent, and lower case inside a string is out of reach (as on the
Oric and the BBC).

`registry/examples/apple2e/` holds three original Applesoft programs:
*Hi-res starburst* (HGR, HCOLOR, HPLOT ... TO: 126 coloured lines from the
centre; its closing text is `VTAB 22` first, because `HOME` homes the cursor
to the top of the text page, which the hi-res picture covers), *Prime checker*
(INPUT, then a trial division; 0 stops) and *Guess my letter* (GET: earlier or
later in the alphabet until you hit it). The manuals
are Apple's IIe Owner's Manual (1983) and the Applesoft BASIC Programmer's
Reference Manual, volumes 1 and 2, for the //e, both on archive.org.

## Pointer: absolute, written into the mouse card's own MCU

The mouse card counts an 8-bit axis, and the guest loses counts on the way, so
driving it by counts drifted: the first lap of five targets landed within 6 px,
the third up to 39 px towards the bottom left. Four corrections to the
count-driven route (`mame-ctlsock-move-step-cap`, `-open-loop-gain`,
`-home-drain`, `-count-carry`) fixed real errors and could not fix that one.
They are still in the binary; this station no longer uses them.

The way out is the position itself. What a program reads in the slot-4 screen
holes (`$47C`/`$57C`, `$4FC`/`$5FC`) is an output that the card's firmware
rewrites on every `ReadMouse`. The authority is the card's own MC68705:

| MCU RAM | Meaning |
|---|---|
| `$40..$43` | position: X high, Y high, X low, Y low |
| `$4B..$4E` | upper clamp in the same layout; Dazzle Draw sets 556,379 |

`MAME_CTL_ABS_RAM=cpu=:sl4:mouse:a2mse_mcu,pts=0x40,order=split,idle=0x3f3-0x472`
(`mame-ctlsock-abs-ram.patch` + `mame-ctlsock-abs-ram-split.patch`) writes those
four bytes for every `MOVEA`. No counts are issued, so nothing can be lost.
`idle` is the firmware's main loop, the only code in which a write is safe:
`ReadMouse` (`$473..$4D9`) hands X low and X high out as two handshaked bytes,
and a write between them drew a stray dab 140 px off the line. A move outside
the loop waits for the next drain pass, and a button behind it waits with it.
Dazzle Draw works in 560x384 units over the whole 1024x768 surface; the fixture's
`MAME_CTL_ABS_RECT=0,0,1019,760` and `MAME_CTL_ABS_GEOM=557x380` are that scale
cut at the clamp, so a write never passes it. The button is still the card's
ioport.

Derived with the module's probe verbs: `MOVEP` the mouse, `PEEK` the MCU's 128
bytes, keep the bytes that follow; then `POKEB` them and look for the arrow.

MEASURED 2026-12-27 on a rig from the golden, the arrow located in the
framebuffer: five targets, three laps with 200 random moves between them: 0 to 1 px across and 2 to 4 px down on every lap (the constant is the arrow's own first row), no drift. Twelve strokes crossing X=256 four times each left no stray dab, and twelve quick taps after long jumps each landed where they were aimed.

Dazzle Draw starts with no tool in hand: hold the button on Tools, pull down to
Paint Brush, let go, then draw. Right after a tool or a colour is chosen it
needs about half a second before it takes a stroke.

Only a program that uses the mouse card reacts. The menu, AppleWorks and BASIC
are keyboard programs, and moving the mouse over them changes nothing.

## Reset / checkpoint
`SH_RESET_MODE=relaunch`, restoring the MAME savestate at
`sta/apple2ee/golden.sta`. `apple2ee` has `MACHINE_SUPPORTS_SAVE`
(`MAME_NATIVE_CHECKPOINT=1` kept — the shared launcher's checkpoint restore
needs no per-station patching here, unlike `mpf2`). MEASURED 2026-09-08:
cold boot reaches the menu in **2.53–2.64 s** (5 runs); the golden savestate
restore lands in **0.52 s**; `SAVEST` itself takes **9 ms** and produces a
**26,800-byte** file. The restore was proven frame-identical to the cold-boot
menu twice: in-process (`LOADST` after dirtying the screen with `[B]`) and
across a relaunch with `-state golden`. The menu's Applesoft `GET` cursor
blinks, so a frame-settle rule watching this scene must accept a set of two
signatures, not a single still frame.

## Fresh media per start (2026-10-05)

The station mounts per-start COPIES of immutable templates
(`MAME_NATIVE_DISK_TEMPLATE`, mode 444, never handed to MAME): MAME opens its
media read-write, and before this a visitor's saved file landed in the shared
asset and outlived Restore. A start copies `assets/apple2e/media/hive.hdv` to
`stations/apple2e/media/`. Restore stays the in-process `LOADST golden`, but
LOADST restores CPU, RAM and device registers, not media (a floppy's track
data lives in the drive's memory, a hard disk is the file), so the Restore
path pauses MAME, has the launcher's companion `media-hook.sh` (emitted as an
aux file, a Lua hook entering through `-pluginspath`) unload, re-copy and
reload every image, then LOADSTs and resumes. Without the armed hook a Restore
takes the service restart, which copies fresh media at its start: never a
plain LOADST. Mechanism: `streamhost/stations/mame-native/x11-runtime.sh` and
`media-hook.sh`.

**Drift found and repaired.** The live `hive.hdv` (sha256 `63211371…`, last
written 2026-09-08 09:03 UTC, 1 h 40 min after `golden.sta`) differed from the
golden stream's documented build `0a5a4997…` by exactly two guest writes: a 16
KB Dazzle Draw picture `/DAZZLE/ART` (33 blocks, no ProDOS date: written in
the emulator, the pointer work's), and AppleWorks' own rewrite of `/AW/SEG.ER`
(it stores the date typed at its start-up, so every AppleWorks launch writes
the disk). Reverting those two writes reproduces
`0a5a4997ba64bb2d5761260540c86a56761992b65c95fc7f0757f6be3970a8f6` byte for
byte, so that image is the template now; the drifted one is kept as
`hive.hdv.pre-mediareset-20261005` (catalog diff and the reconstruction
scripts in the evidence dir).

**Proof.** Rig: `SAVE KHPROOF` (CAT lists it, `<NO DATE>`), Restore 353 ms,
CAT shows 1125 blocks and no KHPROOF, image hash `0a5a4997…`, the restored
frame pixel-identical to the golden apart from the GET cursor's blink phase.
Live through the real SPA: the starburst example typed and ran, a visitor
`SAVE KHLIVE` was listed, the visitor's Restore answered in 0.9 s, and CAT
afterwards had no KHLIVE.

Evidence:
`/data/vms/streamhost/stations/apple2e/evidence/media-reset-2026-10-05/` (rig
frames and live frames). Rollback: `station.env.pre-mediareset-20261005` and
`x11-runtime.sh.pre-mediareset-20261005` in the station dir.

## Standby
Same contract as every converted station: the launcher freezes MAME once the
scene has painted; the daemon sends `SIGSTOP` after an idle grace and
`SIGCONT` unconditionally on the first session. `SH_IDLE_PAUSE_SECS=60`,
scoped by `SH_IDLE_PAUSE_PROC_MATCH=assets/apple2e/mame-native` so a deploy
never signals the wrong MAME process.

## Build status (2026-09-08)
- Live: registered VMID 185, UDP 54185, slot 185; `lifecycle: production`,
  `enabled: true`. Host-native from day one (Rule 13) — no bridge kiosk was
  ever built for this station.
- Keyboard: verified on the live rig, fleet-floor 40/40 ms pacing, whole
  visitor path (menu → AppleWorks → Dazzle Draw → BASIC → reset), no
  dropped/duplicated characters.
- Pointer: absolute since 2026-12-27 (above); Dazzle Draw draws.
- Angry Birds: gated out of the menu pending a reachable disk-image source
  (see `docs/lab/APPLE2E-WAVE.md`).
