# zxspectrum — Sinclair ZX Spectrum 48K (1982)

**Status: LIVE production streamhost station** (slot 127, UDP 54127, VMID 230,
kiosk SSH 5830). Emulator-in-captured-Linux **kiosk** in the family of
c64 / apple2 / atarist / amiga / mpf2 / vic20 / plus4 — see
[`streamhost/docs/BRIDGE.md`](../../streamhost/docs/BRIDGE.md).

Builder: [`scripts/build-guests/tiles/zxspectrum.sh`](../../scripts/build-guests/tiles/zxspectrum.sh)
(`--force` rebuilds the overlay from scratch; the whole thing is automated).

## What the exhibit is

A captured Debian 12 kiosk running **Debian's own MAME 0.251** (`spectrum`
driver, `-bios en`) emulating a 48K ZX Spectrum. streamhost captures the Linux
framebuffer and the AC97 audio, exactly like every other kiosk. The station
rests on the machine's untouched power-on screen: the whole raster in the
Spectrum's non-bright white, with `© 1982 Sinclair Research Ltd` in black along
the bottom, and no cursor until a key is pressed.

| | |
|---|---|
| Machine | Zilog Z80A @ 3.5 MHz, 48 KB RAM, 16 KB ROM, Ferranti ULA |
| Raster | 352×296 including border, 50.080128 Hz (MAME `-listxml spectrum`) |
| Sound | 1-bit beeper → ALSA → AC97 → streamhost |
| Input | keyboard only; **no pointing device was ever made for this machine** |
| Reset | `loadvm` of the internal `golden` checkpoint |

## Media, and why it may be fetched

| Artifact | Pin |
|---|---|
| `spectrum-roms_20081224-5_all.deb` | sha256 `8d25dd300a0c86b4459e152de3bc657dca894b167e6a6419eb195d9669bfe950`, 202 748 B, from `deb.debian.org/debian/pool/non-free/s/spectrum-roms/` |
| `48.rom` extracted from it | sha1 `5ea7c2b824672e914525d1d5c419d71b84a426a2`, sha256 `d55daa439b673b0e3f5897f99ac37ecb45f974d1862b4dadb85dec34af99cb42`, 16 384 B |
| MAME | `mame 0.251+dfsg.1-1`, installed with apt inside the guest |

`usr/share/doc/spectrum-roms/copyright` inside that package quotes Cliff Lawson
of Amstrad plc's 1999 posting verbatim: *"Amstrad are happy for emulator writers
to include images of our copyrighted code as long as the (c)opyright messages
are not altered"*, with the conditions that nobody charges for the ROM code and
that it is used with an emulator rather than real hardware. This exhibit
satisfies both, and honours the first one visibly: the idle screen **is** the
unaltered copyright message. Licence class **freely-fetchable-pinned**;
`48.rom` is byte-identical to MAME's `spectrum.rom`. **The bits are never
committed** — only the URL and the hashes, in
[`docs/lab/ASSETS-MANIFEST.md`](../lab/ASSETS-MANIFEST.md) and
[`check-assets.sh`](../../scripts/build-guests/check-assets.sh).

## Traps this add paid for

### 1. `-verifyroms` says the romset is bad, and it is lying

```
$ mame -rompath /opt/zxspectrum/roms -verifyroms spectrum
spectrum    : 48e.rom (16384 bytes) - NOT FOUND
… 30 more …
romset spectrum is bad
```

The `spectrum` driver declares **thirty-one alternative BIOS entries** —
Spanish, prototype, DiagROM, BusySoft, GOSH Wonderful and so on — and
`-verifyroms` demands every one. The station pins exactly one (`-bios en`), so the
gate in the builder is the **sha1 of that entry, read out of `mame -listxml
spectrum` from the binary being shipped**. A MAME upgrade that renames or
re-hashes the ROM fails the build instead of passing quietly.


### 2. Keyword entry: the exhibit, and the reason a naive type-in is garbage

At the start of a BASIC line the cursor is in **K mode**, where one keypress
enters an entire token. Typing `p`,`r`,`i`,`n`,`t` gives `PRINT RINT`, not
`PRINT`. So the demo listing and the type-in editor never type ASCII letter by
letter here: they carry an ordinary listing (`10 BORDER 1`) through the
**keyword transcoder** (`spa/src/ui/typein/keywordEntry.ts`), which tracks the
cursor mode the ROM will be in and presses what a person would — `b` for BORDER
at the K cursor, SYMBOL SHIFT chords for symbols and L-mode keywords, CAPS +
SYMBOL (E mode) for functions and the colour statements. Its key table is
generated from this station's keymap. The design, the ROM quirks it models (a
`:` inside a REM still returns the cursor to K) and the measured pacing are in
[`docs/TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#the-keyword-transcoder-zxspectrum-zx81).

### 3. The 40-key matrix has no punctuation at all

Every symbol on a Spectrum is SYMBOL SHIFT plus a letter or digit (`"` is
SYMBOL SHIFT + P, `;` is + O, `=` is + L …), every editing key is CAPS SHIFT
plus a digit, and the cursor arrows live on 5/6/7/8. MAME maps CAPS SHIFT to
host **left** shift and SYMBOL SHIFT to host **right** shift, while the UI's
`typeText()` only ever sends US scancodes with left shift, so plain ASCII typing
can never produce a quote on this machine. The keyword transcoder sends chords
instead (`typeChord`, right shift included). For a visitor's own keys the
affordance is the UI's `zxspectrum` keyboard profile
([`spa/src/ui/keyboard/keyboardProfiles.ts`](../../spa/src/ui/keyboard/keyboardProfiles.ts)),
which carries both shifts as latches plus the symbol chords, EXTENDED MODE
(both shifts at once) and the four real cursor keys.

**MAME's `-natural` was measured as the alternative and rejected.** It does
synthesise the SYMBOL SHIFT chords — `10 p"hello"` came out as
`10 PRINT "helo"` — but it merges repeated characters: the doubled `l`
disappeared at 150/150 ms pacing and only survived at 250/250. A silently
missing letter is a worse exhibit than a missing quote, and the on-screen
keyboard solves the quote properly.

### 4. A kiosk MAME can be born DEAF, and a checkpoint can capture it

The first checkpoint of this station was pixel-perfect and completely unusable: after
`loadvm`, the emulated machine ignored every key. What was measured:

- `xev -id <MAME's window>` **received** the KeyPress/KeyRelease pairs, X's
  input focus was MAME's window, and the guest's `i8042` interrupt count in
  `/proc/interrupts` rose by exactly two per key — so QEMU, the guest kernel and
  X were all fine;
- MAME ignored its own UI too (`scroll_lock` + `Tab` produced no menu), while
  burning 143% CPU;
- restarting the kiosk (`systemctl restart getty@tty1`) cured it instantly —
  `10 b2` then rendered `10 BORDER 2`;
- `savevm`/`loadvm` is **not** the cause and **not** a cure: an instance proved
  live before `savevm` was still live after `loadvm` (typing `0` appended to
  `10 BORDER 2` → `10 BORDER 20`), and a deaf one stayed deaf across the same
  round trip.

It is a start-up race in the SDL/X focus handshake and it appears in no log. The
builder therefore gates the capture on a **behavioural** predicate, not a pixel
one: type, require the frame to move, then MAME-soft-reset back to a
**byte-identical** power-on screen and only then `savevm`. The soft reset is
`scroll_lock, F3, scroll_lock` (MAME disables UI keys while emulating a full
keyboard, hence the toggle sandwich); on this machine the ROM re-enters at
0x0000 and runs NEW, so the frame afterwards hashes identically to a cold boot —
unlike mpf2, where F3 is warm enough that the Apple-family ROM skips its banner.
After the capture the builder types into the **restored** scene as well, because
"restores a picture" and "restores a machine you can type on" are different
claims and this station has already failed the second one once.

### 5. Key pacing: 200/200, not the frame-derived 40/40

The frame period is 19.97 ms, so the playbook's two-frame floor would be 40/40.
Both of the following push it far higher, measured 2026-08-09:

- **MAME does not reach real time in this guest.** `-video none -sound none
  -str 10` reported **91.7%** with nothing else running, **68.9%** with the
  kiosk also up, and only 148% unthrottled. Wall milliseconds buy fewer emulated
  frames than the arithmetic assumes, and the shortfall tracks host load (labhost
  was at load 77 on 16 cores during these runs).
- **Repeated characters are the worst case**, and Spectrum listings are full of
  them. The ROM's LAST-K debounce only accepts the same key twice if it sees a
  "no key pressed" scan in between, so the *release* has to survive a frame.
  Typing `1122334455` with explicit QMP press/release pairs:

  | hold/gap | of 10 characters |
  |---|---|
  | 80/80 | 2 of the 5 doubles collapsed |
  | 120/120 | 7 |
  | 160/160 | 8 |
  | 200/200 | 9–10 |
  | 250/250 | 10, repeatedly |

  A non-repeating 20-character line lost 1 character at 80/80 and none at
  200/200.

Re-measured properly on a **sandbox clone of this station's own checkpoint** with
[`scripts/dev/emu-key-pacing-bisect.py`](../../scripts/dev/emu-key-pacing-bisect.py)
(this add added its `PACE_GRID` and `PACE_SETTLE_S` knobs, and fixed its
relative-`out_dir` bug — `screendump` runs in QEMU's cwd, not the harness's).
Line: `1122334455667788 abcdefghijklmnopqrstuvw`, eight doubled digits and
twenty-three distinct letters, three trials per pacing, labhost at load ~40–55:

| hold/gap | corrupted lines | what was lost |
|---|---|---|
| 80/80 | 3 of 3 | 7 of the 8 doubles collapsed; **all 23 letters landed** |
| 120/120 | 3 of 3 | |
| 200/200 | 1 of 3 | one doubled digit |
| 250/250 | 2 of 3 | one doubled digit |

**The curve flattens after ~200 ms and never reaches zero.** The residual loss
is a host-scheduling stall, not frame quantisation, so another 100 ms per key
buys nothing measurable and makes every type-in half as fast again. Hence
200/200 — and the registry `demoProgram` is written with **no repeated
character in any line**, so the exhibit's own listing never depends on the one
case that could still drop a keystroke. (That table was measured on the bridge
tile's QMP path. On the host-native station the ctlsock module paces each key
in emulated time, and the 2026-10-04 transcoder runs typed doubled digits such
as `128,88` without a loss across several hundred chords.)

Shipped: `SH_KEY_MIN_HOLD_MS=200`, `SH_KEY_MIN_GAP_MS=200`, and
`demoProgram.perCharMs=400` to match (`validate_demo_pacing` enforces the
relation).

### 6. Cold boot can take three minutes under load

On the first boot of a fresh overlay, `xinit` sat in *"waiting for X server to
begin accepting connections"* for about three minutes before the kiosk appeared.
The readiness predicate polls for 180 s and the builder tolerates it; do not
mistake it for a dead station.

## Verification

Framebuffer evidence lives in `/data/vms/streamhost/stations/zxspectrum/evidence/`:
`pristine-attempt1.png` (cold boot), `keyboard-keyword-border.png` (one keypress
→ `BORDER`), `ready-before-golden.png` (byte-identical pristine screen that was
captured), `golden-restored.png`, `keyboard-after-restore.png`, and
`golden-restored-after-keyboard.png`.

```bash
ssh lab 'labctl shot zxspectrum /tmp/zxspectrum.png'
ssh lab 'labctl exec zxspectrum "free -m; pgrep -a mame"'
curl -ksS -X POST https://192.0.2.10:8443/restore/zxspectrum
```

Guest memory with the kiosk up: **~320 MB MemAvailable of 708 MB** — the station
runs on `-m 768`, the smallest of any kiosk.

## Shifted characters: the modifier lead (2026-10-04)

`SH_KEY_MOD_LEAD_MS=10` in the station fixture. The `ctlsock` module holds a
key press until the CAPS SHIFT or SYMBOL SHIFT edge in front of it has been in
the matrix for 10 emulated ms, so the ROM's scan sees the shift before the key
it modifies. The 48K ROM reads the whole matrix in one pass per frame, and no
chord was ever lost here on the old engine (0 in 60 in the 2026-10-04 survey).
It gets the fleet's 10 ms anyway, five times the largest threshold measured on
a MAME machine ([`../TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#shifted-characters-the-modifier-lead)).
A chord costs at most 10 ms more, so `typeIn.perCharMs` and the demo went from
400 to 410 ms (+2.5 %): the validator holds them to HOLD 200 + max(GAP 200,
LEAD) + LEAD.

**Proof (2026-10-04, a rig of this station's own binary and cold boot).** Keys
went through a sandbox daemon, as the editor's own chord stream
(`typeListing()` replayed by `key-burst-proof.mjs --edges`), with the rig at
1.00x real time. A 16-line listing dense in SYMBOL and CAPS SHIFT chords
(`"A+B*C:D(E)$!";1+2*3` on every line) LISTed pixel-identical to a slow
reference in 2 of 2 runs. All three examples typed exactly, twice each. The
cold-boot screen is pixel-identical under the new binary, and the savestate
signature is unchanged (`1706c707`, 905 entries; the station cold-boots,
`MAME_NATIVE_CHECKPOINT=0`). **Live since 2026-10-04.** The real editor typed
*Colour web*; LIST (K) was exact, RUN drew the web (`0 OK, 70:1`), and Restore
to golden brought back the 1982 power-on screen. Rollback:
`assets/zxspectrum/mame-native/spectrum.pre-shiftlead-20261004` and
`station.env.pre-shiftlead-20261004`. Evidence:
`/data/vms/streamhost/stations/zxspectrum/evidence/shift-lead-2026-10-04/`.

## Rollback

The checkpoint lives *inside* `overlay.qcow2`; never delete or recreate that file by
hand. To rebuild from the frozen seed:
`ssh lab 'systemctl stop streamhost@zxspectrum && bash /path/to/zxspectrum.sh --force'`.
Any change to the launcher, to the X geometry or to the MAME argv invalidates
the checkpoint and requires a recapture.

## The programs on the disk

An Opus Discovery disk unit is attached (MAME `-exp opus`), and its disk holds Tasword Two (Tasman, 1983)
and The Artist (Softechnics, 1985), a drawing program. On a machine that was just switched on, `RUN` loads
the file `run`, a small menu: `1` opens Tasword, `2` The Artist. The start screen is unchanged. Each start gets a fresh copy of the disk.

MAME's Interface 1 has no working Microdrive, and a visitor cannot press Play on a cassette recorder;
the Discovery is the disk system for which MAME has all the parts.

| Artifact | sha256 |
|---|---|
| `opus-22.rom`, from `spectrum_opus.zip` in archive.org's `MAME_0.224_ROMs_merged` | `0a658b83257db99370f086f8ec57a5c9108ffc846e6fe567f262b63befc85dc9` |
| `Tasword 2 (1983)(Tasman Software).tap`, archive.org `Sinclair_ZX_Spectrum_TOSEC_2012_04_23` | `e9c7159c2319ef1c31059879635f37d99e681567e3731b2d9042ca88df9dcec0` |
| `Artist, The (1985)(Softechnics).tzx`, the same TOSEC set | `29071f39fa4804be948ca72ee9b2b8e379d7c747c204568ff41ef00cf11ee94f` |
| `apps-blank.opd`: an empty 180 KB disk (184 320 bytes of E5h) after `FORMAT 1;"apps"` on this machine | `329f2a3d559b689b0624e3feb3c8808d8206ce8a1da8be4a3129e4e94226fa2b` |
| `apps.opd`, the composed disk | `b0e14d79722dd9f8494a03b9724f3e11a664029fc2033c8e3fa6aeb88637ec6f` |

Rebuild: `scripts/build-guests/tiles/zxspectrum-disk.py <apps-blank.opd> <tasword.tap> <artist.tzx> apps.opd`, then
install it as `/data/vms/streamhost/assets/zxspectrum/media/apps.opd` with mode 444. The BASIC parts of
both programs get disk commands instead of tape commands, as Tasword's manual told Microdrive owners to do.

- A directory entry counts blocks from the sector **after** the boot sector: block 7 is image sector 8.
  One sector off gives `8 End of file` although `CAT 1` looks right.
- The Artist: Q, S, R and T move the pen up, down, left and right, and Space brings the cross to the pen.
  SYMBOL SHIFT pressed alone changes the bottom menu: tools, then shapes, then colours. Line, box and
  circle go from the cross to the pen.
- The Artist draws freehand while C is held with a direction key. That does not work here:
  `MAME_CTL_KEY_EXCL=:LINE` lets one key of the matrix down at a time, and the program does not follow
  the arrow keys (the Kempston port) reliably.
- The Art Studio (Rainbird, 1985) asks for its Lenslok lens at the start, so the copies with that
  protection are no use to a visitor.
