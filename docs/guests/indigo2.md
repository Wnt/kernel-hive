# SGI Indigo2 — IRIX 4.0.5H under Iris (`indigo2` station)

The museum's Indigo2 (Silicon Graphics, January 1993, teal): MIPS R4400, 128 MB, XZ graphics, with IRIX 4.0.5H, the system from before
IRIX 5 and the Indigo Magic Desktop. It runs SGI's own Elan demos in DemoBook, NCSA Mosaic and an ICQ client. The 3D hall has its exact model.

- Slot / UDP: `248` / `54248`; the display number `:248` is a label, there is no X server. Container uid base 3735552
- What runs here: the SGI stations' common build of [Iris](https://github.com/techomancer/iris) (BSD-3) in a systemd-nspawn container without a network
- Network: the retronet at `10.99.0.216`, for the web, ICQ and printing: [`STATION-indigo2.md`](../lab/retronet/STATION-indigo2.md)
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: `LOADST golden` in the running machine; a start is a new process that restores the same snapshot
- Do not test resets with `labctl reset`: it restarts the service, and three starts in ten minutes stop the unit ([O2](o2.md)).
- Builders: `scripts/build-guests/tiles/indigo2.sh`, `scripts/build-guests/emulators/build-iris-cross.sh`; Wnt/iris 246433c8 or later (before it a restore could lose part of the outgoing packets)
- Login: `demos` without a password, logged in when the golden is made. `root` and `guest` have none either
- Commands: `labctl exec indigo2 "<cmd>"` (`iris_serial`), over the getty on the console line, port 8881. Log out of the console before a `SAVEST`
- State: open since 28 December 2026, `/os/indigo2`
- Speed on labhost: 12 to 14 frames a second in moving 3D demos on two cores; the first run of each demo is slower, while its code is compiled
- CPU: the launcher limits its own scope to two cores (`IRIS_CPU_QUOTA`); the daemon is outside that limit

## The machine

Iris profile `indigo2_ip22` with its built-in PROM, and an Express board of model `xz`. With no NVRAM files the PROM boots IRIX by itself to
the login screen, and the Ethernet address of the configuration goes into the empty EEPROM; so the launcher ships no NVRAM.
`gio_timeout_aborts = false`: IRIX 4 probes empty slots and does not expect a bus error.

Iris before 15c8429f stops the pointer for ten seconds in every 57: IRIX 4 writes `Compare = 0` at each wrap of the CPU's counter, and Iris
raised the timer interrupt again on every such write.

`IRIS_IDLE_LOOP` (station.env) is the loop this disk's `/unix` idles in. After a kernel is relinked it must be looked up again, or the
machine never rests.

The pointer is exact only after a restore, and only over the plain arrow at first: the VC1 keeps the sum of position and hot spot, so the
launcher names the hot spot of the arrow (17,1). Park the pointer on the arrow for the golden, not on the root window's cross.

IRIX 4 reads the clock chip's year thirty years late, and the emulated chip cannot go back that far. `/etc/rc2.d/S01year` on the disk therefore
sets the year to 1993 at every boot; the day and the hour are today's.

## The disk

`/data/vms/streamhost/assets/indigo2/disk/irix405-indigo2.raw`, 2 GiB with holes (0.5 GB), its sha256 in the tile script. It is not in this
repo: it holds SGI's software and the station's ICQ password. Made on the development Mac, once:

1. From the CDs: IRIX 4.0.5H, then SGI's patch CD for the R4400, NFS, the IRIS Development Option 4.1 (the C compiler) and the Elan DemoBook
   (product `demos`, all but the source code).
2. `cd /dev; ./MAKEDEV hdsp`: without these nodes there is no sound.
3. `scripts/indigo2/guest/sources.sh` on the host, its folder to `/usr/people/guest/src`, then the builds and `museum.sh` it names.
4. A clean shutdown, and the disk is copied with nothing running.

`4DWm*interactivePlacement: false` lets windows open by themselves; the default waits for a click for each one.

## The start view

DemoBook, the console and ICQ as before, a PostScript clock (`xdpsclock`), and the sharks of `atlantis` as a screen saver after four minutes. `scripts/sgi/start-view.sh indigo2 1` makes it on
the restored golden. It is on the overlay in the snapshot, not on the disk: a cold boot has the old desktop. The SGI stations have
start views of their own, so that they do not look alike. Log out of the serial console before the `SAVEST`, and empty the ARP table
(`arp -d`), or the machine looks for its neighbours at old addresses after every reset.

## Baking the golden

As on [`o2`](o2.md): a snapshot names the host architecture and the binary, so it is made on labhost, and again after every new binary.
Start the launcher in a sandbox with `IRIS_STATE=` and `IRIS_STATE_RW=1`. At the login screen double-click the picture `demos`. A welcome with
sound plays for about forty seconds: wait until it is silent, ICQ has HiveBot online and the compiler rests, park the pointer on the
shelf and send `SAVEST golden`. `state/jit` keeps the recompiled code between runs: open the demos once with the store writable.

To change a golden instead: restore it with the cable out, move the pointer at least every minute (after four without it the sharks come, and a
`SAVEST` would keep them), make the change over the console line, run `icq-hold.sh`, log out, move the pointer and save. The console
line loses bytes of a long burst: send a file a line at a time and compare its size. `double-click.sh` allows 900 ms for a double click.

## Back to the Iris before 2026-12-30

`assets/indigo2/iris.pre-6740fa52` and `stations/indigo2/state.pre-6740fa52` belong together. With that Iris the GL demo `fractal` soon draws
its landscape under its own control panel.

The newer Iris also waits up to 10 us in each poll of a running graphics DMA. IRIX times its delays with a loop it measures at boot, and the start
view keeps that measurement: 76 ns a turn (the word at 0xffffb120). A copy restored on a faster host, where a cold boot measures 11 to 13 ns, runs
through its 500,000 polls in 30 ms instead of half a second, reports "VDMA TIMEOUT" and can lose the desktop.
