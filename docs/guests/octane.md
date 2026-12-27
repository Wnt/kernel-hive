# SGI Octane — IRIX 6.5 under Iris (`octane` station)

The museum's Octane (Silicon Graphics, 1997): one MIPS R10000 at 195 MHz, 256 MB, IMPACT graphics (SI with texture option), with
IRIX 6.5.30 and SGI's own Octane demos. In the 3D hall the exact model `octane` still stands for it.

- Slot / UDP: `239` / `54239`; the display number `:239` is a label, there is no X server. Container uid base 3145728
- What runs here: the Octane's own build of [Iris](https://github.com/techomancer/iris) (BSD-3) in a systemd-nspawn container without a network
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: a new process that restores the snapshot `golden`
- Builders: `scripts/build-guests/tiles/octane.sh`, `scripts/build-guests/emulators/build-iris-octane.sh`; patches in `scripts/octane/patches`
- Login: `demos` without a password, logged in by itself. `root` has none either
- State: hidden, `/os/octane`

## The machine

Iris profile `octane_ip30` with its built-in PROM. The board is Iris's IMPACT `high`; `max` stayed black in the PROM. 3D is drawn in
software on the host's processor. On the development Mac (M5, load 7) Octane_Intro ran at 47 frames a second and Egghead at 11, each
with nearly three cores; Terrain at 33 with one. An idle desktop took 3 % of a core. Held to two cores there (a container with
`--cpus 2`), Egghead made 7 frames a second full screen, 17 at 960x768 and 21 to 26 at 800x600, so
`scripts/octane/guest/egghead-window.py` sets it to 800x600. Not yet measured on labhost.

`IRIS_IDLE_LOOP` (station.env) holds two address ranges in this disk's `/unix` (`nm -Bp /unix`): `idler` to the end of `idlerunq`, and
`wait_for_interrupt` to the end of `idle`. After a kernel is relinked they must be looked up again, or the machine never rests.

The pointer is exact only after a restore: in a cold boot Iris takes the first cursor's hot spot for 0,0.

## The disk

`/data/vms/streamhost/assets/octane/disk/irix6530-octane.raw`, 8 GiB with holes (2.1 GB), its sha256 in the tile script. It is the
public IRIX 6.5.30 disk image for the Octane with games, with "OCTANE Demos 1.3" installed (`inst`, `set rulesoverride on`) and
changed by `scripts/octane/guest`: `guest-setup.sh` logs `demos` in, switches off services, stops the screen saver and removes
compilers and other bulk; `guest-setup-2.sh` puts seven demos on the desktop and removes those that lack a library or want a web
browser. The image itself is not in this repo.

`guest-setup.sh` removes nothing under `/usr/lib32/internal`: the desktop needs those libraries.

The disk is raw, not a CHD: a snapshot carries the overlay of a raw disk, but not that of a CHD.

## Baking the golden

As on [`o2`](o2.md): a snapshot names the host architecture and the binary, so it is made on labhost, and again after every new
binary. Start the launcher in a sandbox with `IRIS_STATE=` and `IRIS_STATE_RW=1`, wait for the desktop and for the recompiler to
finish, park the pointer and send `SAVEST golden`. `state/jit` keeps the recompiled code between runs.
