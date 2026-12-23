# Genode Sculpt OS 25.04 (`sculpt`)

The microkernel "component graph" desktop: Genode Labs' Sculpt, where the
running system is drawn as a live graph of components (the Leitzentrale) that
the visitor adds to, wires and inspects. Tier 1, QEMU/KVM x86-64. Wave record:
[`../lab/SCULPT-WAVE.md`](../lab/SCULPT-WAVE.md).

## Media

- Official Genode Labs release image, fetched from origin:
  `https://genode.org/files/sculpt/sculpt-25-04.img` — 33,923,072 bytes,
  sha256 `54e8bd5f3b7c5ebf0fac84aa2c103d8bb8efa62ef6bcb5a08f2cad42cc29c366`
  (GPT disk image; Genode is AGPLv3 with commercial licensing by Genode Labs).
  `scripts/build-guests/tiles/sculpt.sh` verifies the hash and composes the
  4 GiB qcow2 the station boots, depot included (next section). The Virtual OS Museum was read for the recipe
  only (their config: q35, AHCI, e1000, PS/2) — nothing was copied.

## Device set (launcher `streamhost/stations/sculpt/qemu-streamhost.sh`)

`qemu-system-x86_64`, KVM, `pc-q35-11.0`, `-cpu host`, 4 GiB, 2 vCPUs, `-vga
std` (vesa fb at 1024x768), AHCI `ide-hd` on `disk.qcow2`, **`usb-ehci` with
`usb-mouse` + `usb-kbd`**, **`e1000`** on the retronet tap `sculptrn0`, no audio
device. Disk + launcher + golden are one combination.

Two device-set facts cost a race and a relaunch each — see the wall table in
`ADD-NEW-OS-PLAYBOOK.md` §0 once promoted:

- **Genode's `usb_hid` never binds QEMU's absolute `usb-tablet`** (xHCI: a
  sprite that never moves; EHCI: no sprite), and HMP `mouse_move` is dead. A
  relative `usb-mouse` on EHCI moves nitpicker's pointer, so the station ships
  the daemon's rel bridge with readback (below).
- **Genode's PC NIC driver does not drive the `rtl8139`**: the `nic` node
  appears, the guest never transmits (35 s of tcpdump on the tap, no DHCP
  discover). `e1000` gets the DHCP reservation in seconds.

## Pointer

Relative, exact: measured with `scripts/dev/cursor-locate.py` at **1 px per
unit** on both axes, no acceleration, no truncation (1/20/100/200/300 units ->
the same px), the screen edge clamps. Fixture: `SH_INPUT_BACKEND=dbus-rel`,
`SH_CURSOR_SCALE=1.0`, `SH_REL_MAX_STEP=127`, `SH_REL_QUANTUM=0`,
`SH_REL_HOME_ON=reset`, `SH_REL_HOME_TO=701,451` (sprite origin (700,450),
hotspot (1,1)). Two-target proof: (811,533) and (523,333) read back exactly.

## The depot is on the disk

Everything the `+` menu starts is a package from `depot.genode.org`, which the
contained network cannot reach (on purpose). Sculpt starts a package without a
download when it is already in `depot/` on the file system in use, so the disk
carries them. `tiles/sculpt/` holds the recipe; the bits are never committed.

- `pkgs.txt` + `depot-fetch.py`: 214 archives, 202 MB packed, 454 MB unpacked.
  Each is checked against its detached signature with the provider key that the
  pinned release image itself ships. The full `genodelabs` and `nfeske`
  catalogues are included, so every entry of the `genodelabs` **Add** tab is
  local too (`nfeske` needs its provider picked first).
- `compose-disk.py`: the release image's third partition is exactly full, so it
  is rebuilt over the whole disk and **named `GENODE*`**. Sculpt selects such a
  partition at boot by itself and copies its `config/25.04/` over the built-in
  configuration.
- `config/deploy`: a window manager, backdrop, fonts, software OpenGL and the
  helper services, as plain start nodes so they do not appear as checkboxes.
- `config/launcher/*`: one file per menu entry, with its routes already made.
  OpenGL programs need the ROM label *prefix* `mesa_gpu`: the packages ask for
  `mesa_gpu_drv.lib.so` but their EGL opens `mesa_gpu.lib.so`.
- `config/nitpicker`: the one change to Sculpt's behaviour. Stock Sculpt shows
  windows *behind* the Leitzentrale and F12 switches. The gallery page leaves
  F12 to the browser, so a visitor could see a window but never touch it. Here
  the window layers are in front, and `focus="rom"` is gone (that ROM pins the
  keyboard to the Leitzentrale while it shows), so a click focuses a window.
  `follow_touch` stays behind, or the nano3d preset would cover every button.
- `seed/recall/`: window positions beside the menu
  (`window_layouter/recall/24.12`), the Atari 800 window size, and Falkon's
  home page `http://search.retronet/`.

## Checkpoint

Scene: the component graph, the `+` menu open on **Options** with thirteen
programs, network **Wired** at 10.99.0.38/24 with its panel closed, pointer at
(701,451). Captured 2026-12-23, VM_SIZE 263 MiB. Reset = `loadvm golden`.

To rebuild it: `tiles/sculpt.sh`, stop the unit, put the disk in place, start the
launcher with `SCULPT_NO_GOLDEN=1`, wait for the graph to settle (about 30 s),
then with the QMP pointer:

1. `+` -> **system shell**; click the window; `bash /rw/museum-prune.sh`. It
   removes the built-in launchers and presets that need hardware or packages the
   station lacks. They come from the boot image, so a cold boot brings them back.
2. **Network** -> **Wired**, wait for the address.
3. `+` -> untick **system shell**; **Network** again (closes the panel); `+`.
4. Park the pointer at (701,451): push it into the top-left corner, then move.
   Leave a second between moving and clicking: a button must see the hover first.
5. Typing changes nothing in this scene, so give the guard an F12:

   ```sh
   S=/data/vms/streamhost/stations/sculpt
   CPG_DIRTY_CMD="echo sendkey f12 | socat - UNIX-CONNECT:$S/reset-hmp.sock; sleep 2" \
     checkpoint-guard recapture sculpt
   ```

## Retronet

Web plane: tap `sculptrn0` on `vmbr-rn`, guard `SCULPTRN-IN`, DHCP reservation
10.99.0.38, no default route. **Falkon** (menu: *web browser*) opens
`http://search.retronet/` and follows its links, also after a restore. No IM
client exists for Genode; N/A, not OPEN.

Containment, tried from Falkon inside the guest: `http://1.1.1.1/`, the LAN
gateway and labhost's LAN address never leave the guest (no packet on the tap: no
route); `http://10.99.0.1:8443/` leaves and is dropped by `SCULPTRN-IN` (its
counter rises by one per SYN); any outside name gets the gateway's "Not in the
Museum's Internet" page.

## What a visitor can do

Tick a program in the menu: its node joins the graph and its window opens beside
the menu, 5 to 15 s later (Falkon up to 60 s). Untick it to stop it. Closing a
window with its X leaves the component running without a window; untick and tick
to get it back. Windows move by their title bar. In Asteroids the arrow keys turn
and Space fires; in the physics game draw a line with the mouse. The Atari 800
runs a demo. Click any node for its dialog; the shell can edit `/config` live.

System -> Presets -> **museum desktop** brings the desktop back after another
preset. Two things still need the internet and fail by design: System ->
**Update**, and **Update Index** on the Add tab. An Add-tab package asks for its
connections and may need hardware that is not here (webcam, Intel GPU, VirtualBox).

## Rollback

`checkpoint-guard rollback sculpt` returns the freshly composed disk without a
checkpoint, not the old exhibit. The pre-depot disk with the 2026-09-09 golden is
`disk.qcow2.pre-depot-20261223` in the station directory
(sha256 `809705a0f69363a6091d640b6c4e3a57584806131ad58caf44e7c224764a8aae`):
stop the unit, copy it over `disk.qcow2`, start the unit. The launcher and device
set are unchanged, so it still loads.
