# Sun Ultra 40 (`ultra40`)

Solaris 10 6/06 x86 (kernel patch 118855-14) with the Java Desktop System 3 (GNOME), for the 3D model of a Sun Ultra 40. Slot 160, UDP 54160, KVM.

**The machine.** The Ultra 40 (Sun's code name A71) is the Opteron sibling of the Ultra 45: one or two AMD Opterons of the 200 series, the same
case, announced on 30 January 2006 with it. Sources: `registry/posters/sources/ultra40.md`. The [Ultra 45](ultra45.md) shows the same system and
desktop on a translated SPARC; the museum's Ultra 20 ([`solaris`](solaris.md)) shows Solaris 10 with the older CDE.

**What it is not.** The board around the processor is QEMU's i440FX with a plain VGA, not Sun's nForce with an NVIDIA Quadro. `prtdiag` says
*Sun Ultra 40 Workstation* and *AMD Opteron(tm) Processor 246* because `-smbios` and `-cpu` say so. `psrinfo -pv` still says `GenuineIntel`:

**Trap, `vendor=AuthenticAMD`.** With it Solaris gives 32-bit programs AMD's `SYSCALL`, which an Intel host does not run in that mode, and the kernel
panics with a double fault while it starts. The processor's maker therefore stays the host's.

## Emulator

`/opt/qemu-museum-8` ([MUSEUM-QEMU.md](../lab/MUSEUM-QEMU.md)), 1 GB of memory, one processor at 2.0 GHz (`tsc-frequency`): Sun's smallest Ultra 40.

**Screen:** 1920x1200 in 24 bits, the native size of Sun's 24.1-inch display of that time. Xorg's `vesa` driver on QEMU's VGA with 16 MB.

**Pointer:** `gallery-hid-pci` and the driver [`solaris-galleryhid`](../../streamhost/guest-agents/solaris-galleryhid/README.md).

**The driver corrupted the kernel's memory until 29 December 2026.** `ghid_copyout_result` gave `mcopyout()` the block that the message already carried;
`mcopyout()` frees that one first and then links it. Each start of Xorg did this, and once a login hung with the kernel walking a block linked to
itself. With `set kmem_flags=0xf` in `/etc/system` the old driver panics at the first start of Xorg with `ghid_copyout_result` on the stack; the
corrected one went through three starts and a login. Any station with an older build of the driver has the fault in its checkpoint.

**Sound:** QEMU's AC97 on Solaris' `audio810`, after `update_drv -a -i '"pci8086,2415"' audio810`. The driver takes 100 interrupts a second while it plays.
`audioplay` does not return at the end of the file: it waits in `AUDIO_DRAIN`. Ctrl-C ends it. In a browser on another machine the sound starts 0.3 s after Enter (the signal was measured, nobody listened).

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/ultra40/ultra40-base.qcow2` | 4 637 392 896 | `87e2ee13788bdb07e86ecdb3f35a1fd95eb4d38a255c753fdd18ce94e1a40c72` |
| `stations/ultra40/disk.qcow2`, an overlay with the checkpoint, before the first start | 541 523 968 | `da4c433aa64a55c97991a5b275c1db87d85efde25619060c906e083f9a662656` |

Our own installation from Sun's DVD, archive.org item `solaris-10-6-06-enterprise-system`, `Solaris10_606_x86.iso`, 3 025 121 280 bytes, SHA-1
`af8be4af3d4b8a55f9294a49379277bfcb2f85cf`, checked. The disks are not in the repo and not ours to pass on; `tiles/ultra40.sh` only checks the hash.

### From the DVD to the museum's machine

1. `scripts/build-guests/ultra40/install.sh` installs without a hand on it, about 20 minutes: a JumpStart diskette, and DMA switched on in GRUB. Its steps ran one
   by one for this disk; the script as a whole has not been run since it was put together.
2. The first start from the disk stops at `kdmconfig` on the serial console. Esc-3 twice leaves it. Root has no password.
3. Build and install the pointer driver in the guest (`/usr/sfw/bin/gcc` is there), then `guest/first.sh`.
4. Log in once on the screen. The desktop writes its own `star.desktop` at the first login, so `guest/desk.sh` comes **after** it.
   Answer *Never register* to Solaris' registration, close Mozilla's licence notice, and open GIMP and jEdit once: both have a first-run window.
5. StarOffice 7: Sun's Binary Code License, accepted as on the Ultra 45 with the approval of the museum's owner; empty user data, *Workstation*, *Never register*.
6. The exec channel (`scripts/build-guests/unix-exec/`, with `e1000g0` in place of `hme0`), then
   [`ultra40-retronet.sh`](../../scripts/retronet/guest/ultra40-retronet.sh), and a cold start for the firewall.

`/Desktop`, `/.gnome2/session-manual` and `/usr/share/ultra40/autostart` work as on the Ultra 45.

## Checkpoint

Called `golden`, taken on labhost on 29 December 2026 after a cold start with the station's own launcher.

To take it again: start without `-loadvm`, wait for the login screen (keys typed earlier are lost), log in as `root` with an empty password. The screen stays black for
up to a minute. Then:

- Mozilla by its title bar to the right of the icons, and its corner to 1596,922. The space to its right must hold only one messenger window: after
  a restore Gaim signs in again and its window goes to the first free place.
- Java once, as on the Ultra 45: open the Clock applet in a new window, wait for it, close the window.
- `xset q` says that there is no DPMS and that the screen saver's timeout is 0.
- Gaim sends a sign of life every 60 s and notices a lost connection only then. Watch it with `tcpdump -i ultra40rn0 'src 10.99.0.6 and tcp port 5190'` and save
  about 8 s before the next one. Delete the ARP entries of `10.99.0.1` and `10.99.0.2` and `sync` just before `savevm`.

## Network

On the retronet at `10.99.0.6`, fixed, without a default route: Mozilla opens the museum's web, Gaim has HiveBot on its list, and `lp`, Mozilla and StarOffice print on
[`hpm477`](hpm477.md). [`STATION-ultra40.md`](../lab/retronet/STATION-ultra40.md).

## Measured on labhost, 29 December 2026, in a sandbox rig, host load 10 to 14

| What | Result |
|---|---|
| Restore in the running emulator | 1.4 to 2.0 s, about 20 times |
| Restore in a new process, with the tap and the launcher's own waits | 5.8 s |
| after a restore | the exec channel answers in 0.1 s; five targets across the screen, each hit to the pixel |
| Gaim after a restore, its old connection closed on the server | signed in again after 18 s |
| StarOffice 7, double click to an empty document | about 5 s (Ultra 45: 56 s) |
| CPU of one core | 1 % idle with `prstat` |
| memory (RSS) | 650 MB after a restore |

With one viewer on the live station at 1920x1200, windows dragged and Java 2D Demo running, 11 samples of 5 s: the emulator took 7 to 91 % of one core and the
stream daemon 5 to 69 %, at most 160 % together. A second measurement during steady dragging gave 119 % and 90 %, about two cores for moments. A frame was encoded in about 5 ms, and the stream ran at 43 to 50 frames a second while the picture moved.
In a browser on another machine: about 34 frames a second while a Mozilla window was dragged, with one pause of 0.6 s, and about 46 in Java 2D Demo. The pointer was
within 2 pixels at three points; capitals, special characters, double click, drag and the right button work.
