# Commodore Amiga 500 + Workbench 1.3 — gallery station notes (`amiga`, udp 54118)

**Guest:** a **Commodore Amiga 500** (Motorola **68000**, OCS chipset, 512 KB chip
+ 512 KB slow RAM) booting **Workbench 1.3** from floppy on **Kickstart 1.3**.
**Host-native, no X** since 2026-12-23: the lab's FS-UAE fork
(`kernel-hive/integrated`, 3.2.35) runs directly on labhost through the shared
launcher `streamhost/stations/fsuae-native/x11-runtime.sh`, like `a1000`, `a3000`
and `amigaos35`. Frames come from shared memory at 640x512, keys and the pointer
go in through the control socket, sound comes out through a FIFO.

> **Distinct from `aros`** (native AROS on x86, a reimplementation), **`a1000`**
> (the first Amiga, Workbench 1.2), **`a3000`** and **`amigaos35`**.

## How it runs

| | |
|---|---|
| Emulator | `assets/amiga/fsuae-native/` — the station's own copy, same bytes as `a1000`'s (`build-fsuae-native.sh`, `FSUAE_STATION=amiga`) |
| Knobs | `streamhost/stations/amiga/station.env.fixture` |
| Media | `scripts/build-guests/tiles/amiga.sh` → `assets/amiga/{kick13.rom,workbench13.adf}` |
| Golden | `stations/amiga/disk/workbench13.adf` + `stations/amiga/sta/Default/Saved State 1.uss` + `FS_UAE_MOUSEHACK_ADDR` |
| Reset | relaunch: a fresh copy of the golden floppy, then the savestate. Desktop in about 1 s; a cold boot takes over a minute |

**The golden is three things that belong together.** Workbench writes to its
floppy while it boots, so the floppy in `disk/` is the one saved with the machine,
not the pristine image. The savestate names the floppy by absolute path. The
mousehack address tells the emulator where the restored guest keeps its pointer
block; without it the absolute pointer is dead after a restore. Recapture:

```sh
ssh lab 'systemctl stop streamhost@amiga'
scripts/dev/labrun -c 'bash /data/kernel-hive/scripts/build-guests/tiles/amiga.sh --bake'
ssh lab 'systemctl start streamhost@amiga'
```

It keeps the previous pair as `*.prev` and prints the address the fixture must
carry (`00c02750` on every bake so far).

## What was measured (2026-12-23, on the framebuffer)

- **Pointer 1:1.** Seven `MOVEA` targets across the screen; the arrow's red pixels
  sat at the same (-2, +2) from every target that leaves them visible.
- **Mouse.** Double-click opens the Workbench1.3 disk and the Shell; the right
  button pulls down the Workbench menu. FS-UAE samples the buttons once a frame, so a
  press must last: one 10 ms click in three was lost on 2026-12-23 and a 10 ms
  double-click did nothing. `SH_BTN_MIN_HOLD_MS=150` stretches them, but only from the
  daemon build that has `btn_dwell.rs`: before it the mamesock sink ignored the setting.
- **Keys.** `makedir` and `dir` typed into the Shell.
- **Sound.** The drive's clicks and motor reach the FIFO (peak 21844 of 32767).

## Traps

- **FS-UAE keeps the first value of a repeated option.** The shared launcher passes
  `--floppy_drive_volume=0`, so a volume in `FSUAE_NATIVE_EXTRA_ARGS` is ignored
  and the drive is silent. It goes in `FSUAE_NATIVE_MEM_ARGS`, which comes first.
- **Floppy writes escape the reset by default.** Without
  `--writable_floppy_images=1` FS-UAE leaves the ADF alone and writes to
  `/root/FS-UAE/Save States/Default/<adf name>.sdf`. That file survives every
  relaunch and is shared by every FS-UAE process on the host. Three rigs booting at
  once corrupted it and Workbench stopped at "Error validating disk".
- **The disk is the Danish Workbench** ("A500/A2000 DK Workbench disk") with the
  Danish keymap: `:` is Shift+`.`, and Shift+`;` gives `Æ`.
- **The boot looks finished when it is not.** The AmigaDOS window stands still for
  half a minute before the desktop appears. Wait for the disk icon, not for a still
  picture.

## Rollback to the kiosk

Until 2026-12-23 the station was a Debian 12 guest running the distribution's
FS-UAE 3.1.66 in a window. The mouse went through as relative motion, so the
Amiga's pointer drifted 75 to 180 pixels away from the visitor's. The kiosk's disk
(with its `golden` snapshot) and launcher are kept in the station dir as
`overlay.qcow2.debridged-bak` and `qemu-streamhost.sh.debridged-bak`.
[`../lab/DEBRIDGE-ROLLBACK.md`](../lab/DEBRIDGE-ROLLBACK.md) has the three moves; the
repo side is a revert of the conversion commit.

## License / media provenance (copyrighted media — free in this private collection; binaries NEVER committed)
The Kickstart ROM + Workbench ADF are copyrighted Commodore/Cloanto property,
**free to use in this private home-lab collection** (same stance as the OS/2,
Win9x, NeXTSTEP stations). The only rule: don't re-distribute those copyrighted binary
media files via the GitHub repo. They are **gitignored** (`*.adf`, `*.rom`, `Kickstart*.rom`,
`kick*.rom`) and live in `/data/vms/streamhost/assets/amiga/` and the media archive.

- **Kickstart 1.3 rev 34.005** (A500/A1000/A2000/CDTV), 262 144 bytes,
  md5 `82a21c1890cae844b3df741f2762d48d`. Source: archive.org item
  **`commodore-amiga-firmware`**, file
  `Kickstart v1.3 r34.005 (1987-12)(Commodore)(A500-A1000-A2000-CDTV)[!].zip`.
- **Workbench 1.3 (34.20) Boot disk** (Commodore, 1988), 901 120-byte ADF,
  md5 `d10f4907697c4eafcf976b4ef6ea829b`. Source: the **emu-france amigamuseum**
  preservation mirror (`Workbench 1.3 (34.20) - Boot (Commodore) (1988).zip`).
  (archive.org has the Kickstart firmware set but no readily-locatable *bootable*
  WB1.3 boot ADF — hence the emu-france preservation mirror for the disk only.)

## Curated metadata (for the UI placard)
- **Year:** Amiga 500 = **1987**; Workbench/Kickstart 1.3 = **1988** (rev 34.x).
- **Lineage:** Commodore's best-selling Amiga — Motorola **68000** @ 7 MHz + the
  custom chipset **Agnus/Denise/Paula** (blitter, copper, 4-channel sampled sound,
  4096-colour HAM). The multitasking **AmigaOS**/Workbench was years ahead: a
  colour, mouse-driven, pre-emptively multitasking desktop on a home computer.
- **One line:** *"A 1987 home computer whose custom chips (blitter + copper +
  4-channel Paula sound) gave it colour multitasking and arcade graphics the PC
  and Mac couldn't touch for years."*
- **Iconic era software:** Workbench 1.3, the AmigaDOS CLI, Deluxe Paint,
  the boot "insert disk" hand, the famous floppy-drive click.
- **archetypeHint:** **wedge-beige** — the low-profile beige A500 "wedge" keyboard-
  computer with a chunky external floppy and a 1080 CRT.
