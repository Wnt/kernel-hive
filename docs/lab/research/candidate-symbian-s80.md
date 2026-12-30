# Nokia Series 80 (Symbian OS): research behind the Nokia 9300 station

> Research record of 24–25 September 2026, condensed on 30 December 2026. The station is live;
> what runs today, with its pins and its golden, is in [`docs/guests/nokia9300.md`](../../guests/nokia9300.md),
> which wins wherever the two differ. Commit ids and branch names belong to the fork
> `github.com/Wnt/EKA2L1` unless the text says otherwise. Short names such as N5 or B1 are the workers of that wave.

Two routes were worked on. The station took the first: the EKA2L1 emulator, which runs the phone's own
programs, window server and font server on a kernel of its own. The second, a full `nokia9300` board in QEMU,
is parked; what is known about the hardware is kept here for whoever takes it up.

Details: [the shell and the ROM's own servers](candidate-symbian-s80-shell.md) and
[the network](candidate-symbian-s80-network.md).

## Devices

| Device | Nokia type | OS | UI | Application CPU | Screen |
|---|---|---|---|---|---|
| 9210 / 9210i (9290 = US) | RAE-3 / RAE-5 | Symbian OS 6.0 / 6.1 | Series 80 v1 "Crystal" | "ARM9-based RISC, 52 MHz" — SoC not yet identified | 640x200, 4096 colours |
| 9300 (9300b = US) | RAE-6 (RA-4) | Symbian OS 7.0s | Series 80 v2 | TI OMAP 1510, ARM925T @ 150 MHz, 64 MiB RAM | 640x200 |
| 9300i | RA-8 | Symbian OS 7.0s | Series 80 v2 | same | 640x200 |
| 9500 | RA-2 ("Erin") | Symbian OS 7.0s | Series 80 v2 | same; first Nokia with WLAN | 640x200 |

Type codes verified against Wikipedia label photographs, service-manual titles,
the archive.org `Nokia_DCT4_firmwares` folder names and EKA2L1's device table. All five run Symbian's **EKA1** kernel — EKA2 first shipped in
Symbian OS 8.1b.

## What can run the firmware

- **EKA2L1** (github.com/EKA2L1/EKA2L1, GPL-3.0-or-later, C++17, Qt 6 frontend,
  dynarmic JIT) is a *high-level* emulator: it reimplements the kernel and
  system servers and runs the ROM's user-side binaries. Its **Series 80 v2
  support is real but experimental**: PRs #473 "S80 branch" (merged 2023-03-24)
  and #475 "S80 first experimental use" (2023-04-03), built around a Nokia 9300
  dump; commit `6e3f90b7` (2023-04-04) added RA-2 and RA-8 to
  `S80_DEVICES_FIRMCODE` (`src/emu/system/src/devices.cpp:150`). It gives those
  devices a 640x200 default screen (`window.cpp:1471`), the S80 256-colour
  palette, EKA1 page-table injection, `ekeyb`/video LDDs and a two-key remap. No
  S80-specific commit since 2023-04-06. The project's own tracking issue #382
  still leaves S80 unchecked; the "supports S80" wording in the lab catalogue
  came from the Emulation General wiki, not from the project. **It launches
  individual applications (`--run <caption|0xUID|path>`), it does not boot the OS
  to Desk, and there is no savestate.** The only public evidence of anything
  running is five games "In-Game" on Windows (community wiki, 2026-06-03); no
  productivity app is listed. **Series 80 v1 (9210) is not supported**: only
  version detection exists (`series80v10.sis` → `epocver::epoc6`, the S60v1
  class), RAE-3/RAE-5 are absent from the firmcode list.
- **Full-system emulation**: no emulator models any Communicator. MAME's
  `src/mame/nokia/` holds the MikroMikko, the d-box and a `nokia_3310` skeleton;
  its EPOC relatives `psion7.cpp` (SA-1100 netBook) and `psion5mx.cpp` are
  `MACHINE_NOT_WORKING`; MAME has no ARM925T, no OMAP and no C55x. QEMU has the
  OMAP1 family: ~8.6k lines in `hw/arm/omap1.c` and friends, the `ti925t` CPU,
  and the `sx1` board (Siemens SX1, OMAP310) — the last OMAP1 board standing
  after `cheetah`, `n800` and `n810` were removed in QEMU 9.2. **QEMU has only
  `omap310_mpu_init`**; the OMAP1510 remnants in the tree are dead code that
  upstream has been deleting since 2026-05 (including the `omap_mpuio_key()`
  keypad API), so a board is built on the lab fork's v11.0 base. The board is described under the QEMU route.

**The window-server opcodes, read from the bytes.** The S80 SDK's `WS32.DLL` reports
`TVersion(1,0,151)`. F1 re-derived the table from the DLL bytes directly (a
COFF-import/PE-export walk of `WS32.DLL` and `FBSCLI.DLL`, not U's excerpt) and
found the S80 window opcode table is **+1 from `Size` 0x0c** (S80 has no
`AbsPosition` at 0x0c — exactly the build-139/6.1 shift EKA2L1's
`legacy_opcodes()` already applies) and **+2 from `GetDisplayMode` 0x61** (S80
also has no `SendAdvancedPointerEvent` at 0x62 — the shift EKA2L1's
`window_opcode()` already applies for build ≤ 151). U's "+1, then −1, then
realigned" excerpt was wrong in the upper range; the fix is a predicate
(`s80_opcodes()`, `os_ == epoc7 && build == 151`) joining the existing
`legacy_opcodes()` rule, not a new table. The **session opcode table matches
EKA2L1's modern enum exactly**. The **graphics-context table equals the
build-139 table** (`gcop.def` `u139`), already selected correctly for S80 —
`SetBrushOrigin`/`UseBrushPattern`/`DiscardBrushPattern` (14/15/16) are present
in the table but have no handler, which is what U's and S's "unimplemented
opcode 14/15/16" spam actually was. **FBSCLI was already translated** by
`fbscli::fetch()` for `< eka2`; S's `Unhandled FBScli opcode 0x6` was not a
table bug — `FontHeightInTwips` (opcode 6) was simply unimplemented, and the
never-completed call parked Sheet's guest thread forever. The crash itself
(`canvas_base::inquire_offset → dsa::~dsa → screen::deref_dsa_usage`) was a
`reinterpret_cast` of a client handle: a DSA handle's vtable landing in
`dsa::~dsa`, fixed by `dynamic_cast`-with-kind-check at five previously
unchecked `get_object()` casts (window/group/sprite/screen-device creation,
DSA request). Opera additionally panicked on an unanswered POSIX `PMstat`
(0x17) call — a `stat`-by-path handler fixed it.

## The firmware and the SDKs

Everything below is on labhost, hash-verified; nothing is committed.

- **Ready-made EKA2L1 dumps** for the **9500 (RA-2), 9300i (RA-8) and 9300
  (RAE-6)** from the Dumbphone Repository (romphonix.org, offline; its MEGA mirror
  is live and linked from `archive.org/download/romphonix/readme.txt`; the EKA2L1
  category was added 2023-10-30, the 9300i/9500 dumps 2023-11-06 by gtrxAC).
  Each is a 7z: `9500.rom` 18,874,368 B + a `9500_Z/` tree (3,039 entries incl.
  `System/Install/Dev9500.sis`, `Series80v20.sis`); `9300i.rom` 18,874,368 B +
  `9300i_Z/` (ships `Dev9300.sis`); `9300.rom` 17,825,792 B + `SYM.RPKG`
  46,937,757 B (EKA2L1's own Z: package). Staged under
  `/data/assets-staging/symbian-s80/eka2l1-dumps/` as encrypted archives (`*.mega-enc`).
  Firmware version and language of the dumps: unknown until read from the ROM.
- **Official Nokia service firmware for all five phones**, curl-fetchable from
  archive.org (`Nokia_DCT4_firmwares`, `nokia-phone-firmwares`, `nokia-9210-arch`):
  9500 `RA-2_v_45.1_CCS_emea.exe` 104,913,247 B and `RA2_522.7_1.0.exe`; 9300
  `RAE-6_5.1_CCS_emea.exe` 102,170,190 B and dp 6.0; 9300i
  `…RA-8_EMEA_2.1_ccs.exe` 49,079,138 B; 9210 `Rae3_mcu_v4.13.zip` 46,942,903 B
  (`RAE33004.130` 14,376,757 B + 21 language files); 9210i `RAE-5.zip`
  29,923,101 B (`RAE53006.000` 16,676,623 B + 21 language files). Staged under
  `/data/assets-staging/symbian-s80/firmware/<device>/`. **EKA2L1 cannot load any of these**: its firmware installer takes only
  BB5-era VPL+FPSX; the 2005 packages are InstallShield self-extractors whose
  flash-file names are still unknown (`7z l -t#` shows the wrapper only); the
  9210 files are DCT4-era MCU images. **For the 9300/9500 the service package IS
  a ROM source**: the `*_dp_*` InstallShield
  packages unpack (`7z x -t#`, then `unshield`), and the APE core file
  `RAE6n4530.C01` (31.5 MB, header `001C22120404.53(00)`) is a Nokia record
  container whose record 1 is **raw deflate at offset 0x61** inflating to
  **16,973,824 B — a valid EKA1 XIP ROM**: `iRomBase 0x50000000`, `iRomSize
  0x01100000`, hardware variant `0x09080001`, kernel data `0x80000000`, **900
  files**; the RA-2 core matches (`001C27100404.44(01)`, 17,571,840 B, 919
  files). The same container holds a raw **ROFS** image (~19.7 MB on RA-2); the
  `.L<nnn>` files are **ROFS extensions** (`ROFx`, language/operator content)
  and the `.U<nnn>` file is a **FAT16** default C: (OEM id `EPOC`); the
  `RAE6_h56pr3.060` is the CMT (GSM processor) image. Z: on the device is
  core XIP ROM + ROFS core + ROFS variant. The newer `RA-8_*.exe` (9300i) and
  `RAE-6_APAC_7.0` wrappers did not open with 7z/unshield — the older `*_dp_*`
  packages do. **No public
  tool converts the 9210's DCT4 MCU images** (`RAE33004.130`) to a ROM; a
  TRomHeader carve-out is plausible but untried.
- **The Nokia SDKs**, all from archive.org (`nokia_sdks_n_dev_tools`,
  `nokia_sdks_n_dev_tools3`; the mega.nz route the first pass found was never
  needed), staged under `/data/assets-staging/symbian-s80/sdk/`:
  `Nokia_9200_Communicator_Series_SDK_1_2_Installer.zip` 250,723,198 B
  (sha256 `78c7e202…c536db`, Series 80 v1, Symbian OS 6.0), `S80_DP_2_0_SDK.zip`
  131,052,274 B (`f07c5e3b…1b23fad`, Series 80 v2 C++ Edition, January 2005),
  `S80_DP_2_0_PP_SDK.zip` 154,099,386 B (`7c9dee30…7ed5e30c9`, Personal Profile
  Java edition). Their InstallShield cabs (`ISc(` signature — neither 7z nor
  cabextract opens them) were extracted with a statically built `unshield` 1.6.2
  left at `…/sdk/unshield-static`; trees at `…/sdk/extract-*`. **Both emulator
  ROMs carry the Opera browser as a real installed app** (`z/system/apps/opera/`
  + live `Opera.ini` state), plus CWORD (Documents), SHEET, AGENDA, Desk,
  Messaging; the 9210 SDK also has the original `web/WEB.APP`, `TERMINAL`,
  `INTERNET`. `epoc32/include/e32keys.h` and the two `epoc.ini` files (skin
  geometry as `VirtualKey EStdKeyDevice0-3 / EStdKeyApplication0-7 rect x,y w,h`)
  are the best public reference for the Communicator's key model. The SDK's WINS `WS32.DLL`
  was the byte-level oracle for F1's window-server table, and the SDK emulator
  itself runs live under a debugger in a win11 rig clone as a dynamic IPC
  oracle: x32dbg logs every `RSessionBase::DoSendReceive` and
  `CreateSession` call with server name, opcode, the four IPC arguments and
  the calling DLL, resolved through a symbol map built from each DLL's COFF
  import/export library ([what it showed](candidate-symbian-s80-shell.md)).

## Fonts

Two questions closed the font-fidelity caveat that used
to sit here:

- **Device font bytes: identical to the SDK.** We recovered the 9300's
  own shipping `SWA*.TTF` files from six firmware images (three 9300 builds,
  three 9500 builds) and found the same four sha256 hashes in every one,
  matching the golden's SDK-sourced copies byte for byte. The device's own
  font name table reads "EFF Swiss Alternative … Inspection copy for
  Symbian Ltd" — that string is what Nokia actually shipped, not an SDK
  artefact. **The golden needs no change.** (The files sit in each image's
  core ROFS, not the XIP core ROM, which is why every EKA2L1 firmware dump
  lacked them — the on-device dumper likely could not read them while FBS
  held them open.)
- **Mono by default is the device's own policy, not a bug or a missing
  rasterizer.** The ROM loads a real `Freetype.dll` (UID3 `0x100012A7`) and
  can rasterize SwissA antialiased on request — explicit `EAntiAliasedGlyphBitmap`
  requests work, at the same widths/ascent as the mono default. What
  actually selects mono is `CFontStore`'s own constructor, which writes the
  literal default bitmap type `1` (`EMonochromeGlyphBitmap`) into its
  font-store state; `GetNearestFontInPixels` substitutes that default
  whenever a request asks for bitmap type `0`. A live ARM probe on the
  golden's own firmware build confirms it at runtime: default `1`, request
  `0`, actual SwissA `1`; an explicit request for type `2` is honoured and
  returns `2` while the store's own default is unchanged. **No global
  antialiasing override was made** — that would fix nothing device-real,
  since the device itself defaults to mono.
- **What is still open is a genuine metrics/rasterizer question, not a font
  file or a policy question:** the ROM's own text renders about 6% wider
  than the one available real 9500 JPEG reference at the same string,
  and a separate HLE bug — `freetype_font_adapter.cpp`'s
  `DESIGN_SIZE_SCALE = 9.0f/10.0f` — was rendering every HLE request 10%
  too small; that HLE scale bug is fixed (the adapter now uses the
  requested design size unchanged), independent of the ROM question. Closing
  the remaining ROM-vs-device width gap needs either the shipping font
  files' exact hinting parameters or a controlled device capture at a known
  zoom — a JPEG reference cannot establish the device's original glyph
  bitmap enum.

## The EKA2L1 route: building it, and earlier work

**Build facts.** Builds from source on CT950 (Ubuntu 24.04,
GCC 13, C++20, Qt 6.4.2 from the CI's own apt list minus `pulseaudio`);
configure takes 116 s; a cold build takes 1418 s under a 30–104 host load at
`-j5` then `-j10`, all ccache misses on a fresh tree. `mold` relinks the final
binary in 1.02 s versus 5.35 s for `bfd`. `--help` hangs after printing its
usage — the exit path never sets `init_event` in `thread.cpp`, a one-line
upstream fix. Configure re-clones `libuv` from GitHub every time unless
overridden. Two instances sharing the default data dir overwrite each other's
`scripts/` and `resources/` — stations need per-instance XDG dirs. The fork's
patch map: a headless branch belongs in `make_gl_context()`
(`drivers/src/graphics/context.cpp`), the frame grab goes in the
`set_display_hook` callback (`qt/src/thread.cpp:185-201`), input goes through
`winserv->queue_input_from_driver()`, and a device-install CLI should be
modelled on the Android frontend's `launcher::install_device()`.

**The Windows build brings nothing extra.** The upstream
Windows build, run in a `win11` rig clone (needs the VC++ runtime and Mesa
llvmpipe for a GL ≥ 3 context), fails **identically** on the 9300 dump:
Documents, Desk, Web and Clock crash 1–3 s after launch, Sheet stays a black
640×200 band at 0 FPS, and the log tails end on the same lines as the Linux
runs. So the fault was EKA2L1's S80 opcode tables, not anything Linux-specific
— confirmed before F1's fix landed.

**Prior work found (G1/G2, 2026-09-24).** No public repository boots a
Series 80 ROM to Desk or has an S80 window-server/socket/keymap/SysAp
implementation — 191 EKA2L1 forks, 11 non-fork copies and all 319 upstream
PRs were checked, plus the QEMU and MAME fork networks; no OMAP1510/9300/9210
board exists anywhere, and no Symbian 6.x/7.0s source is public (only the
Symbian^3 mirrors carry the opcode names). Our `s80-epoc7-tables` branch is
ahead of everything public. **Reusable now** (all apply cleanly onto our
branch): 4akloon's open
upstream PRs #724 (heap smash on redraws over 12,800 draw commands), #726
(`--install` then `--run`) and #727 (abort on window close with an app
running); yagarea's `qt-logging` branch (thread names, timestamps, a
5-second stall watchdog printing every thread's state — verified by its
author on a 9300 boot); zixing131/EKA2L1-WEB (AGPL-3.0, not a fork; Y2's
full triage below) boots a real S60v3 ROM shell natively and fixes the same
key-capture bug B1 later found and fixed independently for the app-key
switch; ToolAssisted-run/chimera-core-eka2l1 (non-fork): a
real EKA1 LDD channel on device open, a null device-driver factory
accepting every request, a window-group use-after-free fix when an app
outlives its launcher, and a deterministic savestate-capable headless
build. **Designs and facts:** menghuan13251/EKA2L1 exposes host network
interfaces as IAPs and answers RConnection settings (2024 base, a design
to port, not to cherry-pick); razvang-dev/Nokia-N-Gage-SDK-Toolchain is a
Linux toolchain for EKA1 ARM binaries (gcc `2.9-psion-98r2`, `petran`,
`rcomp`, `makesis`); PuTTY for S80v2 (MIT, `s2putty`) is a socket test app
still built for the 9300/9300i/9500 today (also confirmed live by H2's
homebrew sweep below); shinovon/symbian-tls gives TLS 1.2 to the
9300/9500.

**yeatse's `ios-next` and zixing131's EKA2L1-WEB, triaged in full (agent
Y2, 2026-09-24).** `ios-next`'s merge-base with upstream is `39858137e` —
our own branch's starting point — and every emulator-core directory
(`services`, `kernel`, `system`, `mem`, `loader`, `cpu`, `qt`, `drivers`,
`common`, `vfs`, …) is byte-identical between the two trees; its 530
commits are the *originals* of work yeatse has since upstreamed as
rewritten PR batches, so **there is nothing left to cherry-pick**. What the
branch does hold is 176 diagnosis notes, bucketed by topic, and
`UIQ_SYMBIAN70_PORTING.md` is the closest sibling of our own 7.0s work: the
same "build says 151, speaks the old table" ABI shift, EKA1 panels mapped
directly, and a scan-code recipe read from the ROM's own service-menu key
test. EKA2L1-WEB's "ROM phone boot mode" is the one real find: of its 13
core-touching commits, 10 apply cleanly (`git am -3`) onto
`s80-epoc7-tables`, and the one large commit that does not (`dc3344530`)
splits cleanly by subsystem — its **window-server slice is the key-capture
rewrite, plus `ClearHotKeys`, the custom-text-cursor completions and
`SetSystemFaded`**, independently the same fix B1 wrote for the app-key
switch. Built and run on a side branch (`s80-web-picks`,
`6b30f688e`): Documents paints and types identically to the unpatched
baseline, and an idle-CPU A/B **rules out** "pending native-server receive"
as the cause of the Documents busy loop — W2's text-cursor theory
stands instead. The gap that matters for a real EikSrv boot: **EKA1's
`server_create` still has no duplicate-name check**
(`svc.cpp:4429` — the EKA2-only version was added upstream), so a native
EikSrv today would silently coexist with the HLE stub instead of failing
loudly, which B1's ROM-EikSrv thread needs before it can be trusted.
**Licensing:** every line of EKA2L1-WEB is AGPL-3.0 (author "light");
GPLv3 §13 lets our GPL-3 fork combine it, but the combination then owes
AGPL §13's source offer to the museum's own visitors, since the station
streams the running binary to them. So the picks stay on
their own branch, `s80-web-picks`, off the GPL branches.

## A second route: A `nokia9300` board in the QEMU fork (full-system)

The faithful route: the real kernel on emulated silicon, every built-in app as
shipped, `savevm` goldens eventually. Three agents scoped it from the TI
specification, the QEMU source and Nokia's own RAE-6/RA-2 service manuals
(schematics, spare-parts lists, baseband description); their reports are the
detail, this is the shape.

**Which emulator — QEMU.** `hw/arm/nokia9300.c` on the
`Wnt/qemu@kernel-hive` fork as the next allocated patch (README: "Next free:
0011"), a new `--target-list=arm-softmmu` tile build in the `macos753.sh`
pattern, pinned by `qemuBuild.forkCommit`. Reasons: the SoC exists and boots
Linux (`test_sx1.py`); `ti925t` is a tested JIT model where MAME's nearest is an
interpreter-only ARM920T subclass with a DRC its header calls unfinished and no
OMAP at all (MAME's SA-1110 precedent prices an OMAP1510 at 3–4k register-level
lines before the first pixel); 59 of 63 stations are QEMU-shaped. The strongest
counter-argument is real: **no OMAP1 device in QEMU has a `VMStateDescription`**
(`omap1.c`, lcdc, intc, dma, gpio, mmc, uart, sx1: zero), and the legacy blocks
are plain structs, not qdev — `savevm golden` would succeed and `loadvm` restore
CPU+RAM+flash while ~25 SoC blocks stay at power-on. So: first bake with
`resetMode: relaunch`, and the OMAP vmstate sweep (≈1–1.5k mechanical lines,
precedent fork commit `196124da52`) as its own patch (0012) before a `golden`.
Input: `gallery-hid` is a PCI device and OMAP1 has no PCI — give the board a
bus-less keypad device (the `kh-ramabs` `TYPE_DEVICE` pattern, patch 0007)
speaking `mamectl/1` KEY verbs with `ctlsock`'s hold/gap pacing and calling the
MPUIO keypad / an I2C keyboard peer, so `SH_INPUT_BACKEND=mamesock` and the
daemon work unchanged (the Iris/Previous precedent: "the fork speaks mamectl/1
and the station is env"). Capture: `-display dbus,p2p=on` + fast-poll works
unchanged on `omap_lcdc.c`'s console at a native 640x200. Flash must be
qcow2-backed for `savevm`. Maintainability: upstream removed every PXA2xx/OMAP2
board in 9.2 and holds OMAP1 at "Odd Fixes"; the per-station `forkCommit` pin
is the mitigation.

**CPU — `ti925t` fits.** ARMv4T + Thumb, 16K/8K caches, full
MMU, the TI CP15 registers; anything the real chip rejects QEMU rejects too.
Three small deviations, ≈20–40 lines: WFI is a no-op on this model (an idle
guest burns a host core), TI's older wait-for-interrupt encoding traps as
undefined, one TI configuration register resets to the wrong value.

**SoC — most blocks exist, partially.** From the OMAP5910 TRM/datasheet
(the documented twin; TI part `OMAP1510GZZG2R`, "HELEN1", confirmed on the
spare-parts list) against `omap1.c`: EXISTS — MPU timers, watchdog, 32 kHz OS
timer, DPLL, pin mux, GPIO (16 lines), RTC, PWL/PWT/LPG, TIPB bridges, MMC/SD,
uWire, I2C master, McBSP1-3, 192 KB SRAM, up to 64 MiB SDRAM; EXISTS-PARTIAL —
interrupt handlers (L2 FIQ not wired), clock/ULPD (XXXs), DMA (endianness
TODOs), **LCDC** (1 bpp unsupported; **a palette-offset bug at 12/16 bpp skips
512 header bytes instead of 32 — one line, and it would blank a 640x200 16-bpp
frame in the controller's default mode**), UARTs (plain 16550s, no OMAP
extensions/DMA — fine for a debug console), MPUIO keypad (5 rows × 8 columns —
enough for the 9300's **6 col × 5 row lid/CBA matrix**, see below), MMC (ignores
the MMC-only init command, so a card may not be seen); MISSING — UART TIPB
switch, USB function/host, camera, mailbox, DSP MMU, DSP memory window,
MCSI1/2, and the **C55x DSP itself** (nothing stands in for it; a fake mailbox
responder of 200–400 lines if boot waits on it — `dsp_image.dof` is in the ROM).
The ID registers return OMAP310 values; the RAE-6 bootstrap compares
`0xFFFED400` against **`0x1B47002F`** — one line. `sx1` sets
`ignore_memory_transaction_failures`, so unmapped blocks read 0 silently.
`omap_sx1.c` is 252 lines; the SoC delta is ≈1,000–2,500 lines.

**Board — the 9300 (RAE-6) baseline.**

| Part | What | Interface | QEMU |
|---|---|---|---|
| D4800 OMAP1510 "HELEN1" | ARM925T + C55x, 12 MHz crystal, 32 kHz from UEMEK | — | ADAPT (ID, clocks) |
| D5080 SDRAM 32M×16 | 64 MB | EMIFF | EXISTS |
| D5000 **mDOC 1 Gbit** (Mobile DiskOnChip G3, marking `TH58MBG04G1XG`) | loader, core ROM (compressed), ROFS, user disk C:; WLAN window shared on RA-2 | EMIFS **nCS0** (boot chip-select); BUSY → the OMAP **WAIT/FRDY** pin (Z6 corrects J's GPIO9), rises ≤ 1055 µs after reset release; **CS1–CS3 carry nothing on the 9300** | **NEW** register model (G3 documented; MAME has one) — but the saftl on-flash format is NDA → stub `DiskOnChip.dll` instead (see "The flash") |
| StUF (UPP + flash) | the **CMT** — GSM processor, "system master" | **XBUS** = OMAP **UART2** ↔ UPP, handshake lines **GPIO8 + ARMIO3** (Z6, from the RAE-6 schematic; `XbusDma.pdd`: `XLv2_UART2`, `Armio_Bit3`; `XbusProtocol.ldd`; ISA stack `Isa_if_driver.ldd`, `IsiMsg.dll`, …) | **NEW behavioural peer — the long pole** (design in "The phone side") |
| UEMEK | regulators, charger, SIM, **RTC**, LED PWM, **PURX = the OMAP reset** (delayed ~130 ms), sleep clock, **power key** | only PURX + 32 kHz are wires to the OMAP; everything else via CMT software over XBUS | replaced by the XBUS peer |
| Main display | **640x200 LTPS TFT, 64k colours** | OMAP LCDC 16-bit RGB565 + **uWire nCS3** control, GPIO13 reset | LCDC ADAPT; uWire panel slave NEW (init sequence in `VideoDriver.dll`) |
| Cover display | 128x128 64k (COG, "Lilly2", `CuiLcdpdd.pdd`) | uWire nCS0, 9-bit serial, GPIO12 reset | NEW small |
| Lid keypad + 4 CBA keys | 6 col × 5 row matrix (BB-2 Table 13 is the key map) | OMAP MPUIO keyboard interface | EXISTS — map only |
| **QWERTY keyboard** | **COP8TAB5HYQ** 8-bit MCU on the 9300's own schematic (`COP8TAC9HYQ8` is only the spare-part code; also reads the lid Hall switch) | **I2C + interrupt on ARMIO2**, reset on **GPIO14** (`EKeyb.dll`: `Armio_Bit2`, `KEYBOARD I2C`, `KEYBOARD INT`) | **NEW I2C slave, protocol unknown — RE `EKeyb.dll`** |
| Audio | TLV320AIC23B (I2C), LM4855 (SPI); PCM to the CMT over XABUS (UPP DSPSIO ↔ OMAP MCSI2) | I2C/SPI/MCSI2 | NEW stubs first; MCSI2 missing |
| BC02 Bluetooth, IrDA | | UART/serial | absent at first |
| 9300i: ST **STLC4370** WLAN; 9500: TI **TNETW1100B** WLAN + camera | | 9300i: SPI on **McBSP2** (shared with the amplifier), CS ARMIO6, IRQ ARMIO4 (Z6 corrects "uWire"); 9500: external memory bus | absent at first |
| Power/regulators | UEMEK (CMT side) enables the OMAP core/logic supplies; GPIO3 enables the USB 3.3 V regulator, GPIO15 the MMC 3.0 V regulator; MMC wired 1-bit; the phone starts on battery insertion, the power key only selects the mode; `ARM_BOOT` is an unconnected stub | wires | model as constants |

**Boot chain (verified on the firmware).** Reset fetches from `0x00000000` =
the mDOC IPL window on nCS0 → `Bootcode` → `Tertiary Loader` → inflate `APE
Core MCU SW` into SDRAM → EKA1 bootstrap. Partition names from the loader:
`Bootcode`, `Tertiary Loader`, `APE Core MCU SW`, `APE Var-1…16`, `APE Test MCU
SW`, `APE ROFS Core`, `APE ROFS Var`, `Startup Screen`, `Userdisk Info`,
`Userdisk Data`. The ROM is **NAND-shadowed, run from SDRAM at
`0x50000000`**, not XIP NOR. The bootstrap's 10-record memory map: CS0/mDOC
64 MB at `0x00000000`, SDRAM 64 MB at `0x10000000`, SRAM 192 KB at
`0x20000000`, peripherals at `0xFFF00000`, DSP-side windows at
`0xE1008000`/`0xE1017000`, CS2/CS3 entries even on the WLAN-less 9300
(meaning unknown). Peripheral constants in the bootstrap match the OMAP1 map
(WDT `0xFFFEC800`, L1/L2 IH `0xFFFECB00`/`0xFFFE0000`, CLKM `0xFFFECE00`,
DPLL1 `0xFFFECF00`, ULPD `0xFFFE0800`, GPIO `0xFFFCE000`, UART1/2/3
`0xFFFB0000`/`0800`/`9800`). The ROM's variant layer names TI's **Innovator
OMAP1510** board as its origin. **Shortcut for first light:** load the inflated
core ROM straight into SDRAM and enter its bootstrap, skipping IPL/Bootcode and
the mDOC — plausible "first pixels" before the media layer works, since Z:'s
core is the XIP image itself; the ROFS parts (apps, resources) need the mDOC or
a patched media driver.

**What the ROM itself says.**
`9300.rom`: EKA1 XIP at linear `0x50000000`, 17 MiB, 912 files, hardware
variant `0x09080001`, kernel data `0x80000000–0x80400000`, `iDebugPort=3` —
**the debug console is UART3**; the variant DLL `ECust.dll` is TI's **Innovator
OMAP1510** code (strings `INNOVATOR`, `OMAP1510`, Innovator-FPGA interrupt
names), UART PDDs `Comm.Helen_2`/`BC02.Helen_1`, uWire `THelenuWire`, idle
`HelenIdle`; product code name **Avalon** (`EStartavalon.dll`), keyboard
**Erin**, cover LCD **Lilly2**. The bootstrap's opening sequence is known
instruction by instruction: ARM_SYSST read → WDT disable (`0xF5`/`0xA0`) →
mask L1/L2 IH → EMIFS CS0/CS2/CS3 config `0x1021`/`0x1139`/`0x11F1`,
EMIFF_SDRAM_CONFIG `0x249DE` with a 64 MiB size probe → ARM_CKCTL `0x0506`,
DPLL1 `0x2CB0` polled for LOCK (150 MHz) → FUNC_MUX table +
`COMP_MODE_CTRL_0=0xEAEF` → the `0x1B47002F` ID check → ULPD, ARMIO1 low,
GPIO3 high; peripherals live at linear `0x58000000` (= phys `0xFFF00000`).
XBUS: `Isa_api_protocol.ini` selects `xbusdma.pdd + xbusprotocol.ldd +
isa_if_driver.ldd;4` — **a 4-byte XBUS header precedes every ISI message**, the
link is UART2 + DMA + `Armio_Bit3`, and `IsaApi.dll` names the 36 Symbian-side
ISI object IDs (boot-critical: `SELFTEST_SERV`=1, `STARTUP_APPL`=7,
`DOS_SERV`=11, `LIGHT_APPL`=34) with a sync + checksum handshake before channel
opens. Storage: `MedDoc.pdd` → `DiskOnChip.dll` (TrueFFS, MBR-style partition
table); ESTART mounts `Composite`/`erofs`/`ELOCAL`, and RAM and MMC media
drivers are in the ROM for a patch route. `Dsp_image.dof` is referenced only by
`Bridgecfg.dll`/`Bal.dll`, never by a boot binary — the C55x can be absent.

**The phone side, resolved to a design.** The ISI message
layer is **published**: Nokia's own ISI headers ship under the Eclipse Public
License in the Symbian Foundation's `modemadaptation` package (archive.org;
1,330 files),
giving the header layout — media byte, receiver device, sender device,
resource, 16-bit length (counting everything after it), receiver object,
sender object, transaction ID, message ID (little-endian on the N900's internal
link) — plus the resource and message tables and the later generation's
startup-reason code. **Message IDs are stable from the 9300's 2002-era
generation (Gammu/gnokii) to the N900 (ofono)**: power/startup control 0x15,
phone info 0x1B, security 0x08, network 0x0A, subscriptions 0x10, battery
0x17, clock 0x19, lights 0x3A (which backs X's `LIGHT_APPL` reading); in the
power/startup family a response ID is request + 0x63. X's **4-byte XBUS header
is neither the ISI media/device bytes nor FBUS** (the ROM uses FBUS only for
the PC emulator); the closest published match is the N900 link's 32-bit
start-of-message word (command, length in 4-byte words, message number), and
the 9300 ROM pairs `ssi.pdd` with `xbus.ldd`, which points the same way. Still
needs the ROM: that header's exact contents, the sync + checksum handshake and
the two handshake GPIOs, the "auxiliary startup reason" message, and the
9300-generation Symbian-side object numbers (X's table). No open-source ISI
modem emulator or captured boot handshake exists anywhere. **Fake-CMT boot
order:** link sync + checksum → subscription and name registration → startup
reason ("normal") + "ready" → RTC, battery, power for the power/startup server
(object 11) → phone identity → graceful "no SIM"/"no service" → backlight
(object 34) → SELFTEST last unless the APE waits on it; every unknown request
gets the generic "not supported" reply and every message is logged as pcap for
Wireshark's ISI dissector.

**The flash, resolved to a plan.** The mDOC is a **Mobile
DiskOnChip G3**: `DiskOnChip.dll` checks chip IDs `0x0200`/`0xFDFF` (the G3
values in the M-Systems data sheet) and references exactly the register offsets
Linux's `docg3.h` reverse-engineered; it is TrueFFS "Symbian OS 6.2.0.0" (G4
needs ≥ 6.3.2). A 1 Gbit 3.3 V part points at the dual-die G3 (MD4331, two
64 MB dies) — the 115-ball package on Nokia's parts list and the `TH58…`
marking are still unexplained. The **register interface is documented well
enough to model** (the 160-page G3 data sheet, downloaded; `docg3.c` for the
flash command registers and BCH ECC), and **MAME already has a G3 device**
(`src/mame/tigertel/docg3.cpp`, BSD-3, one die, behind the non-working
Gizmondo driver) — the best base for a QEMU port. **The on-flash format is the
blocker**: the driver carries the `CNAND` signature of TrueFFS 6's proprietary
"saftl" layout; Linux documents only the older `ANAND`/`BNAND`, and the saftl
headers went out under NDA (linux-mtd, 2012) — so the ROFS and FAT16 files we
hold cannot be turned into a chip image without a real chip dump or a format
RE measured in weeks. Symbian side: `MedDoc.pdd` ("Media.DiskOnChip") attaches
to `DiskOnChip.dll` at run time; `EStartavalon.dll` mounts the composite
ROM + ROFS file system on Z: and then addresses local drives 5 and 6 (the
ROFS core and variant, unconfirmed); the mapping is hard-coded, there is no
`estart.txt`; the SDK has no kernel media-driver headers (`MedInt.pdd`, 2.7 KB,
is the smallest template). **Options, best first:** (1) **replace
`DiskOnChip.dll` in the ROM image with a stub** that forwards `MedDoc.pdd`'s
partition reads/writes to a small new QEMU device serving the ROFS core, the
ROFS variant and a writable FAT16 C: straight from the files already staged —
the work is RE of how MedDoc talks to TrueFFS (~10 KB of code), days,
medium-high confidence; (2) port MAME's G3 model and obtain a chip image from
a real 9300 or by letting TrueFFS format a blank chip inside the emulator;
(3) remap the drives to the MMC slot or a RAM drive by patching three binaries.
Open: whether the boot code verifies the ROM checksum (a patched ROM must pass
it); the third ID pair the driver accepts (`0x0400`/`0x0400`).

**The related-platform test: Siemens SX1 firmware on QEMU's
`sx1`.** The real SX1 Symbian 6.1 bootstrap *runs* (QEMU 8.2.2 from Debian
packages, firmware unpacked with `@sie-js/fw`) and hangs within 2 s polling a
GPIO "ready" input that nothing drives — the companion-chip handshake; the
original 2008 patch only ever claimed U-Boot and Linux. Also found: on 8.2.2,
32-bit writes to 16-bit OMAP1 registers land in the boot flash, CS3 is left
unmapped, and the flash reports width 4 with zero IDs where the firmware
expects 16-bit Intel parts. Lessons for `nokia9300`: real flash IDs/width,
correct 32→16-bit register access, the companion "ready" lines on GPIO and the
UART modem lines, all chip selects populated — before any firmware gets far.

**Symbian's own OMAP1510 platform code: not public** (SymbianSource mirrors
carry EKA2 BeagleBoard/OMAP3 adaptation only); Linux's Nokia 770 Retu/Tahvo
CBUS drivers **do not apply** — the OMAP in the 9300 has no CBUS. No prior RE of
Series 80 v2 firmware was found anywhere before ours.

**Homebrew and alternative-OS efforts: none on this device family, but a
usable precedent exists next door.** Nobody has ever
booted Linux or any other OS on a 9210, 9300, 9300i, 9500 or the related
7710. The one attempt, Psion's Arlo loader on a 9210 in 2001, died
`KERN-EXEC 3` (built for the wrong EKA generation) and was never retried;
an earlier 2000 proposal to port Linux to Ericsson's own StrongARM/EPOC32
communicator died before it started, for lack of released hardware
documentation — the same wall our schematic and service-manual
haul is what actually clears. So this route inherits no board
file, memory map or LCD init from anyone. The useful precedent is the
**Siemens SX1** (OMAP310, Symbian 6.1, its phone stack on a separate chip
reached over a UART — the same split as the 9300's CMT over XBUS): its
Linux port is GPL and in the mainline kernel, and two of its tricks
transfer directly. First, `ubootloader`'s `load_uboot.exe` is shipped a
second time as `\system\programs\starter.exe` on the MMC, so the ROM's own
boot chain — which runs `\System\Programs\Starter` on the 9300 too — launches it as the shell with **no ROM patch at all**; Psion's
Arlo does the same trick through `wsini.ini`. It is a cheap way to get a
fake-CMT test harness or a diagnostic shell onto the board without
touching Z:. Second, `linux-on-sx1`'s `ipc_dsy.h` documents the OMAP↔modem
power-up handshake as GPL-published message groups — a 6-byte header, a
ping/startup-reason exchange, an ACK that echoes group and command — which
corroborates the ISI design above for the CMT-over-XBUS peer from an
independent device family, even though the wire format itself is
Egold-specific, not Nokia ISI. Two Psion EKA1 emulators (WindEmu,
psionEmulators) document the exact class of boot wall Z2's `nokia9300`
board is stalled on: the ROM executing at physical 0 while expecting
`0x50000000`, a superpage carrying the hardware-variant ID, a kernel that
polls unimplemented registers and spins on busy flags, and a watchdog that
must be kicked or the board resets. **For the EKA2L1 route**, the same sweep turned
up open-source Series 80 / UIQ homebrew whose *source* is readable and
whose binaries are real non-Opera test content on the 7.0s ROM: `s2putty`
(MIT, still built for 9300/9300i/9500, drives `RSocketServ`/
`RHostResolver`/`RSocket` off the ROM's own ESock — the same app named in
under the EKA2L1 route), the 2005 ScummVM EPOC backend (GPL-2, shows the
S80 640×200 16-bit blit path), and Hannu Viitala's CDoom/C2Doom, EMame9210
and Frodo ports (GPL, SDL-on-EPOC).

**First light on the board.** The RAE-6 core ROM boots on
a new `-M nokia9300` machine in the fork (uncommitted, at
`/data/vms/sandbox/s80-qemu/qemu`, 12 files). Three blockers were found and fixed: the ROM is linked for physical
base `0x10600000`, not `0x10000000` (the bootstrap's literal pool is full of
`0x106xxxxx` addresses); two upstream OMAP1 model bugs — `omap_findclk`
aborting on clocks the pin-mux table names but never defines
(`mcbsp3.clkx`/`clk32k_out`), and `omap_intc` only lowering its output on a
`CONTROL.NEW_IRQ_AGR` write, which EKA1's tick handler never issues, producing
625,668 IRQs/min; plus the 1510 JTAG ID `0x1B47002F` and the LCDC
palette-offset fix. With those in: the MMU comes on, the 64 Hz `Timer32K` tick
runs, 249 executive SWIs execute, UART3 prints 25 bytes of debug output (mostly
blank lines), and the USB W2FC client controller initialises. In 60 s of
running it never touched UART2 (XBUS), the mDOC window or the LCDC — it stalls
in kernel-extension start-up before the file server. Suspects: the USB driver's
retry loop against a zero-reading stub, or an XBUS handshake poll on
GPIO8/ARMIO3. Idle `WFI` is a no-op on `ti925t`, so the guest burns a full host
core while stalled. Build: 5 min 26 s cold at `-j8`; the `ccache` masquerade
(`PATH=/usr/lib/ccache:$PATH`) works once it is on `PATH`.

**Ranked risks (J, K, M agree):**
1. **The CMT has to answer.** The APE is the "system slave"; reset, startup
   reason, RTC, battery, backlight, power key and "no network" all arrive over
   the XBUS + ISI link (`Custom.ldd`: "APE-CMT channel has not been opened",
   "Auxiliary startup reason has not been passed"). The message layer is now
   documented (Nokia's EPL ISI headers — see "The phone side, resolved to a
   design"); what remains RE is the 4-byte link header, the sync/checksum
   handshake and the startup-reason message — drivers in hand in the ROM.
2. **mDOC/TrueFFS** for the ROFS partitions and C: — resolved to a plan: stub
   `DiskOnChip.dll` and serve the partitions from a small QEMU device (see "The
   flash, resolved to a plan"); a full G3 model needs a chip image nobody can
   synthesise (saftl is NDA).
3. **DSP bridge at boot** — a fake C55x responder if a boot-time server waits
   on the mailbox.
4. **Small protocol REs**: COP8 keyboard, the two uWire panels, codec I2C.
5. **Trivial**: OMAP1510 IDs, LCDC one-liner, `ti925t` WFI fixes, the SDRAM
   load shortcut, the 6×5 key map.
6. **Museum plumbing**: OMAP vmstate before any `golden`; the bus-less
   `mamectl/1` keypad device; an audio codec device for `-audiodev dbus`.

Effort: weeks of fork work with the RE of (1) as the unknown; it removes every
HLE-maturity question of Route 1 and delivers the firmware exactly as shipped.

### Not taken: The SDK's WINS emulator under Wine, in nspawn (fallback only)

The Series 80 SDKs contain the whole Symbian OS 7.0s / 6.0 Series 80 build
compiled for x86 (`epoc32/release/wins/udeb/epoc.exe`), skin included, with Opera,
Documents, Sheet and Desk present. Under Wine in an nspawn sandbox this
would be host-native and show the genuine Series 80 UI — but it is the
developer kit's debug build, not the device firmware, so it was ruled out as an exhibit. Evidence for Wine is thin and old:
GnuPoc ran the 9210 SDK emulator under 2001–2009 Wine ("boots but fails to
progress beyond the Extras dialog"), EPOC R5's `wine EPOC.EXE -Me32-sys.ini`
works, nothing at all is recorded for Symbian 7.0s, and the one modern AppDB
entry (S60 5th Ed, a different kernel) fails on Wine stubs. Wine is installed on
neither CT950 nor labhost (Debian 13). Installers do not run under Wine — install
on Windows once, copy the `Epoc32\` tree. The C++ SDK's emulator networking
needs a promiscuous-mode Ethernet NIC (release notes; no "WinsockLayer" exists).

### Not taken: The SDK emulator inside a KVM Windows guest — REJECTED

Nearly everything is proven verbatim (`--like winxp`: device set, `loadvm`
golden, auto-start at logon, retronet tap + guard chain) and it would be the
fastest thing on a screen — but it is the bridge shape the host-native rule
retires (a whole licensed Windows guest + second scanout per station, forever),
it spends the Windows-licensing carve-out on a non-Windows exhibit. Kept here so nobody proposes it again.

### The 9210 (Series 80 v1)

No ROM dump exists anywhere public; EKA2L1 has no v1 device entry; the DCT4
flash files are staged but unconvertible with any known tool; the SoC is
unidentified. Realistic sources: dump an owned 9210 with SDumper (the wiki's
EKA1 dumper — untested on v1), or reverse the RAE-3 flash format.

## Dead ends (do not repeat)

- romphonix.org is offline (port 80 times out, 443 refused, from CT950 and
  labhost); Wayback has the directory listing but no `.7z` captures; the files.dog
  mirror predates the EKA2L1 category. Use the MEGA mirror.
- `7z l` on the Nokia InstallShield `.exe` fails without `-t#`; neither 7z nor
  cabextract opens `ISc(` cabs — use `unshield`.
- EKA2L1's `--listapp` prints nothing; `--help` does not exit; device install has
  no CLI; the AppImage needs `--appimage-extract` (no FUSE in CT950).
- WineHQ AppDB is behind Anubis, gnupoc.sourceforge.net and
  stevelitchfield.com behind Cloudflare JS challenges — WebFetch/curl fail,
  Playwright Chrome renders them.
- The Symbian SIS collection on archive.org (`symbiansis`) is Series 60 only.
- Agile Messenger is Series 60 only; "WinsockLayer" is not a thing in these SDKs.

## Media manifest (labhost, museum-private)

| What | Path under `/data/assets-staging/symbian-s80/` | Bytes | Hash / note |
|---|---|---|---|
| EKA2L1 dump 9500 [ROM + Z] | `eka2l1-dumps/Nokia_9500_Communicator_(S80v2)_[ROM_+_Z].7z.mega-enc` | 19,604,091 | sha256 of blob `d784fbee…aed92b4`; decrypt key in session report only |
| EKA2L1 dump 9300i [ROM + Z] | `eka2l1-dumps/Nokia_9300i_(S80v2)_[ROM_+_Z].7z.mega-enc` | 21,618,000 | `ad2b505e…a6951f2` |
| EKA2L1 dump 9300 [ROM + RPKG] | `eka2l1-dumps/Nokia_9300.7z.mega-enc` | 32,759,619 | `eb802531…fcaa5be7e6` |
| Nokia service firmware, 5 devices | `firmware/{9500-RA-2,9300-RAE-6,9300i-RA-8,9210-RAE-3,9210i-RAE-5}/` | 433 MB | — |
| Series 80 v1 SDK 1.2 (9210) | `sdk/Nokia_9200_Communicator_Series_SDK_1_2_Installer.zip` | 250,723,198 | `78c7e202…c536db`; extracted at `sdk/extract-9210installer/` |
| Series 80 DP 2.0 SDK, C++ | `sdk/S80_DP_2_0_SDK.zip` | 131,052,274 | `f07c5e3b…1b23fad`; extracted at `sdk/extract-s80dp20/` |
| Series 80 DP 2.0 SDK, Personal Profile | `sdk/S80_DP_2_0_PP_SDK.zip` | 154,099,386 | `7c9dee30…7ed5e30c9`; cab staged, not extracted |
| `unshield` 1.6.2 static | `sdk/unshield-static` | ~60 KB | the only tool that opens `ISc(` InstallShield cabs |

## Sources

- EKA2L1: https://github.com/EKA2L1/EKA2L1 (PRs #473, #475; issue #382; commit
  `6e3f90b7`; wiki "Dumping the ROM and ROFS"; quickstart
  https://eka2l1.github.io/quickstart/basic/installdevice/); community wiki
  https://eka2l1.miraheze.org/wiki/S80
- Dumbphone Repository readme/changelog: https://archive.org/download/romphonix/
- Nokia firmware: https://archive.org/details/Nokia_DCT4_firmwares,
  https://archive.org/details/nokia-9210-arch, `nokia-phone-firmwares`
- SDKs: https://archive.org/details/nokia_sdks_n_dev_tools,
  https://archive.org/details/nokia_sdks_n_dev_tools3,
  https://archive.org/details/nokia-9210sdk; index
  https://github.com/mrRosset/Symbian-Archive
- Devices: https://en.wikipedia.org/wiki/Nokia_9500_Communicator,
  https://en.wikipedia.org/wiki/Nokia_9300, https://en.wikipedia.org/wiki/Nokia_9210_Communicator,
  https://en.wikipedia.org/wiki/Series_80_(software_platform),
  https://lpcwiki.miraheze.org/wiki/Nokia_9500_Communicator; user guides
  https://archive.org/details/manuallib-id-2586523 (9300/9500),
  https://ia903204.us.archive.org/1/items/manualsbase-id-61122/61122.pdf (9210)
- QEMU: https://qemu.readthedocs.io/en/master/system/arm/sx1.html;
  `docs/about/removed-features.rst` (cheetah, n800/n810 removed in 9.2)
- MAME: https://github.com/mamedev/mame/tree/master/src/mame/nokia,
  `src/mame/psion/psion7.cpp`, `psion5mx.cpp`
- Wine: https://gnupoc.sourceforge.net/, https://www.martin.st/symbian/,
  https://gist.github.com/tuxology/3bc4f18d1152c67871b2
- Series 80 software: https://stevelitchfield.com/commarchive.html,
  https://my9210.bs0dd.net/, https://allaboutsymbian.com/news/item/Updated_Agile_Messenger_3_now_available.php
- Prior-work forks: yeatse's `ios-next`
  https://github.com/yeatse/EKA2L1 (branch `ios-next`); EKA2L1-WEB
  https://github.com/zixing131/EKA2L1-WEB (AGPL-3.0); s2putty
  https://github.com/shinovon/s2putty
- Homebrew and alt-OS precedent (the QEMU route): SX1 Linux port
  https://github.com/vovan888/linux-on-sx1, mainline board file
  `arch/arm/mach-omap1/board-sx1.c`; Arlo (SourceForge `linux-7110`
  project, "Arlo Source"); WindEmu blog
  https://wuffs.org/blog/building-a-psion-emulator; PsiLinux/Arlo-9210
  thread https://marc.info/?l=linux-arm&m=97583966203880&w=2
