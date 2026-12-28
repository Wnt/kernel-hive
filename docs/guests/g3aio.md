# Power Macintosh G3 All-in-One (`g3aio`)

Apple, 1998, sold to schools: PowerPC G3 with 128 MB, ATI Rage Pro, Mac OS 8.1. Host-native **DingusPPC** (GPL 3)
at commit `82aa59be`, with our patch `streamhost/dingusppc-patches/0001-kernel-hive-kiosk.patch`. No QEMU, no X
server. Its Ethernet is on the museum's own network ([`STATION-g3aio.md`](../lab/retronet/STATION-g3aio.md)). Slot 237, UDP 54237. **Hidden** (`listing.state`): it streams at `/os/g3aio` and is in no list.

QEMU's `g3beige` was tried first: its OpenBIOS stopped before the system folder with this disc and with one of Mac OS 8.6.

## Reproduce

```
DINGUSPPC_BUILD=<scratch> scripts/build-guests/emulators/build-dingusppc.sh gen     # then run it, see the script
DINGUSPPC_BUILD=<scratch> DINGUSPPC_DEST=<assets> scripts/build-guests/emulators/build-dingusppc.sh use
G3AIO_STAGING=<disk, ROM, settings> G3AIO_ASSETS=<assets> scripts/build-guests/tiles/g3aio.sh
```

The live assets are `/data/vms/streamhost/assets/g3aio`: `bin/dingusppc` and `media/`, 115 MB on the disk.
The shipped binary was built in a Debian 13 container for amd64 with AVX2 (needs glibc 2.38 and `libsdl2-2.0-0`;
SHA-256 `9d4bbb12f240216544bfa8db529de7ec1b0b5c787db2d3024f84ade394b1f59c`). Its profile is a boot on amd64.
It has the lamps of the drives. Until it is installed the live asset is the build before it, `70afbbc3…f4362d310`.

| File | From (archive.org item) | SHA-256 |
|---|---|---|
| `InstallAIM4.2.1147`, as MacBinary, for the messenger | `MacHome-Journal-CD-January-2001`, MacHome January 2001/Software/Networking | `96f1d79b5838513ca531a04be72efada10ed9f979cc14553fa500163fd8f28b0` |
| Mac OS 8.1, the disc of this model, 691-1802-A | `691-1802-APower_Macintosh_G3_For_all-in-one_computers._SSW_v8.1._Disc_v1.0_CD` | `223c054a08011720424b8001e761ee9511d748b4124639de9fb1a280d07d3718` |
| `g3v3.rom`, `78F57389 - Power Mac G3 (v3).ROM` | `mac_rom_archive_-_as_of_8-19-2011` | `6e389f7f2621d0a8e0302a68946cb49eef4fe17a650a0b5da1c0314e53b5c55c` |
| ClarisWorks 5.0 | `U97073-070A` | `7fda492b903b4324c394a20ba9a2e12f5a210a7ab77a5fef2c5269062ad7a940` |
| Kid Pix Studio Deluxe | `kid-pix-studio-deluxe-macintosh` | `a85d2fd3ff750b39e5ead2fdf6ca83b46b31ed216f50b0dc3aed2c983477962b` |
| Number Munchers | `number-munchers-soft-key-1990` | `a6d666d7786bc8f8b0e19132075ff828ab6c0b0b918841839968e005137df9a5` |
| The Oregon Trail | `OregonTrailMacintosh` | `5d996015ad6e83ad41e37ef9e94d211ee664775a2feb9240dd6ada9bc73edd93` |
| Mavis Beacon Teaches Typing 2.0 | `MavisBeaconMacintosh` | `e962e11d3631c171d5d69b8b3597a0fe70b413da3d06df8773ff1362f593999b` |
| HyperCard 2.3 demonstration stacks | `apple-hypercard-sales-tool-and-demo-cd-version-2.3` | `6f9db5700bb88177f4030ef5e2ed7b0c1a27325a26278004e12b874c20dd4c9a` |
| HyperCard Stack Player 2.2 | `hypercard_hypercard-stack-player-22` | `f5c8f1b5f749467d7c5a6cffeb1f4fe7fe3424eab43ed755604b63726e449060` |

All of it belongs to its owners (Apple, Claris, Brøderbund, MECC and others), so none of it is in the repo. The ROM is
version 3 of the beige G3 board. Whether the All-in-One left the factory with this version has not been checked.

The disk was installed by hand from those discs: 1000 MB, HFS, virtual memory off, Energy Saver never, 832x624. These
extensions are off, because the emulated serial chip does not answer them: AppleTalk and its Open Transport stack
(`Open Tpt AppleTalk Library`; the small `OpenTptAppleTalkLib` is on, the TCP/IP control panel needs it), AutoRemounter, File Sharing, AppleShare, LocalTalkPCI, Serial (Built-in), modem and remote access. The ATI,
other printer, 10/100 Ethernet, Iomega and UDF extensions went off in the same hunt and may not have been at fault.

## The patch

- **The machine** `pmg3aio`: the G3 board with the identity bit of the All-in-One.
- **Kiosk** (`DPPC_KIOSK`): no window and no debugger prompt.
- **Restore** (`DPPC_RESET`): the process that boots the machine stays at its ready desktop for good, and visitors use a
  forked copy of it. `reset` on `reset.sock` drops the copy and makes a fresh one, and so does Special > Shut Down,
  Restart or a crash. The daemon and the stream stay up (`SH_RESET_CTL_*`). The copy sets the Macintosh clock forward by
  the time that has passed. `mame.pid` is the first process; `g3.pid`, which the daemon pauses, is a link to the kernel's
  list of its children, so it always names the copy that runs.
- **Picture**: IFB1 to `fb.shm`, only the rows that changed. **Sound**: 48 kHz stereo to a FIFO.
- **Keys and pointer**: `vicectl/1` on `ctl.sock`. The pointer is absolute: the patch writes Mac OS's own low-memory
  variables (`MTemp`, `RawMouse`, `CrsrNew`), so the arrow is where the visitor's is.
- **Lamps**: the verb `LAMPS` on the same socket. After it the emulator says `EV LAMP hd 1` or `cd 1` when a drive reads
  or writes, `0` when it has rested for 60 ms, and `EV DRIVE` with the place on the disk (docs/lab/DRIVE-SOUNDS.md).
  A boot is about 1,000 moves. A reset closes the socket, and the streamhost asks again.
- **Clock**: the guest counts instructions, and the patch holds that count to the host's clock. `DPPC_PACE=5` is 31 million
  instructions a second; 4 is twice that, which a core of the museum's server cannot keep up with. While it boots it runs
  as fast as it can and is black, deaf and silent.
- **Rest** (`DPPC_REST`): Mac OS 8 never sleeps, so its idle desktop costs as much as a busy one. With no input, no sound
  and a still picture the guest gets a quarter of its instructions a second, and its clock keeps the true time.
- **Speed**: the opcode table is looked up with the bits that matter only, so that it fits the first-level cache, and
  the inner loop keeps the program counter in a register.
- **Ethernet** (`DPPC_NET`, `DPPC_NET_MAC`): upstream had the registers of Heathrow's BMAC, and we added its two DMA
  channels, its interrupts and a cable, a tap or a byte stream (`core/netwire.h`). Mac OS's own driver `Ethernet
  (Built-In)` runs it. The restored copy plugs the cable in anew; the first process has none.
- **Disk**: mapped copy-on-write. Nothing a visitor does reaches the file.

## Keys

The `classicmac` family: Super is Command, Alt is Option, Ctrl is Control, Insert is Help.

## Measured on the museum's server

On 26 December 2026, a Xeon D-2146NT with a load of 9 to 15:

- Cold start to the ready desktop: 48 to 52 s, at the start of the service only. A restore through `/restore/g3aio`:
  0.29 s, and the stream stays up.
- At `DPPC_PACE=4` the guest clock ran at 0.5 to 0.6 of the true speed. At 5 it keeps time. While somebody uses the
  machine it takes nearly a whole core (94 %), with a still desktop 28 %, and without visitors the daemon stops it after
  a minute.
- Memory: 172 MB for the first process, and the pages that the running copy changes.
- Seen through the daemon (`station-drive.py`): the arrow at the point asked for, a sentence typed in ClarisWorks, a game
  of Number Munchers with a score, the fresh desktop after a restore. A pencil line in Kid Pix was seen in a rig, and
  The Oregon Trail as far as the second day, and sound as a real waveform, on the build machine only.

The daemon has to know the backend `viceptr`; `streamhost-6ce352ed` did not, and the service then fails at each start.

Special > Sleep turns the screen black. A key wakes the machine; a click does not.

## Not there

HyperCard itself (the disc has only the player and stacks), CD-ROMs and diskettes.
