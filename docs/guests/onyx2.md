# SGI Onyx2 — IRIX 6.5 under Iris (`onyx2` station)

The museum's Onyx2 (Silicon Graphics, 1996): one MIPS R12000 at 270 MHz, 1 GB, one InfiniteReality2 pipe with one raster
manager, with IRIX 6.5.30. The 3D hall has a rack of it as an exact model.

- Slot / UDP: `251` / `54251`; the display number `:251` is a label, there is no X server. Container uid base 3276800
- What runs here: the Onyx2's own build of [Iris](https://github.com/Wnt/iris), branch `onyx2-c` (BSD-3), in a systemd-nspawn container
- Network: the retronet, [`STATION-onyx2.md`](../lab/retronet/STATION-onyx2.md)
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: `LOADST golden` in the running machine; a start is a new process that restores the same snapshot
- Builders: `scripts/build-guests/tiles/onyx2.sh`, `scripts/build-guests/emulators/build-iris-onyx2.sh`
- Login: `demos` without a password, logged in by itself. `root` has none either
- Commands: `labctl exec onyx2 "<cmd>"` (`iris_serial`), over the getty on the console line, port 8880. Log out of the console before a `SAVEST`
- State: open since 28 December 2026, `/os/onyx2`

## The machine

Iris profile `onyx2_ip27`: the deskside Onyx2. The rack in the hall holds the same boards in two modules; the sign says which one runs.

`IRIS_IDLE_LOOP` (station.env) has two address ranges of this disk's `/unix`: `idler` to the end of `idlerunq`, and
`wait_for_interrupt` to the end of `idle` (`nm -Bpn /unix`). Both must reach to the ends of their functions: with the first cut at the
start of `idlerunq` an idle desktop took 25 % of a core of the development Mac, with the whole of it 3 %.

The session runs `xset m 1/1 0`. The host finds the pointer under other cursor shapes by the counts it has sent, so the guest must not
accelerate it. The same counts steer a visitor's mouse: a target is sent once, without waiting for the guest to draw the pointer there.
Steering by what was drawn sent the way again while a 3D program held the guest up, and the pointer swung past the target.

The root window is 24 bits deep (`/var/X11/xdm/Xservers`, in `guest-setup.sh`). With IRIX's 8-bit default, OpenOffice's windows, which
have no background of their own, showed the pixels under them as green until they were drawn.

OpenOffice and `lp` print to the museum's printer, `hpm477` (`print-apps.sh`). Mozilla opens at `http://www.sgi.com/`.

Quake tints the whole screen when something is picked up, as SGI's build does. If it is killed the tint can stay until the next reset.

## The disk

`/data/vms/streamhost/assets/onyx2/disk/irix6530-onyx2.raw`, 8 GiB with holes (3.7 GB), its sha256 in the tile script. It is the public
IRIX 6.5.30 disk image for the IP27 family with games, changed once by `scripts/onyx2/guest`; `make-disk.sh` has the order of the steps
and the image's sum. The disk is not in this repo: it holds licensed software and the ICQ password.

## The start view

The colours of the scheme Arizona, a brown granite background, a shell with the output of `hinv`, the Icon Catalog at its Applications page, and `xlock`'s flames as a screen saver after three minutes. `scripts/sgi/start-view.sh onyx2 1`, then `2` makes it on
the restored golden. It is on the overlay in the snapshot, not on the disk, and so are the 24-bit root window, the printer in OpenOffice and Mozilla's home page: a cold boot has the old desktop. The SGI stations have
start views of their own, so that they do not look alike. Log out of the serial console before the `SAVEST`, and empty the ARP table
(`arp -d`), or the machine looks for its neighbours at old addresses after every reset.

## Baking the golden

As on [`fuel`](fuel.md): on labhost, again after every new binary, and with the tap down
([`STATION-onyx2.md`](../lab/retronet/STATION-onyx2.md)). Then warm `state/jit`, on labhost itself, since the
code is for its processor: from the golden with `IRIS_STATE_RW=1` open each program for about 50 s with a reset between them, in two
rounds. Visitors get the store read-only, so what is missing is compiled again in every session.

Do not cold boot for a new golden: the start view is only in the old one. Restore that with `KH_PROVENANCE=warn`, give `init 6` on
the serial line, wait seven minutes, log out, empty the ARP table, put the pointer on the background and `SAVEST`.

## Measured

On labhost (Xeon D-2146NT, limit of two cores), 2026-12-28, with Iris `ae010a1d`:

| | |
|---|---|
| Cold boot to the settled desktop | about 10 minutes at a load under 12, 19 at a higher one; PROM memory test included |
| Reset (`LOADST golden`) | 0.7 s |
| Gaim signed in after a start or a reset | 13 to 20 s |
| At rest, the desktop with Gaim | 8 % of a core, once the recompiler has nothing left to do |
| Windmill, Faces, warm store | 7 to 8 and 9.5 pictures a second |
| Code taken from the warm store | 99 % at rest, 90 % in Mozilla, 88 % over a tour of the programs (8 869 files, 298 MB, after three rounds) |
| Memory | 3.5 GB after a restore, 4.0 to 4.5 GB once programs have run; forty resets in a row add nothing. It stays taken while the machine is paused. So the launcher raises the limit of its scope from 3 to 6 GB (`IRIS_MEMORY_MAX`) |
| Quake, 640x480 | 2.9 to 3.3 pictures a second (earlier build, empty store) |
| Tux_and_Iris | 4.3 to 6.3 pictures a second (earlier build, empty store) |

- Mozilla, OpenOffice, NEdit, a shell and all seven 3D programs open.
- The media player's sample film (6.3 s) plays in 7 s with its sound, in 11 s with a cold store (2026-12-30). Before `a0c17ad9` the
  picture stayed at the first frame: the audio board's clock did not start from zero when IRIX asked for it.
- The arrow lands within a pixel at four places.
- From the guest only the gateway (web, ICQ) and the printer answer, also with a default route set by hand: not the host, the LAN, the
  router, the internet or a neighbour.
- With a cold store of compiled code one more core is busy: for 70 to 100 s after a start, and for as long as a program is new.

On the development Mac (M5) Windmill, Faces, Tux_and_Iris and Town draw 52 to 54 pictures a second, and IRIX's `sfplay` gives sound.

Known: on labhost a few pixels of the launch effect can stay in a new shell window.

Tried through the station's page: the chat with HiveBot, Windmill, NEdit, Mozilla, the restore, and at phone size a finger as the
pointer and the on-screen keys. Not tried: a real phone.
