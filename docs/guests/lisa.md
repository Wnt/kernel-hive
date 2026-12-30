# Apple Lisa — Lisa Office System 3.1 — gallery station notes

Status: **LIVE, host-native, SANDBOXED** since 2026-09-09 (main d0a8905e, reset-proven) — LisaEm 2.0.0
running inside a systemd-nspawn container on labhost, the daemon capturing a
pinned 720x498 Xvfb whose root is the aspect-corrected Lisa screen. Wave
record: [`../lab/LISA-WAVE.md`](../lab/LISA-WAVE.md).

**Guest:** an emulated **Apple Lisa 2** (Motorola 68000 at 5 MHz, 1 MB RAM,
boot ROM rev H of 24 February 1984, a 5 MB ProFile on the motherboard parallel
port, no expansion cards) booting **Lisa Office System 3.1** — Apple's last
Lisa release — from a ProFile image that carries the seven Lisa tools
(LisaWrite, LisaDraw, LisaCalc, LisaGraph, LisaList, LisaProject, LisaTerminal)
plus the Clock and Calculator desk accessories. No network of any kind: a 1984
Lisa has no TCP/IP, so there is no retronet web plane and no IM client; the
retronet reservation `10.99.0.41` is held only as the plane's uniqueness
ledger.

> Lineup position: after `alto` and `star` (Xerox) and before `macos`
> (Macintosh). It is the document-centric desktop between them — the one the
> Macintosh simplified.

## Identity and source

- Public ID / tile directory: `lisa`
- Reserved slot / UDP port / VMID: `193` / `54193` / `193`; Xvfb display `:93`
- Archetype: `beige-tower-crt`; scene tuple `pizzaBoxB,compactA,keyboardA,paramMouseC`
- Media (staged under `/data/vms/sandbox/lisa/media/`, hash-verified, **never
  committed**; the builder `scripts/build-guests/tiles/lisa.sh --fetch`
  re-creates all of it):
  - `LisaEm-2.0.0-2026.01.25-Linux_x86_64.AppImage` — 5 343 736 B, sha256
    `a9dc5674fbbb0174920b21e8b8a6c543074e239f205af1cdd61ca17628e2ade8`, from
    github.com/arcanebyte/lisaem release 2.0.0 (Ray Arachelian, GPL-2.0).
  - `lisa2.zip` (MAME 0.264 romset) — 30 822 B, sha256
    `3f324d5f041c8f1e70210bf278b4d963550730e75c4fcd24214f4b16bbce3034`, from
    archive.org item `mame-0.264-roms-non-merged`. The rev H halves
    `341-0175-h` (high, CRC adfd4516) and `341-0176-h` (low, CRC 546d6603) are
    byte-interleaved into LisaEm's 16 384-byte `lisaboot-revH.rom`, sha256
    `4eb245a5a133a202cb07757a7430437a996d91acddfba2c1a3b787e8b5b9d8f5`.
  - `LisaEM_LOS3.1with7LisaApps.zip` — 5 131 254 B, sha256
    `3536d79794b121614015b95705e9f63767a7c37cfb82a307f5c397ab4a563aad`, from
    archive.org item
    `apple-lisa-profile-hd-disk-images-for-lisaem-and-idle-lisa-office-system-3.1-lis`;
    inside, the 10 350 676-byte DC42 ProFile image (sha256
    `bbc97e82d544050c156057fd80e28a7f66a8e24429e7ed28442fe9d62b84e2ae`) that is
    the station's golden disk, unmodified.
  - `los-3.1-en.zip` — 1 195 960 B, sha256
    `7cc3b9e1b62ae49ec3e520be915383c63c9516d638570a70599c3e2e798a57f3`, from
    archive.org item `los-3.1-en`: the five 419 284-byte DC42 install floppies,
    staged for provenance and a from-scratch rebuild.
- License class: preservation-source, copyrighted (Apple). Private exhibit
  only; never redistribute the bits. LisaEm itself is GPL-2.0.

## Emulator decision

**LisaEm 2.0.0**, run as a plain X11 application: the upstream Linux AppImage
extracted, with its `lisaem` binary replaced by one built from the same tag plus
`scripts/build-guests/emulators/lisaem/*.patch`
(`scripts/build-guests/emulators/build-lisaem.sh`). The alternative, MAME's `lisa2` driver (present in labhost's
MAME 0.276), is dead by inspection: `-listslots`/`-listmedia lisa2` expose two
Sony floppy drives and no ProFile, and the Office System installs and boots
only from a ProFile. Not raced.

LisaEm has no headless mode, no shm frame export and no control socket, so
this station is the x11-capture shape (`SH_CAPTURE=x11`,
`SH_INPUT_BACKEND=x11test`, `SH_X11TEST_ABS=1`) like `amix` — but with no
guest X server and no warp: LisaEm maps the host X pointer 1:1 onto the Lisa
mouse, so absolute XTEST motion in root coordinates IS the Lisa pointer.

## Pinned machine (LisaEm config template, `assets/lisa/lisaem.conf.template`)

- `ROMFILE=` rev H boot ROM; `ioromver=a8`; `MemoryKB=1024`; `cheatromtests=1`
  (LisaEm skips the ROM's slow self-tests); `hle=1`.
- `[parallelport] parallelport=PROFILE path=` the launch's fresh copy of the
  golden image; the three card slots empty.
- Command line: `-s-` (no skin) `-z 1.0` `-o-` (video top-left) `-p` (power on)
  `-c <conf>`.

## Sandbox (the operator's host-application rule, 2026-09-09)

LisaEm's menus and GTK dialogs are host user interface, so it runs inside a
`systemd-nspawn` container started by `streamhost/stations/lisa/x11-runtime.sh`:
private PID, mount, network (only `lo`) and user namespace (host uid range
200000..265535, so "root" inside is unprivileged on the host); a read-only
rootfs skeleton (`assets/lisa/rootfs`) with the host's `/usr`, `/etc/fonts`,
`/etc/ld.so.cache` and `/etc/alternatives` bound in read-only and the asset
directory at its own path (so `/proc/<pid>/exe` reads as the host path and the
daemon's `SH_IDLE_PAUSE_PROC_MATCH=assets/lisa/lisaem` still matches);
capabilities dropped and `@mount` syscalls filtered exactly as the `medley`
sandbox does; writable only `work/` (this launch's ProFile copy, LisaEm's
config, logs) and `x11/` (the Xvfb socket directory, bound to the container's
`/tmp/.X11-unix`). The host symlinks `/tmp/.X11-unix/X93` to that socket so the
daemon's `DISPLAY=:93` reaches the sandboxed server. `lisa-inner.sh` is PID 2
inside: Xvfb, LisaEm, window placement, the boot click.

Proven on the rig (2026-09-09): inside the container `id` is uid 0 mapped to
host 200000, `ip link` shows only `lo`, `/proc` lists five processes, `/data`
and `/etc/shadow` do not exist; from the host LisaEm runs as uid 200000 with
exe `/data/vms/streamhost/assets/lisa/lisaem/usr/local/bin/lisaem`.

## Geometry (measured, `docs/lab/LISA-WAVE.md`)

- Skinless LisaEm draws the aspect-corrected **720x498** Lisa video (the real
  Lisa's 720x364 frame buffer has 1.5:1 pixels) inside a 1020x720 frame with
  a GTK menubar above and a status bar below.
- A `gtk.css` in the station's own `XDG_CONFIG_HOME` collapses the menubar to
  2 px; the window is resized to 720 wide (video at x=0) and moved to
  y=-42 (2 px of menubar + a 40 px band LisaEm keeps under it); Xvfb is
  720x498, so the captured root is exactly the Lisa screen. **Only a negative
  Y move is safe** — a negative X offset made GDK drop every button event while
  motion still worked.
- The same `gtk.css` hides GTK's overlay scrollbar, which otherwise stays over the
  right edge of the Lisa's screen once the pointer has been there.
- LisaEm's own menus are the collapsed strip above the root: unreachable by
  pointer, reachable by keyboard accelerators only — which is why the sandbox
  exists.

## Boot and reset

The rev H ROM stops at its `STARTUP FROM` menu (floppy / ProFile) because the
PRAM has no default boot device. `lisa-inner.sh` clicks the ProFile icon at
(55,93) four seconds after launch; LOS 3.1 shows its "Wait" splash and reaches
the desktop **~120-150 s** later at the emulated 5 MHz (the LOS Preferences
window's "Select Defaults" panel has a "Start Up From: Profile" checkbox that
would write the PRAM and remove the click — OPEN). `SH_RESET_MODE=relaunch`:
the launcher kills the container (nspawn pid, verified through
`/proc/<pid>/exe`), copies `disk/lisa-profile.dc42.golden` fresh and cold-boots.
LisaEm has no save state: a reset returns the desktop LOS wrote at its last clean
shutdown.

The golden is the archive.org image with two things put on its desktop
(2026-12-26): a LisaWrite sheet called "Letter" and a LisaDraw pad, sha256
`a5e78dfc5edcf73703f951e7583f10370c7dac8ca76e9ff583fd42ff8de7138b`. The untouched
image, which `tiles/lisa.sh` still fetches and checks, is beside it as
`disk/lisa-profile.dc42.golden.bak-20261226-era-apps`. To change the desktop: arrange
it on the running station, then shut the Lisa down cleanly. LisaEm's menu bar lies
above the visible screen: move its window to 0,0 with `xdotool` inside the
container's display, open the Key menu and choose Power Button. When the Lisa is off, copy
`work/profile.dc42` over the golden.

## Idle pause

The daemon SIGSTOPs LisaEm 60 s after the last visitor leaves. LisaEm paces the
68000 against a host stopwatch that keeps running meanwhile, and upstream
replays all the missed time on resume: flat out, in back-to-back timer slices
that leave GTK no turn to deliver pointer motion or paint a frame. After an
85-minute pause a visitor's arrow did not move for a whole 27 s visit although
every motion event had reached the X server (2026-12-26).
`0001-pointer-after-pause-and-bursts.patch` drops host time the 68000 fell behind
by more than 400 ms instead. The symptom to recognise: `xdotool getmouselocation` follows,
the Lisa's arrow does not, and `lisaem` uses 100 % of a core instead of ~22 %.

The same patch drops the motion-hint mask wxGTK sets on its windows. With hints,
moves that arrive bunched (a stalled mobile link delivers them that way) are lost
behind the first one, and the arrow stopped there until the next move.

## Pointer speed

Until 2026-12-30 the arrow trailed the pointer by up to a second, although the
X pointer moved at once. Three causes, all in LisaEm, fixed by
`0002-office-system-pointer-speed.patch` and `lisa-inner.sh`:

- The mouse code sent the Lisa only a small part of the distance left (a
  60-pixel move started with a report of 1 to 3) and skipped most turns near the
  target. It now reports what is left every time. Office System 3.1 asks for a
  report every 16 ms (5 MHz) and scales it: more than 8 counts (across + down)
  move the pointer 3/2 across and 1/1 down, 8 or fewer 1/1 across and 2/3 down.
- The Office System draws its arrow through a mapping that does not mark LisaEm's
  video RAM as dirty, so the arrow was painted only by the forced refresh, about 7
  times a second. The refresh now compares the video RAM with what was last painted.
- The 68000 ran in 100 ms slices. `lisa-inner.sh` writes `emutime=20`, `emutick=10`
  to `~/.lisaem`.

Measured on a clone (Xvfb, framebuffer): a 60-pixel move reached its target after
about 900 ms before and 50 ms after; a 400,-200 jump after about 1000 and 80 ms.

A button now waits until the arrow has arrived (at most 8 reports without progress),
so a click right after a fast move lands where it was made.

## Input

- Pointer: **absolute**. `SH_X11TEST_ABS=1` moves the host X pointer to root
  coordinates that are Lisa pixels; the Lisa's own arrow lands on the
  commanded pixel (proven on the ROM menu icon, the Preferences icon and its
  check boxes, the Disk icon and folder icons). Buttons over XTEST with
  `SH_BTN_MIN_HOLD_MS=250`: xdotool's instant press/release never registered
  on LisaEm, a 150 ms hold did every time. The same knob is the minimum GAP
  between two presses, and the gap needs more: with 150 ms a visitor's quick
  double-click only selected the icon (gaps of 100 and 200 ms failed, 250 ms
  and more opened it), so the floor is now 250 ms, the daemon's maximum. Proven
  2026-12-23: 11 of 11 double-clicks of 90 ms presses opened or closed their
  window.
- Keyboard: XTEST keys into LisaEm (the display's US layout), pacing 40/40.
  Proven in a LisaWrite document (2026-12-23): capitals, digits and
  punctuation land.

## Rest state

The Office System desktop as the pristine image boots it: grey stipple
desktop, the Desk / File/Print / Edit / Housekeeping menu bar, Preferences,
Wastebasket and Clipboard icons along the bottom, the ProFile "Disk" icon at
the bottom right. Double-clicking Disk opens the folders for the seven tools
and the desk accessories; each tool folder holds the tool and its stationery
pad — tear a sheet off the pad to make a document.

## Checkpoint

None (LisaEm has no save state). Golden = `disk/lisa-profile.dc42.golden`
(sha256 above) + the LisaEm 2.0.0 AppImage + `assets/lisa/lisaem.conf.template`
+ the rev H ROM: ONE combination (rule 6). `bootrec-tiles.conf` is not armed
for this station (no vmstate; `resetMode=relaunch`).

## Known gaps / OPEN

- PRAM default boot device (removes the launcher's click): set "Start Up From:
  Profile" in LOS Preferences → Select Defaults, power the Lisa off cleanly so
  LisaEm writes the `[pram]` block, and ship that block in the config template.
- Standby: the fixture freezes LisaEm (SIGSTOP) 200 s after launch when no
  viewer is connected; the first session wakes it. LOS's own clock will be
  wrong after a long freeze — cosmetic.
- No audio (`SH_AUDIO=off`): the Lisa's beeper is not exhibited.
- Type-in demo: none yet; a LisaWrite document must be open first.
