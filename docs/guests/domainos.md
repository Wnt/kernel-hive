# Apollo DN3500 (1989) — Domain/OS SR10.4.1 Display Manager station (:54192)

**Guest:** a **host-native** MAME 0.276 station — the daemon runs the emulator
directly on the host (drawshm frames, ctlsock keys), no bridge VM, no QMP.
MAME's **`dn3500`** driver (`src/mame/apollo/apollo.cpp`) emulates an
**Apollo DN3500** (Motorola MC68030 @ 25 MHz, 16 MB RAM, 8-plane colour), a
1989 engineering workstation running **Domain/OS SR10.4.1**, Apollo's own
UNIX-derived, distributed, single-level-store operating system. See
**`docs/guests/samcoupe.md`** and **`docs/guests/apple2e.md`** for the
host-native MAME shape this station follows (device set, ctlsock keyboard,
`SAVEST`/`LOADST` checkpointing) — `domainos` differs from both in one large
way: it has no boot-menu program of its own, and the exhibit is the vendor's
own **Display Manager**, driven by function keys, not a typed command.

**The Machine:** Domain/OS's Display Manager (DM) has no overlapping-window
manager — function keys ARE the
interaction. `F1` opens a `Command:` bar at the bottom of the screen where a
visitor can start a shell pad (`cp /com/sh`) or a live process display
(`cp /com/pst`); `F11` aborts back to input; `F6` clears the command line;
other keys (Home/End/MENU/the numpad/F2–F5/F9/F10) move, grow, pop, close and
reprompt panes and will rearrange whatever scene is on screen.

**Build scripts:** `scripts/build-guests/emulators/native.d/domainos.sh`
builds the host-native `dn3500` MAME binary, pinned to **MAME 0.276**
(commit `758c8a169a44f0ce3abfd28e8b5c44cc49148eba`) rather than the fleet's
0.289 pin — see §Traps; `scripts/build-guests/tiles/domainos.sh` stages the
boot ROMs and the winchester image.

**Station dir (host, staged):** `/data/vms/streamhost/stations/domainos/` —
`ctl.sock`, `domainos.keymap`, `station.env.fixture`,
`sta/dn3500/golden.sta` (the savestate reset restores, once captured — see
§Checkpoint).

## License / provenance
- **MAME `dn3500`** — emulation driver in `src/mame/apollo/apollo.cpp`,
  GPLv2 licensed. `grep -c 'save_item\|save_pointer' src/mame/apollo/*.cpp`
  is **0** in every file — the driver registers no save state of its own
  (see §Checkpoint for the two patches that add it).
- **Boot ROMs** — `3500_boot_12191_7.bin`, sha256
  `7f1028f990027eead992204003dc85a6f411484e8a851af677db5dbe4a630584`, plus
  the `3c505` EtherLink Plus set (`0729-12_a.3h`, `0729-62_a.3f`,
  `3000_3c505_010728-00.bin`, `3com.9h`, `apollo.9h`). Source:
  **bitsavers.org/bits/Apollo/firmware** (a User-Agent header is required by
  that host). `3c505-nw.bin` has no good dump known — expected, and it is
  why the station's every start raises MAME's startup warning panel (see
  §Traps).
- **Winchester image** — `domain_os_10.4.1.awd`, 348 701 760 bytes, sha256
  `9f9ae29c56e456e2520d9107ea2fc30eb8f0dae2d46f6475cc7aa3a92db1f917`, SR10.4.1,
  volume last recorded 2002-07-31, provided-by `andrew_warkentin` via the
  Virtual OS Museum (reference only, CC BY-NC-SA — facts read, no bits
  copied; this disk was sourced independently). The gallery is private; the
  image is never committed.
- **Credentials** — `user` / `-apollo-`, in gitignored `registry/local.env`,
  never in Git; reference only here as `guest/domainos`.

## Device set
All driver defaults, set explicitly: `-isa1 wdc` (OMTI 8621 ESDI/floppy
controller; `winchester1` is `-disk1 domain_os_10.4.1.awd`), `-isa2 ctape`
(Archive SC-499 tape, unattached), `-isa3 3c505` (3Com EtherLink Plus, the
`3c505-nw.bin` ROM missing — see §Traps).

## Published surface
`-view "Screen 0 Standard (4:3)"` — the ONLY view name honoured by the
drawshm capture target on this driver; the layout's own "XGA Screen
(1024x768)" name is not. MEASURED: the driver's default view snapshots at
**1024×844** (the raster plus a function-key legend strip along the bottom),
not the layout name's advertised 1024×768.

## §Keyboard
The Apollo keyboard is a **1200-baud serial device**, not a CPU-scanned
matrix — `MAME_CTL_KEY_EXCL` (the pacing knob the `samcoupe`/`apple2e`
matrix-scan stations depend on) does not apply here.

MEASURED, framebuffer-verified this session: **180 ms per key EDGE** is the
pacing that lands clean. At the module's default 80 ms, the Shift key lands
one character late — `echo Apollo DN3500 Domain/OS SR10.4.1` arrived as
`APollo dN#500 - dOmain/Os sr!0.4.1`. At ~180 ms per edge the same line typed
byte-perfect, twice.

**The keyboard answers as a US one; the station has no charMap (2026-10-05).**
At bring-up the shifted number row was measured as DEC-style (shift-2 `"`,
shift-8 `(`, the US `'` key `:`/`*`) and a charMap encoded that. On today's
binary that is wrong: typed slowly through it into the DM `Command:` bar,
`PRINT "A+B*C:D(E)$!";1+2*3` arrived as `PRINT @A+B"C'D*E($!@;1+2"3`
(2026-10-04). Re-derived on a rig of this station's binary and golden (F1, then
every US key bare and shifted at its US position, 2026-10-05): bare
`-=[];'`,./` and, where Shift landed, `_+"~>?!$^&(` all came out as on a US
board. So the charMap and `SH_KEY_MAP` are removed rather than rewritten, and
`keyboard.physical` stays off: the visitor's keys already reach the guest at
their US positions, which is right here. The same run lost Shift on about half
the shifted keys (`@` as `2`, `{` as `[`, `:` as `;`), the open Shift problem
under §Open, so `\` `|` `{` `}` `<` `@` `#` `%` `*` `)` were not seen as
themselves and are not proven either way. Evidence:
`/data/vms/streamhost/stations/domainos/evidence/physical-charmap-2026-10-05/`.

**The Apollo's own keys (2026-12-28).** On a double key the lower word is the plain
press and the upper one needs Shift: F1 is CMD and Shift+F1 opens a SHELL, F11 is
EXIT. `mame-apollo-kbd-mouse-keys.patch` gives the emulator what it had no field
for, and the keymap puts it on scancodes no PC key uses: F0 to F9 on `0x64` to
`0x6d`, DELETE on `0x6e`. The number pad types digits. Seen on the picture: the pad,
its Enter, DELETE, and `` \ | ` ~ ' " ! @ # ^ : [ ] ``. F0 to F9 do nothing until the
Display Manager is told what they mean: after `kd f1 es 'one' ke` F1 typed `one`, and
F9 likewise. `0x2b` is now the backslash key; before, it typed `#` and `'`.

MAME names Backspace, Tab and Return all `"Unnamed Key"` on this driver, so
the daemon's name-only KEY lookup sent Backspace for every Enter — fixed by
`mame-ctlsock-field-token.patch` plus the `name#KEYCODE_TOKEN` field specs in
`scripts/dev/mame-keymap.py` (see §Traps).

## §Pointer
Absolute since 2026-12-28. The visitor's place is stated as `MOVEA`, and the
ctlsock module sends mouse counts until the guest's own cursor is there. It takes
three things, all in the station's binary or fixture:

- **The mouse packets.** `apollo_kbd.cpp` read the mouse only outside
  compatibility mode, and Domain/OS never leaves that mode. The packet for it
  (`0xdf`, buttons, dx, dy) was already written and never sent;
  `mame-apollo-kbd-mouse-keys.patch` removes the gate. One packet each 50 ms: that
  is the 1200-baud line, not the emulator.
- **Where the cursor is.** The Display Manager keeps it in main memory, x then y,
  16-bit big-endian, at `0x119FA4` from the start of RAM. The number belongs to the
  golden: after a new disk or a cold boot, find it again. `SAVEST` with the cursor
  in six known places, unpack the files (32-byte header, then zlib) and look for the
  one word that follows; MAME keeps RAM as little-endian 32-bit words, so x reads
  at `0x119FA6`. `CUR` on the control socket shows what the module reads.
- **The acceleration.** u counts in a packet move the cursor u + u²/10 pixels.
  `MAME_CTL_ACCEL` (`mame-ctlsock-accel.patch`) sizes each step by the inverse. With
  the one learned gain the loop had before, the cursor ran from edge to edge.

Measured on the published picture, eleven targets: the arrow's tip is within 1 px,
except where the guest itself stops it (7 px from the left edge, 14 px from the
bottom). A move across the screen takes about half a second.

Left drag on a window's edge or corner resizes it. The middle button brings the
window to the front. The right button switched the pad's Hold mode on in the one
place it was tried.

## §Traps
Three walls this station cost, and their fixes:

1. **MAME must be pinned to `mame0276`** (commit
   `758c8a169a44f0ce3abfd28e8b5c44cc49148eba`) for this station specifically —
   the fleet's 0.289 pin hangs the DN3500's Normal-mode keyboard self-test.
   Every Normal boot on 0.289 is black forever, all four front-panel LEDs
   lit; pinned by sampling the 68030 PC, which spins at 0x67a2-0x67b2 with
   A0 = 0x10400 (the SIO), polling SIO status forever. Service mode works on
   0.289 because it skips the self-tests. `build-mame-native.sh` takes a
   per-station `NATIVE_MAME_TAG`/`NATIVE_MAME_BASE` override for exactly this
   case.
2. **The boot ROM's 14-day CALENDAR halt.** "More than 14 days have elapsed
   since the last shutdown..." halts the kernel; plain Returns do not
   advance it. Neither `libfaketime` (it stalls MAME's monotonic clock) nor
   an RTC patch pinning a fixed year (Domain/OS windowed 2011 as 1981 from
   the two-digit year) satisfies it. What works: boot ONCE in Service mode
   and run `EX CALENDAR`, answering `W`, `N`, `Y`; that disk then boots
   Normal mode to the Display Manager. A visible consequence remains open:
   the guest's clock reads a day in **2003**, which shows in the process
   display — a cosmetic item, not fixed this session.
3. **The MD prompt does baud recognition on the first Return.** Apollo's MD
   boot-monitor drops characters typed before it has synced; press Return
   two or three times (until the `MD7C REV 8.00` banner appears) before
   typing anything else.
4. **The startup warning panel PAUSES the machine.** With `3c505-nw.bin`
   missing (expected — no good dump is known, see §License), MAME raises its
   startup warning on every launch, and that panel pauses the emulated
   machine until a keypress a kiosk visitor never sends. Fixed by
   `skip_warnings 1` in `ui.ini` plus the skip-warnings patch.

## §Checkpoint
The `dn3500` driver ships registering **no** save state of its own
(`grep -c 'save_item\|save_pointer' src/mame/apollo/*.cpp` is 0 in every
file), so a stock `LOADST` restores CPU, RAM and the emulated clock (the
heartbeat `mtime` genuinely rewinds) but leaves the graphics device's image
memory untouched. The wave's `mame-apollo-savestate.patch` registers what the
driver does not: the graphics device's image memory and its CR/ROP/write-enable
registers and palette state, the keyboard's serial state machine and mouse
counters (without which the keyboard wedges after a restore), and the
machine-level DMA and CSR members.

`mame-apollo-savestate-devices.patch` (2026-12-28) adds what was still missing.
Until then every restore ended in a reboot: `cp /com/sh` from the golden brought
up `REBOOTING`, and an untouched machine reset itself a minute or two after it
came up. Two causes, both in the emulator:

- State that was never saved: the CPU control and status registers, the DMA page
  registers and address translation map, the DMA channels, the whole OMTI 8621
  disk controller, and the 68k core's FPU registers and instruction cache.
- `apollo_pic8259_slave_set_int_line` kept its last line level in a
  function-static variable, which no save state reaches. In a fresh process it
  disagreed with the restored interrupt controller, so the first disk interrupt
  was dropped. The guest's disk driver waited 16 s, gave up and crashed. The
  filter is gone.

A fresh golden alone did not help: with the old binary, a checkpoint and disk
taken in the same pause still reset in 4 of 5 restores. With the patch, three
restores of the shipped pair (two copies and the live station) opened a shell pad
and ran on, and the copies passed the old crash point. The save-state layout
changed, so the old golden does not load in the new binary, or the reverse.

**And the reset takes the SERVICE-RESTART path, not the fleet's fast
in-process `LOADST`** — `SH_MAME_RESET_INPROCESS=0` in the fixture, honoured
by `scripts/serve/reset-tile.sh`. The distinction is worth understanding
because it is not the one the patch was written for:

- An in-process `LOADST` **does** restore the machine. Measured by asking the
  guest rather than by looking: after a restore, a fresh `cp /com/pst` came
  back numbered `pad0003` again, its process list holding pad0000/pad0001/
  pad0003 and no pad0002, the Null Process time falling 198.572 → 127.539 and
  the guest clock rewinding 1:04:43 → 1:03:18 pm.
- It does **not** repaint. `apollo_v.cpp`'s `screen_update()` copies
  `m_image_memory` into the bitmap only when `m_update_flag` is set, and a
  restore faithfully brings that flag back as it was — so a window opened
  after the save was still on the glass afterwards, `fbdiff` bbox byte-identical
  before and after the restore (407 829 px both ways).
- A **fresh process** starts with a blank framebuffer and paints the restored
  state in full, which is why launching with `-state golden` looks right.

So the station restarts its service to reset: ~16 s (10 s for `ExecStop` to
give up on a SIGTERM this binary ignores, then SIGKILL and relaunch) instead
of ~0.4 s. Correctness wins. Remove the opt-out when the driver repaints
after a restore — not before.

- Golden savestate: the DM desktop, logged in, with the shell pads and the
  process display open (the scene in `registry/posters/domainos.md`'s hero).
- File: `sta/dn3500/golden.sta`, 5 149 152 bytes (2026-12-28), staged at
  `/data/vms/streamhost/stations/domainos/sta/dn3500/golden.sta`. It pairs
  with `cfg/dn3500.cfg` (Normal mode), `nvram/`, and the post-CALENDAR
  `media/domainos-station.awd` — **one combination**, per AGENTS.md rule 6. Disk
  and savestate were taken in the same `PAUSE` of the same process. The replaced
  binary, disk, golden, cfg and nvram are in
  `/data/vms/streamhost/assets/domainos/pre-20261228-reset-fix/`, with checksums.
- To take a new one: run `EX CALENDAR` in Service mode, then cold-boot in Normal
  mode in a second process **within the same clock hour**, or the kernel halts on
  a slow calendar. Log in, set the scene, `PAUSE`, copy the disk, `SAVEST`.
- Restore proof: a fresh process launched `-state golden` paints the desktop
  within a few seconds of start (`rig2/r0-fromstate.png`); in-process `LOADST`
  acks in 130-131 ms and restores the machine, with the repaint caveat above.
- Cold boot → DM settled, for comparison: ~135-165 s to the `login:` bar plus
  ~30 s for the login, i.e. roughly 3 minutes — which is why the checkpoint
  exists at all.

## §Stage menu
Two registry `launchers` (2026-12-28): `F1`, then `cp /com/sh` or `cp /com/pst`,
then Return. They replace a `demoProgram` that typed the same lines without
`F1`, into a read-only pad, and so did nothing.

## §Open
- **Shift and overlapping keys (2026-10-04, not fixed).** With `F1` first and
  the typists' shape (Shift and its key back to back), the old binary and a
  build with a 10 ms modifier lead both lost Shift on many characters
  (`PRINT` as `priNT`/`PrinT`, `*` as `8`). Keys pressed while the previous
  one is still down reorder: `the quick brown fox` arrived as `the quick rbwon
  fox ujpms`. The rigs ran at 0.66 to 0.79 of real time against the live
  station's 0.838, below its own speed, so these runs do not measure the lead.
  Nothing was shipped: the live binary and env are unchanged. Evidence:
  `/data/vms/streamhost/stations/domainos/evidence/shift-lead-2026-10-04/`.
- **No charMap**: the keyboard answers as a US one (§Keyboard).
- **`labctl type` does not reach this guest**: its text goes in as one `POST`,
  and nothing arrives. Single key edges (`KEY`, as the daemon sends them) work.
- **Clock, and the disk's shelf life**: the guest's calendar reads a day in 2003
  (a side effect of the CALENDAR-halt fix in §Traps) and shows in the process
  display — cosmetic. What is not cosmetic is that a composed disk's CALENDAR
  answer expires against real host time, so `tiles/domainos.sh` has to be
  re-run to rebuild it. The tolerance is TIGHTER than the 14 days of the
  original halt: a second cold boot of a freshly composed disk, minutes of
  wall-clock later, halted with "the calendar is more than a minute slow" —
  so there appear to be two checks, and only the loose one is documented
  upstream. Not characterised; a running station never cold-boots, so this
  bites rebuilds only.
- **Checkpoint repaint** (the fast reset path): the reset works via a service
  restart; the in-process path is off. The cause is NOT the driver's save
  state, which was chased to the end and cleared: a checksum of the whole
  image-memory buffer logged from inside a save postload is **identical**
  between a cold `-state golden` load and a dirty-then-`LOADST` cycle
  (`sum=14f4f9ef size=524288 planes=8 w=1024 h=800`), and the postload fires
  every time. Forcing a repaint from the postload does not help either:
  `m_screen->update_now()` changes nothing, and adding
  `machine().video().frame_update()` **freezes the published frame entirely**
  (it stops responding to fresh keystrokes) — do not repeat that. So the stale
  pixels live between `screen_update1()` writing a correct bitmap and
  `mame-drawshm-0276.patch` publishing it. The drawshm patch's header claims
  every published frame is flagged whole-frame dirty, which is inconsistent
  with the measurement; the next step is to check whether it publishes from a
  stale bitmap/texture reference, or whether `screen_device::m_changed` gates
  it. That is a render-path question, not an Apollo one.
- **`3c505-nw.bin`**: no good dump known; the EtherLink Plus NIC is present
  in the device set but not fully ROMed.

## Build status (2026-09-09)
- Host-native from day one (Rule 13) — no bridge kiosk was built for this
  station.
- Keyboard: verified on the framebuffer at 180 ms/edge pacing, byte-perfect;
  the DEC-style shifted number row and the missing `@`/`^` keys are
  documented above, not yet reflected in a fleet-wide keymap change.
- Pointer: absolute since 2026-12-28 (see §Pointer).
- Checkpoint: mechanism proven, capture pending the parallel checkpoint
  stream — see §Checkpoint.
