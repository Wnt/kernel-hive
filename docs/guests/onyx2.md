# SGI Onyx2 — IRIX 6.5 under Iris (`onyx2` station)

The museum's Onyx2 (Silicon Graphics, 1996): one MIPS R12000 at 270 MHz, 1 GB, one InfiniteReality2 pipe with one raster
manager, with IRIX 6.5.30. The 3D hall has a rack of it as an exact model.

- Slot / UDP: `251` / `54251`; the display number `:251` is a label, there is no X server. Container uid base 3276800
- What runs here: the Onyx2's own build of [Iris](https://github.com/Wnt/iris), branch `onyx2` (BSD-3), in a systemd-nspawn container
- Network: the retronet, [`STATION-onyx2.md`](../lab/retronet/STATION-onyx2.md)
- Frames, input, sound: as [`indyr4400`](indyr4400.md): IFB1 shared memory, `mamectl/1`, an audio FIFO
- Reset: `LOADST golden` in the running machine; a start is a new process that restores the same snapshot
- Builders: `scripts/build-guests/tiles/onyx2.sh`, `scripts/build-guests/emulators/build-iris-onyx2.sh`
- Login: `demos` without a password, logged in by itself. `root` has none either
- State: hidden. **No golden has been made on labhost yet, so the station does not start**

## The machine

Iris profile `onyx2_ip27`: the deskside Onyx2. The rack in the hall holds the same boards in two modules; the sign says which one runs.

`IRIS_IDLE_LOOP` (station.env) has two address ranges of this disk's `/unix`: `idler` to the end of `idlerunq`, and
`wait_for_interrupt` to the end of `idle` (`nm -Bpn /unix`). Both must reach to the ends of their functions: with the first cut at the
start of `idlerunq` an idle desktop took 25 % of a core of the development Mac, with the whole of it 3 %.

The session runs `xset m 1/1 0`. The host finds the pointer under other cursor shapes by the counts it has sent, so the guest must not
accelerate it.

Quake tints the whole screen when something is picked up, as SGI's build does. If it is killed the tint can stay until the next reset.

## The disk

`/data/vms/streamhost/assets/onyx2/disk/irix6530-onyx2.raw`, 8 GiB with holes (3.7 GB), its sha256 in the tile script. It is the public
IRIX 6.5.30 disk image for the IP27 family with games, changed once by `scripts/onyx2/guest`; `make-disk.sh` has the order of the steps
and the image's sum. The disk is not in this repo: it holds licensed software and the ICQ password.

## Baking the golden

As on [`fuel`](fuel.md): on labhost, again after every new binary, and with the tap down
([`STATION-onyx2.md`](../lab/retronet/STATION-onyx2.md)). Fill `state/jit` first by opening each program once with the store writable.

## Measured

On labhost (Xeon D-2146NT, limit of two cores, load 13 to 18), 2026-12-28, with an earlier build of the same branch and an empty store of
compiled code:

| | |
|---|---|
| Quake, 640x480 | 2.9 to 3.3 pictures a second |
| Tux_and_Iris | 4.3 to 6.3 pictures a second |
| Town | 0.9 pictures a second (first build, 2026-12-27) |

On the development Mac (M5), 2026-12-28, with the station's version of the source:

- All seven 3D programs open from their icons. Windmill, Faces, Tux_and_Iris and Town draw 52 to 54 pictures a second.
- Cold boot to the login prompt 66 s. `SAVEST` 2.2 to 2.6 s. After a restore into a new process the desktop is back and Gaim signs in after 9 s.
- The pointer lands within a pixel over the desktop, OpenOffice's toolbar and its page.
- IRIX's `sfplay` gives sound.

Not tried: the light demos on labhost, the station through a browser, a phone.
