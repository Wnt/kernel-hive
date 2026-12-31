# vaxstation guest

A VAXstation II/GPX of 1986 with VAX/VMS 5.5-2 and DECwindows, in one emulator that draws on its own graphics card.
It stands beside [`openvms`](openvms.md), the OpenVMS of 2024, whose desktop needs a second machine for its display.

- Slot / UDP / display: `163` / `54163` / `:163`; container uid base 3342336
- What runs here: Xvfb 1024x864 and SIMH's `microvax2`, in a systemd-nspawn container without a network
- Input: absolute pointer over XTEST (see [Pointer](#pointer)), keys over XTEST
- Reset: relaunch, a fresh copy of the disk and SIMH's own RESTORE (see [The saved desktop](#the-saved-desktop))
- Builder: `scripts/build-guests/tiles/vaxstation.sh`; assets `/data/vms/streamhost/assets/vaxstation`
- Credentials: `SYSTEM` / `password`, those of the kit
- Wishlist: issue #127

The container's Debian tree is the PERQ's (`assets/perq/rootfs`), read-only under a throwaway overlay, for Xvfb and
SDL2. **Do not remove or replace that tree without starting this station afterwards.**

## What is emulated

- [tenox7/simh](https://github.com/tenox7/simh) 7a3e8e2: a fork of SIMH in which the GPX card (QDSS, VCB02) works. It also
  has a control server for AI agents, which stays off here (`SIMH_MCP=0`).
- `scripts/build-guests/vaxstation/simh-vaxstation.patch`: the pointer, and SAVE and RESTORE of a machine with this card.
- `scripts/build-guests/patches/simh-idle-after-host-stop.patch`: the clock after the daemon has stopped the process.
- The disk is the kit `vaxstation2gpx-vms552-simh` of osarchive.dmtr.ru: VMS with its languages, office programs and games.

## Pointer

The VAX's mouse is relative. `set vs track` steers it so that the VAX's pointer stands where the host's is:

- It drives the pointer into the top left corner once, counts from there, and compares with the cursor register of the card.
- VMS halves the counts, so it sends double. It sends steps of at most 4 pixels, for longer ones get an extra pixel now and then.
- At the edges of the screen it pushes on, so that a lost count mends itself.
- Session Manager sets an acceleration at login. Three `sm.mouse_accel_*` lines with 1 at the end of
  `DECW$SYSTEM_DEFAULTS:DECW$SM_GENERAL.DAT` turn it off. Without them the pointer drifts.
- The guest draws the only pointer; SIMH takes motion although the host's is hidden.

Ten positions of ten were exact against XQueryPointer on the VAX's own X server (31 December 2026).

XUI menus open while the button is held: press, move to the line, let go.

## The saved desktop

`desk.sav` is SIMH's SAVE of the running machine and `desk.dsk` the disk at that moment. **They belong together, and to
the simulator that made them**: a change of the patch that adds or moves a saved register needs a new pair.
`restore -fq` is needed because the copy of the disk is newer than the state; without `-f` VMS finds its disk offline.

To make a new pair, in a copy and never in the station:

1. `tiles/vaxstation.sh --build --kit`, then `microvax2 boot.ini` on an X display of 1024x864, from a directory with
   `disk/vms.dsk` and `disk/nvram.bin`. The boot takes about 3 minutes; log in as SYSTEM.
2. Lay out the windows. `telnet 127.0.0.1 2455` is a serial line for DCL; log out of it before saving.
3. Interrupt SIMH (`kill -INT`), `save desk.sav` at its prompt, and copy the disk before anything goes on.

What differs from the kit:

- `DECW$SM_GENERAL.DAT` has the three acceleration lines and another list in `sm.AppMenu`. Out went what does not work or is
  not of the time: WordPerfect (writes the terminal's answer into the letter), ALL-IN-1 (closes at once), aclock, VTfm, Archaic,
  TenoxVNC, Task Manager, X11BALL. In came DECwindows' own programs. They can all still be started from DCL.
- The batch queue of ALL-IN-1 is stopped and its jobs are deleted, and OPA0: takes no broadcasts.

Every one of the 28 programs in the menu was opened from a saved desktop and seen on the screen (31 December 2026). Calendar first
asks whether to make a new file.

A message from OPCOM to the console switches the picture to the VMS console; Ctrl-F2 switches back. The saved machine
has the console's messages turned off.

## Idle pause

The daemon stops the simulator after 60 seconds without a visitor (`SH_IDLE_PAUSE_SECS`) and lets it go on when one comes.
After one minute stopped, and after ten, typed keys and the pointer were on the screen within a second.
VMS notices nothing: its clock goes on from where it stopped.

## Load

On labhost: 11 to 16 % of a core with the desktop at rest, about half a core in the first minute after a start; 150 MB. A reset takes 3 seconds. The assets are 1.3 GB, of which the
disk takes 1.2; the station's copy of it shares the blocks.

## What does not work

- There is no network and no sound.
- FLIGHT has no preview of its landscape.
- The clock of VMS stands still while the station sleeps, and starts from the moment of the saved desktop after a reset.
