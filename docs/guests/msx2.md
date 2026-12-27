# msx2 guest

Status: **LIVE** (record wave 2026-09-20, issue #60), host-native MAME station.

## Identity and source

- Public ID / tile directory: `msx2`
- Reserved slot / UDP port: `211` / `54211`
- Archetype: `beige-tower-crt` (temporary — a home-computer assembly can
  replace it later, per the integration seed)
- Machine: **Philips NMS 8250** (MSX2, Europe, 1987), MAME driver `nms8250`
  in `src/mame/msx/msx2.cpp`
- Emulator: MAME 0.289 (fleet pin), built host-native by
  `scripts/build-guests/emulators/build-mame-native.sh msx2`
  (stanza `scripts/build-guests/emulators/native.d/msx2.sh`)
- Chosen over openMSX (the integration seed's original proposal) per
  AGENTS.md rule 13: MAME already ships the seed's exact target machine
  (`nms8250`) and needs no source build/kiosk PoC — see
  `docs/lab/MSX2-WAVE.md` for the decision record.

## Media

| Asset | Source | Size | SHA-256 |
|---|---|---|---|
| `nms8250.zip` (BIOS/mainrom/subrom/diskrom, 4 members) | `archive.org/download/mame-0.264-roms-non-merged/…/nms8250.zip` | 63 457 B | `42905515ecc08f11f5927697c091465207816f8849dc6fe104d277ba2dd77a42` |
| `compor.zip` (Compor, Philips word processor, 1985) | archive.org item `MSX_MSX_TOSEC_2012_04_23`; full path in the builder | disk 368 640 B | zip `2368fe09fcce14ae0d958cc16c9cd0e030c6cfae5dbedbf896192ae8f6997a86` |
| `aackodp.zip` (Aackodraw & Paint 1.00, Ben Kokx) | archive.org item `MAME_0.228_Software_List_ROMs_merged`, `msx1_flop` | | zip `4bd77eeabefe05aabbee7766b509f87e8ac71548c7695f033cc579ee9fd5648c` |
| `msx2-apps.dsk` (the station's disk) | composed by `lib/msx_apps_disk.sh` | 368 640 B | `c4120bf0691507d4698562b0b425b0c40a7c3e4f13a5b009ed19bfc0c7d5fb38` |

The MAME binary itself: 87 354 072 bytes, sha256
`1db15ebe2e49d4034ca897caa6bfc00fe9e96e234e9716647a77a77c5a13877d`, staged at
`/data/vms/streamhost/assets/msx2/mame-native/msx2`.

## Build and device set

- Builder: `scripts/build-guests/tiles/msx2.sh` (media only)
- Native build stanza: `scripts/build-guests/emulators/native.d/msx2.sh`
- Device set (confirmed via `-listslots`/`-listmedia nms8250` on the 0.289
  build): ONE internal floppy drive (`-flop1`, WD2793 FDC, 3.5" DSDD), two
  EMPTY cartridge slots (disk-based exhibit, no cartridge ROM), no
  mouseport anywhere in the tree — keyboard-only exhibit
  (`stream.pointer.transport: none`).
- Ready framebuffer: PROVEN. Cold boot with the disk in `-flop1` reaches "MSX BASIC version 2.1 / Copyright 1986 by Microsoft /
  Disk BASIC version 1.0 / Ok" on a solid blue SCREEN 0 field — the shipped
  rest scene.

## The word processor and the drawing program (2026-12-27)

`RUN"COMPOR.BAS"` opens Compor in a few seconds; F5 is its help. `RUN"DRAWPAIN.BAS"` opens Aackodraw &
Paint in about 25 seconds; Esc goes between its menu and the drawing screen. Both want the full file
name: without `.BAS` the answer is "File not found".

Tried with the keyboard: C or L, Space, an arrow, Space draws a circle or a line; STOP (right Ctrl)
puts the tool away. Fill (F) did nothing that could be seen, so the guide leaves it out. The keyboard
is exclusive (one ordinary key at a time), so Space and an arrow together do not work.
Final Graphics was tried too: it opens, but shows no pointer without a mouse.

Tried live: a letter, Restore, a circle, Restore; `Ok` came back each time.

## Golden, input, and rollback

- Reset mode: `relaunch`, a cold boot every reset. `nms8250` reports
  `savestate="unsupported"` (`-listxml`, MAME 0.289), so
  `MAME_NATIVE_CHECKPOINT=0` stays.
- Fixture (rest scene): MSX-BASIC's `Ok` prompt with the program disk
  in the drive. The disk ROM looks at it first: the cold boot shows ~7 s of
  blank blue screen with the drive LED lit before BASIC comes up. The disk has no
  `AUTOEXEC.BAS`, so BASIC stays at `Ok`.
- **The cold boot, in emulated seconds** (ctlsock `PING`, three boots of three
  identical): the MSX2 logo at 2.4-4.2 s, the blank blue disk-boot screen
  5.6-11.8 s, the BASIC banner and `Ok` at 11.8 s, the drive LED off at
  14.215 s.
- **The standby freeze lands on `Ok`, and a Restore waits for it**
  (2026-10-04). The fixture's old `MAME_NATIVE_STANDBY_DELAY_S=8` froze the
  live station on the blank blue disk-boot screen, with the drive LED lit
  (`/proc` state `T` since 19:47, frame read straight from `fb.shm`). The first
  visitor then watched the last ~4 s of the boot, and their first keys went
  into it. A Restore (a service restart) returned at once and reconnected the
  visitor to the MSX2 logo. Typed through a sandbox daemon right after a cold
  launch, an editor example's first line came out as
  `N10 REM TIMES TE - PE A NUMBER` / `Syntax error` on the live binary, and as
  `10 REM TIMESBLE -YPE A NUMBER` on the pre-shift-lead one. Typed at `Ok`,
  it was exact. That is the "`10 PRINT` arrives as `10 NT`, old binary or new"
  finding in [`../TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#typing-right-after-a-restore):
  the shift-lead rigs started typing after a 3 s framebuffer settle, which
  fires inside that blank blue phase. Now `MAME_NATIVE_STANDBY_DELAY_S=16`
  with `MAME_NATIVE_STANDBY_CLOCK=emulated` freezes the settled `Ok` screen
  however loaded the box is, and `reset-tile.sh` reports a Restore done only
  once that freeze has landed (`scene.state`). Proof: the real launcher on a
  sandbox copy, with the `input.bas` example typed the moment each restore
  returned (the restore waited 15.7-15.9 s for the scene): 5 of 5 exact. Live,
  through the real SPA (`typein-editor-probe.mjs --restore-first`): Restore
  reported done after 27.6 s, the SPA reconnected straight to `Ok`, and the
  editor typed `NEW` and all seven lines exact, twice (the second time on the
  final launcher).
  Evidence: `/data/vms/streamhost/stations/msx2/evidence/restore-first-keys-2026-10-04/`.
- Pointer/click/drag/wheel: N/A — keyboard-only exhibit.
- **Keyboard proof: PROVEN on the production path**, 2026-09-20 (landing
  stream, dark-launch rig, real browser). Config: `SH_INPUT_BACKEND=mamesock`,
  `SH_MAMESOCK_KEYMAP=msx2.keymap` (`scripts/dev/mame-keymap.py`, 88/102
  fields matched from KEYDUMP), `SH_KEY_MIN_HOLD_MS`/`GAP_MS=40/40` (fleet
  floor), `MAME_CTL_KEY_EXCL=:KEY` — the MSX2 8255 PPI keyboard matrix IS
  host-CPU-scanned, like the SAM Coupé's (the samcoupe lesson, AGENTS.md),
  so this was set from the start rather than bisected after a drop. A real
  Chromium tab (`playwright`, headless) opened `/os/msx2`, typed
  `PRINT 1+1` character-by-character, pressed Enter: the line landed
  byte-perfect, executed, printed `2`, and returned a fresh `Ok` prompt.
  Daemon counters over the run: `mamesock accepted=35 dropped=0 overflow=0
  unmapped=0`. MAME's own natural-keyboard ctlsock verbs (`POST`/`CODE`)
  were proven earlier in the smoke stream but are **not** the production
  input path — this measurement supersedes that one.
- **MSX-DOS 2 is not on the station.** The built-in disk ROM speaks MSX-DOS 1; a
  version 2 command line needs its own cartridge ROM, which was never staged.
- Credentials reference only (never values): `guest/msx2`
- Rollback plan: `scripts/dev/station-land.sh` records the pre-land box
  state; reverting the registry row (`registry/stations/msx2.json`), the
  poster (`registry/posters/msx2.md`), `streamhost/stations/msx2/*` and
  `scripts/build-guests/emulators/native.d/msx2.sh` and dropping `msx2`
  from `stations-manifest.sh`/the SPA lineup removes the station; no golden
  to retire (`resetMode=relaunch`, no checkpoint baked).

## Fresh media per start (2026-10-05)

The station mounts a per-start COPY of an immutable template
(`MAME_NATIVE_DISK_TEMPLATE`, mode 444, never handed to MAME): MAME opens its
media read-write, and before this a visitor's saved file could land in the
shared asset and outlive Restore. A start copies `msx2-apps.dsk` to
`stations/msx2/media/`, and this station's Restore is a cold relaunch, so
every Restore starts from the template's bytes. Mechanism:
`streamhost/stations/mame-native/x11-runtime.sh`.

The NMS 8250 keeps its drive motor running, so a saved file reached the image
only on a clean MAME exit (the service stop is a SIGKILL: SIGTERM is ignored).

**Proof.** Rig: `SAVE"KHPROOF"`, a clean exit committed it (hash changed), the
next start copied fresh media and FILES had no KHPROOF. Live through the real
SPA: the Sunset example ran, a visitor `SAVE"KHLIVE"` was listed, the
visitor's Restore answered in 27.9 s, and FILES afterwards had no KHLIVE;
image hash pristine.

Evidence:
`/data/vms/streamhost/stations/msx2/evidence/media-reset-2026-10-05/` (rig
frames and live frames). Rollback: `station.env.pre-mediareset-20261005` and
`x11-runtime.sh.pre-mediareset-20261005` in the station dir.

## Shifted characters: the modifier lead (2026-10-04)

`SH_KEY_MOD_LEAD_MS=10` in the station fixture: the `ctlsock` module holds a
key press until the Shift edge in front of it has been in the matrix for 10
emulated ms, so the MSX BIOS's matrix scan sees SHIFT before the key it
modifies. This machine lost no shifted character on the old engine (0 in lines
2 to 16 of three survey passes). It gets the fleet's 10 ms anyway, five times
the largest threshold measured on a MAME machine
([`../TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#shifted-characters-the-modifier-lead)).
`typeIn.perCharMs` 260 already covers it: HOLD 40 + max(GAP 40, LEAD) + LEAD =
90.

**Rig proof (2026-10-04).** A rig of this station's own binary and cold boot
took the keys through a sandbox daemon, exactly as the editor sends them
(`typeListing()` replayed by `key-burst-proof.mjs --edges`). The rig ran at
1.00x real time. A 16-line listing with `"A+B*C:D(E)$!";1+2*3` on every line
(`code-upper`, so the keywords go down as Shift+letter too), LISTed
pixel-identical to a slow reference typed with Shift 60 ms ahead, in 2 of 2
runs, and all three examples typed exactly, twice each. The cold-boot screen
is pixel-identical under the new binary, and the savestate signature is
unchanged (`40e821ed`, 1217 entries).

**Live since 2026-10-04.** The real editor typed *Times table*; LIST was
exact, RUN printed the 7 times table, and Restore to golden brought back Disk
BASIC. Rollback: `assets/msx2/mame-native/msx2.pre-shiftlead-20261004` and
`station.env.pre-shiftlead-20261004`. Evidence:
`/data/vms/streamhost/stations/msx2/evidence/shift-lead-2026-10-04/`.
