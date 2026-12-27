# SGI Fuel — IRIX 6.5 under Iris (`fuel` station)

The museum's Fuel (Silicon Graphics, 2002): one MIPS R14000 at 500 MHz, 512 MB, VPro V12 graphics, with IRIX 6.5.30. In the
3D hall the exact model `fuel` still stands for it.

- Slot / UDP: `238` / `54238`; the display number `:238` is a label, there is no X server. Container uid base 3080192
- What runs here: the Fuel's own build of [Iris](https://github.com/techomancer/iris) (BSD-3) in a systemd-nspawn container without a network
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: a new process that restores the snapshot `golden`
- Builders: `scripts/build-guests/tiles/fuel.sh`, `scripts/build-guests/emulators/build-iris-fuel.sh`; patches in `scripts/fuel/patches`
- Login: `demos` without a password, logged in by itself. `root` has none either
- State: hidden, `/os/fuel`
- CPU: the launcher limits its own scope to two cores (`IRIS_CPU_QUOTA`); the daemon is outside that limit

## The machine

Iris profile `fuel_ip34` with its built-in PROM 6.210. 3D is drawn in software on the host's processor. Quake in
its 640x480 window took up to three cores, so `IRIS_VPRO_SWAP_INTERVAL=2` lets a buffer swap through at every second retrace at
most. On the development Mac that gives 24 to 30 frames a second with 1.7 to 2.0 cores; not yet measured on labhost.

`IRIS_IDLE_WARMUP_SECS=0` is set for a restored machine only. Iris otherwise does not rest in its first minute, which a cold
boot needs.

`IRIS_IDLE_LOOP` (station.env) is the address range of the idle loop in this disk's `/unix`: `idler` to the end of `idlerunq` in
`nm -Bp /unix`. After a kernel is relinked it must be looked up again, or the machine never rests.

Quake switches on IRIX's fast timer, which stays on after the game and wakes the processor some 600 times a second. So the golden is
made before Quake has run.

## The disk

`/data/vms/streamhost/assets/fuel/disk/irix6530-fuel.raw`, 8 GiB with holes (3.6 GB), its sha256 in the tile script. It is the
public IRIX 6.5.30 disk image for the IP35 family with games, changed once by `scripts/fuel/guest`. `make-disk.sh` unpacks it.
`guest-setup.sh` lets IRIX number the ports again (the image was installed on a Tezro, and X found no mouse), logs `demos` in,
switches off services, stops the screen saver, removes the games whose data is not freely distributed and puts six programs on
the desktop. The image itself is not in this repo.

The disk is raw, not a CHD: a snapshot carries the overlay of a raw disk, but not that of a CHD.

## Baking the golden

As on [`o2`](o2.md): a snapshot names the host architecture and the binary, so it is made on labhost, and again after every new
binary. Start the launcher in a sandbox with `IRIS_STATE=` and `IRIS_STATE_RW=1`, wait for the desktop and for the recompiler to
finish, answer OpenOffice's registration question once (Never register), park the pointer and send `SAVEST golden`. `state/jit` keeps the recompiled code between runs.
