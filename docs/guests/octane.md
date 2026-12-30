# SGI Octane — IRIX 6.5 under Iris (`octane` station)

The museum's Octane (Silicon Graphics, 1997): one MIPS R10000 at 195 MHz, 256 MB, IMPACT graphics (SI with texture option), with
IRIX 6.5.30 and SGI's own Octane demos. The 3D hall has its exact model.

- Slot / UDP: `239` / `54239`; the display number `:239` is a label, there is no X server. Container uid base 3145728
- What runs here: [Iris](https://github.com/techomancer/iris) (BSD-3) in a systemd-nspawn container
- Network: the retronet at `10.99.0.202`, for the web, ICQ and printing: [`STATION-octane.md`](../lab/retronet/STATION-octane.md)
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: `LOADST golden` in the running machine, under a second; a start is a new process that restores the same snapshot
- Do not test resets with `labctl reset`: it restarts the service, and three starts in ten minutes stop the unit ([O2](o2.md)).
- Builders: `scripts/build-guests/tiles/octane.sh`, `scripts/build-guests/emulators/build-iris-cross.sh` (Wnt/iris, branch `kernel-hive`, the commit `build-iris-native.sh` pins)
- Login: `demos` without a password, logged in by itself. `root` has none either
- Commands: `labctl exec octane "<cmd>"` (`iris_serial`), over the getty on the console line, port 8880. Log out of the console before a `SAVEST`
- State: open to visitors since 27 December 2026, `/os/octane`. `/posters/octane/desktop.webp` is the picture of the screen,
  `machine.webp` that of the whole machine
- CPU: the launcher limits its own scope to two cores (`IRIS_CPU_QUOTA`); the daemon is outside that limit

## The machine

Iris profile `octane_ip30` with its built-in PROM. The board is Iris's IMPACT `high`; `max` stayed black in the PROM. 3D is drawn in
software on the host's processor. On the development Mac (M5, load 7) Octane_Intro ran at 47 frames a second and Egghead at 11, each
with nearly three cores; Terrain at 33 with one. An idle desktop took 3 % of a core. Held to two cores there (a container with
`--cpus 2`), Egghead made 7 frames a second full screen, 17 at 960x768 and 21 to 26 at 800x600, so
`scripts/octane/guest/egghead-window.py` sets it to 800x600. The station is much slower: see the last section.

`IRIS_IDLE_LOOP` (station.env) holds two address ranges in this disk's `/unix` (`nm -Bp /unix`): `idler` to the end of `idlerunq`, and
`wait_for_interrupt` to the end of `idle`. After a kernel is relinked they must be looked up again, or the machine never rests.

The pointer is exact only after a restore: in a cold boot Iris takes the first cursor's hot spot for 0,0.

## The disk

`/data/vms/streamhost/assets/octane/disk/irix6530-octane-rn.raw`, 8 GiB with holes (2.2 GB), its sha256 in the tile script. It is the
public IRIX 6.5.30 disk image for the Octane with games, with "OCTANE Demos 1.3" installed (`inst`, `set rulesoverride on`) and
changed by `scripts/octane/guest`: `guest-setup.sh` logs `demos` in, switches off services, stops the screen saver and removes
compilers and other bulk; `guest-setup-2.sh` puts seven demos on the desktop and removes those that lack a library or want a web
browser. A second pass put it on the retronet: `retronet-bake.sh`, `icq-bake.sh`, a cold boot, `retronet-finish.sh`. The image is not in
this repo: it holds the station's ICQ password too. The disk from before the retronet is `irix6530-octane.raw` (`8153a500…58a6d`); it
needs `IRIS_NET=off` and its own golden.

`guest-setup.sh` removes nothing under `/usr/lib32/internal`: the desktop needs those libraries.

The disk is raw, not a CHD: a snapshot carries the overlay of a raw disk, but not that of a CHD.

## The start view

The colours of the scheme Mendocino, a green marble background, the Icon Catalog at its DesktopTools page, `gmemusage`, and the screen saver ElectroPaint (`ep`) after five minutes. `scripts/sgi/start-view.sh octane 1`, then `2` makes it on
the restored golden. It is on the overlay in the snapshot, not on the disk: a cold boot has the old desktop. The SGI stations have
start views of their own, so that they do not look alike. Log out of the serial console before the `SAVEST`, and empty the ARP table
(`arp -d`), or the machine looks for its neighbours at old addresses after every reset.

## Baking the golden

As on [`o2`](o2.md): a snapshot names the host architecture and the binary, so it is made on labhost, and again after every new
binary. Start the launcher in a sandbox with `IRIS_STATE=` and `IRIS_STATE_RW=1`, wait for the desktop and for the recompiler to
finish, with Gaim signed in and nothing else open, park the pointer and send `SAVEST golden`. `state/jit` keeps the recompiled code between runs.
When only the binary changed, the old golden can be converted, as on the O2.

Then run the demos for some minutes with the store writable (one start with `IRIS_STATE_RW=1`): until their code is in `state/jit`,
the compiler takes up to half of the two cores. Without that code an idle desktop took a whole core; with it, 6 to 9 % within ten
seconds of a restore (28 December 2026).

The same holds for Mozilla. Its window came 3.5 to 4 minutes after a restore while its code was not in the store, and after 70 s
once it was (30 December 2026, in a copy on labhost, twice). Run it for a page and close it before the store goes to the station.

The desktop is 24 bits deep since 30 December 2026 (`scripts/octane/guest/desktop-24.sh`). `x11perf` on an M5, in operations a second:

| | 8 bits | 24 bits |
|---|---|---|
| Filled rectangle, 500x500 | 33400 | 35100 |
| Text | 2.98 M | 2.95 M |
| Scroll, 500x500 | 267 | 93 |
| Copy between windows, 500x500 | 316 | 162 |
| Copy from a pixmap, 500x500 | 2640 | 1010 |
| Picture from the program, 500x500 | 995 | 273 |

## Measured on labhost, 2026-12-27

Within the limit of two cores, on a Xeon D-2146NT, with the compiled code of the demos in the store:

| | Pictures a second |
|---|---|
| Octane_Intro, before the space bar | 9 |
| Octane_Intro with fire and sound | 3 to 4 |
| Egghead at 800x600 | 3 to 4 |
| Terrain in flight | 9 to 11 |

- These four take all of the two cores, or nearly. More compiled code does not help further: Egghead found 99.6 % of its code in the
  store and still drew 3. The time goes to the MIPS thread, the rasteriser and the geometry engine together.
- The four others draw only when something moves. An idle desktop took 9 % of a core.
- A cold boot reached the desktop in 95 s; a start from the snapshot takes about 3 s.
- Sound: 40 s of Octane_Intro lost 0.03 s with one viewer. With two viewers one of them lost 0.5 s in 38 s, in short gaps.
- Two viewers with Octane_Intro for 2.5 minutes: the stations' waiting, which closes machines to visitors at 30 %, was 9.4 % at most
  (one-minute mean).
- Reset: 12 of 12, 0.7 to 1.0 s by the API. Without a viewer the machine pauses within a minute and takes nothing.
- After a rest: Iris fa2eee33 leaves the pause out of the machine's clock. Before it, IRIX woke and worked through every clock tick
  it had missed, and the pointer stood still meanwhile: most of a minute after 3.5 h. The guest's clock now falls behind by its rests.

Not tried: a phone, and the public page as a signed-in visitor.
