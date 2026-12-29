# SGI Fuel — IRIX 6.5 under Iris (`fuel` station)

The museum's Fuel (Silicon Graphics, 2002): one MIPS R14000 at 500 MHz, 512 MB, VPro V12 graphics, with IRIX 6.5.30. The
3D hall has its exact model.

- Slot / UDP: `238` / `54238`; the display number `:238` is a label, there is no X server. Container uid base 3080192
- What runs here: [Iris](https://github.com/techomancer/iris) (BSD-3) in a systemd-nspawn container without a network.
  The guest itself is on the museum's offline network: [`STATION-fuel.md`](../lab/retronet/STATION-fuel.md)
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: `LOADST golden` in the running machine, about a second; a start is a new process that restores the same snapshot
- Do not test resets with `labctl reset`: it restarts the service, and three starts in ten minutes stop the unit ([O2](o2.md)).
- Builders: `scripts/build-guests/tiles/fuel.sh`, `scripts/build-guests/emulators/build-iris-cross.sh` (Wnt/iris, branch
  `kernel-hive`, the commit `build-iris-native.sh` pins; snapshots of this binary: [Baking the golden](#baking-the-golden))
- Login: `demos` without a password, logged in by itself. `root` has none either
- Commands: `labctl exec fuel "<cmd>"` (`iris_serial`), over the getty on the console line, port 8882, the L1. Log out of the console before a `SAVEST`
- State: open to visitors, `/os/fuel`. `/posters/fuel/desktop.webp` is the picture of the screen,
  `machine.webp` that of the whole machine
- CPU: the launcher limits its own scope to two cores (`IRIS_CPU_QUOTA`); the daemon is outside that limit

## The machine

Iris profile `fuel_ip34` with its built-in PROM 6.210. 3D is drawn in software on the host's processor. Quake in
its 640x480 window took up to three cores, so `IRIS_VPRO_SWAP_INTERVAL=2` lets a buffer swap through at every second retrace at
most. On the development Mac that gives 24 to 30 frames a second with 1.7 to 2.0 cores. The station is much slower: see the last
section.

`IRIS_IDLE_WARMUP_SECS=0` is set for a restored machine only. Iris otherwise does not rest in its first minute, which a cold
boot needs.

`IRIS_IDLE_LOOP` (station.env) holds two address ranges in this disk's `/unix` (`nm -Bp /unix`): `idler` to the end of `idlerunq`, and
the loop at `c0000000002d6130`. After a kernel is relinked they must be looked up again, or the machine never rests.

The serial console is TCP port 8882 on the container's own loopback (`l1_port`; Iris's monitor has 18888 there), with a getty on
`ttyd1`. One open connection holds the line. The golden must be saved with the console at `login:`.

Quake, NEdit and OpenOffice switch on IRIX's fast timer. It stays on after they have closed, wakes the processor hundreds of times a
second and keeps it 90 % busy at an idle desktop. Only a restart of IRIX turns it off, so the golden is saved on a machine where
no program has run since the start.

## The disk

`/data/vms/streamhost/assets/fuel/disk/irix6530-fuel.raw`, 8 GiB with holes (3.6 GB), its sha256 in the tile script. It is the
public IRIX 6.5.30 disk image for the IP35 family with games, changed once by `scripts/fuel/guest`. `make-disk.sh` unpacks it.
`guest-setup.sh` lets IRIX number the ports again (the image was installed on a Tezro, and X found no mouse), logs `demos` in,
switches off services, stops the screen saver (the start view turns one on again), removes the games whose data is not freely distributed and puts six programs on
the desktop. `retronet-bake.sh` and `icq-bake.sh` then add the network, Mozilla's settings, the print queue and Gaim. The image
itself is not in this repo: it holds the station's ICQ password.

## The start view

`scripts/fuel/guest/start-view.sh` makes it on the restored golden: SGI's Gotham colours, the violet background with the logo, the Icon
Catalog at its Demos page and `gr_osview` below it, and the screen saver Diatoms (`haven` with `noof`) after three minutes. These
settings are on the overlay in the snapshot, not on the disk: a cold boot has the plain slate desktop. The Buddy List opens in the
free place under the Toolchest. The other SGI stations have start views of their own, so that they do not look alike.

The saver draws 15 to 17 pictures a second and takes both cores. Without a viewer the machine pauses as before.

The disk is raw, not a CHD: a snapshot carries the overlay of a raw disk, but not that of a CHD.

## Baking the golden

As on [`o2`](o2.md): a snapshot names the host architecture and the binary, so it is made on labhost, and again after every new
binary. Start the launcher in a sandbox with `IRIS_STATE=` and `IRIS_STATE_RW=1`, wait for the desktop and for the recompiler to
finish, answer OpenOffice's registration question once (Never register) and quit it. Then restart IRIX (`su root -c "sync; /etc/init 6"`): the
answer stays on the overlay, the fast timer does not. At the new desktop wait until the machine takes under 30 % of a core, park the
pointer, make the start view, log out of the serial console and send `SAVEST golden`. For the last save the station's tap is down, so that Gaim signs in after each reset
([`STATION-fuel.md`](../lab/retronet/STATION-fuel.md)). `state/jit` keeps the recompiled code between runs: open each program once with the store writable.

When only the binary changes and the state's format does not, start the old golden once with `KH_PROVENANCE=warn` and save it again.
The recompiled code is thrown away then, so warm the store again.

## Measured on labhost, 2026-12-27

Within the limit of two cores, on a Xeon D-2146NT, with the compiled code of the programs in the store:

| | |
|---|---|
| Quake in its 640x480 window | 4 to 7 pictures a second |
| Tux_and_Iris | 3 to 5 pictures a second |
| OpenOffice, from the double-click to an empty page | 70 to 90 s |
| Cold boot to the desktop | 169 s |

- The 3D programs take all of the two cores. A Quake view of half the size gave 5.5 to 6.9 pictures, so the size of the window is not what
  limits it.
- An idle desktop took 10 % of a core for the MIPS thread, and 29 % in all while the compiler was finishing.
- Sound: 40 s of Quake without a gap, for each of two viewers.
- Two viewers with Quake for two minutes: the stations' waiting, which closes machines to visitors at 30 %, was 8.6 % at most
  (one-minute mean).
- With the common Iris and the start view (2026-12-29): an idle desktop 12 % of a core, Quake 5.7 pictures a second, Tux_and_Iris 4.5, and
  gview from the Icon Catalog 16.8. A new process had restored the golden in 3.7 s, and Gaim was signed in after 20 s.
- Reset: 12 of 12, 1.0 s by the API. Without a viewer the machine pauses after a minute and takes nothing; the picture was back 0.6 s after
  the page opened.

Not tried: a phone, and the public page as a signed-in visitor.
