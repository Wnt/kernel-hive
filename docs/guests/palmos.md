# palmos guest

Status: **LIVE** on `/os/palmos` since 2026-09-20. Host-native MAME — no QEMU,
no guest OS filesystem, no network. See `docs/lab/PALMOS-WAVE.md` for the wave
brief and the measurements behind the choices below.

## Identity and source

- Public ID / tile directory: `palmos`
- Slot / UDP port / VMID: `207` / `54207` / `207`
- Machine: **PalmPilot Professional** (1997) — Motorola MC68328 "DragonBall"
  @ 16.58 MHz, 1 MB RAM. MAME 0.289 driver `palmpro`, `src/mame/palm/palm.cpp`
- OS: **Palm OS 2.0 Professional, English**
- ROM: `palmos20-en-pro.rom`, 1 048 576 B, SHA-1
  `535bd9548365d300f85f514f318460443a021476` — byte-exact for the `2.0epro`
  BIOS option the driver defines. Sourced as `Palm-OS-2.0-Pro-en.rom` from
  https://palmdb.net/app/palm-roms-complete, staged at
  `/data/assets-staging/palmos/roms/` on labhost. **Never committed.**
- Scene body: `phoneDock` / `palmPda`

**Why not the Palm III.** The wave opened on `palmiii` with Palm OS 3.3. That
combination boots and draws its splash into guest RAM but never enables the
MC68328's LCD controller, so the screen stays blank forever — measured, and the
same is true of 3.0/3.5/4.0 across `palmiii`, `palmiiic` and `palmm100`. Palm
OS 2.0 on this hardware displays correctly. The wave doc has the register
trace.

## Surface

Published surface is `160x220`, the driver's own visarea. The **LCD is only the
top 160x160**. Rows 160..219 are the printed Graffiti silkscreen — unlit on
real hardware too, so a blank strip there is correct, not a fault — but they
are part of the digitizer, so the Applications / Menu / Calculator / Find
buttons along it are tappable. That is the only route back to the Launcher
from an app. The page's device drawing lays the print over the picture, and the 3D
model has it on its glass.

## Pointer

Absolute pen, no cursor. `MAME_CTL_ABS=1` with tags `:PENB,:PENX,:PENY` and
`MAME_CTL_SCREEN=160x220`; `MOVEA` writes the `IPT_LIGHTGUN_X/Y` ioport fields
directly. Accuracy is exact by construction — the savestate was calibrated with the pointer patch's own map — leaving only the pen field's 161
steps: ~1.0 px across, ~1.37 px down.

PROVEN 2026-09-20 over the real ctlsock: six Launcher icons (Address, Date
Book, Memo Pad, To Do List, Expense, Security) each opening the intended app,
plus the silkscreen Applications button returning from each.

## Buttons

`palmos.keymap` maps the machine's own seven buttons, and the device drawing
(`spa/src/ui/device/palmpilot/drawing.ts`) and the 3D model press them: F1-F4
are Date Book, Address Book, To Do List and Memo Pad, F8 is power, the arrows are the
scroll buttons. There is no keyboard on a PalmPilot; text is Graffiti, or Palm OS's
own on-screen keyboard (the "abc" and "123" corners of the writing area).

## The emulator

`scripts/build-guests/patches/mame-mc68328-palm.patch` is what makes the machine
usable; its head says what was wrong and why. With it the guest runs at real time on
about half a core. Taps of 40-120 ms all land. Power switches it off and on.

## Scene and reset

The scene is the **Applications Launcher**, in the golden savestate
`<station>/sta/palmpro/golden.sta`, restored with `-state golden` at start and by an
in-process `LOADST` at a visitor's reset, in well under a second.

Two things are set in it. The pen is calibrated with the pointer patch's own map. And
the auto-off time, the word at `$156` that `SysSetAutoOffTime` writes, is zero: never.
Palm OS's own Preferences offer only one to three minutes.

## The savestate

MAME refuses a savestate made by a machine with other devices, so make a new one when the
emulator or its arguments change. On a clone, with the station's environment:

```
MAME_NATIVE_BAKE=1 \
MAME_NATIVE_ARGS="-bios 2.0epro -plugins -autoboot_script <clone>/palmos-boot.lua" \
  bash <clone>/x11-runtime.sh
```

`scripts/coldboot/palmos-boot.lua` (copy it into the clone's directory: the confined
emulator sees nothing else) taps through the calibration, opens the Launcher and prints
"Applications Launcher reached" to `mame.log` after about 24 seconds of the machine's
time. Then `PAUSE`, `SAVEST golden` and `RESUME` on `ctl.sock`. Without
`MAME_NATIVE_BAKE=1` the state directory is read-only and `SAVEST` answers "busy". Start the
clone again without it, look at the picture, and copy the state to the station.
`checkpoint-guard` does not handle MAME.
