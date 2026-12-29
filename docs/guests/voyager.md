# SPARCstation Voyager (`voyager`)

Solaris 2.6 5/98 with CDE and HotJava 1.0, for the 3D model of a SPARCstation Voyager. Slot 244, UDP 54244, TCG.

LEMU's machine `Voyager` is a sun4m with a microSPARC II, OpenBIOS and the TurboGX (cg6) of the real one, here with 64 MB. The picture has the
1024x768 of the machine's own 12-inch panel, in 256 colours. HotJava on its welcome page is what a photograph of a real Voyager shows.

## Emulator

LEMU as in [v120.md](v120.md), 32-bit SPARC alone, in its own prefix `/opt/qemu-lemu-sparc`: `LEMU_TARGETS=sparc build-qemu-lemu.sh`. Patches for the cg6:

* `0008`: the place of the hardware cursor, for `kh-ptr`.
* `0009`: text and shapes as Solaris draws them.
* `0010`: the card's FCode took whole megabytes of addresses, OpenBIOS has 768 KB. Solaris 2.6 died with "Trap 0x29" before its first line,
  on every sun4m with a cg6. The compiled `QEMU,cgsix.bin` is beside the patches.
* `0011`: `reject-short=on` of `kh-ptr`. Once under load, just after a restore, homing took a stop 18 pixels short of the corner for the corner,
  and the pointer of that session was 20 pixels off. `0012` does the same for counts lost farther out.
* `0012`: a station restored within seconds of its start had its pointer up to 380 pixels off for the whole session, since what `kh-ptr` had
  reckoned was about the guest before the restore. With `reject-short=on` it sees the restore and finds the pointer again.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/voyager/voyager-base.qcow2` | 511 180 800 | `14b25dc82b65fc0f4018a6004dfcac796feaea9d597b91118656cb6105e921f9` |
| `stations/voyager/disk.qcow2`, an overlay with the checkpoint | | changes in use |

Our own installation from Sun's CD: archive.org item `sun_solaris`, `Solaris/2.6/SPARC/Solaris_2.6_Software_05_98.img.bz2`, unpacked 567 126 016 bytes,
SHA-256 `3c78dc2471fc8cfaba1d7d660d9f20e4d258eb112940d0a8fdcb90a142baf6ce`. No product key was asked for or typed. The disk is not in the repo and not ours
to pass on; `tiles/voyager.sh` only checks the hash. It also holds the station's ICQ password (`/.gaimrc`).

Entire Distribution over the serial console, host `voyager`, `/` 1890 MB, swap 130 MB, time zone EET; root logs in without a password. Then the scripts of
[`STATION-voyager.md`](../lab/retronet/STATION-voyager.md). The machine must never be given a network other than the retronet port.

## Checkpoint

It has to be taken on labhost. Some RAM blocks of the cg6 are 4 KB, and a host with 16 KB pages rounds them up: the trap of [v120.md](v120.md).

To take it: start without `-loadvm`, log in as `root` with an empty password, wait for the four programs (a minute and a half). Close HiveBot's greeting.
Drag HotJava 78 pixels to the right, so that its left edge is at x=100. Rest the pointer at 860,600, `stop`, `savevm golden`.

The one in use is from 2026-12-30: the one before it, restored in a clone, with [`cmaphold`](../lab/retronet/STATION-voyager.md#the-colours-of-gaims-windows)
started and saved again. The old disk is beside it as `disk.qcow2.pre-gaimvarit-20261230`, with its hash.

**A clone for a small change** keeps the ARP table right when its tap ends in a network namespace whose interface has the MAC of `vmbr-rn` and
the address `10.99.0.1` alone. `labctl.d/shexec.py` works from there, and Gaim keeps waiting instead of signing off.

## Commands

`labctl exec voyager "<cmd>"` is a root `/bin/sh` behind the guest's inetd, [`sh_tcp`](../lab/EXEC-CHANNEL-SPEC.md). After a new checkpoint without it:
`scripts/build-guests/unix-exec/enable-exec.py voyager` on labhost, then recapture.

## Things to know

* The X server accelerates the mouse; `/.dt/sessions/sessionetc` runs `xset m 1 1`, and `kh-ptr` misses by hundreds of pixels without it.
* The first connection to `ptr.sock` after a cold start can fail to find the pointer. The next one does.
* `init 5` typed into a shell that ends at once dies with it: use `nohup`.

## Measured on labhost, 2026-12-28

| What | Result |
|---|---|
| cold start to the login screen | under 90 s at nice 19, load 19 |
| restore into a new process | the same picture |
| idle, CDE, HotJava and Gaim open | 17 % of a core, 160 MB of memory, host load 35 |
| pointer | 24 restores, a session at once after each, 12 of them at a quarter of a core: 0 px error, 75 to 852 ms |
| pointer from a browser, restored 0 to 3 s after the start | 12 of 12 on the spot or a pixel off (`0012`); without it some hundred pixels off |

On the development Mac: ten points, 0 px error, 37 to 356 ms; idle 4 % of a core.
