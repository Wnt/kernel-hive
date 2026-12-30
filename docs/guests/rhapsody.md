# rhapsody guest — Rhapsody 5.1 Developer Release 2 for Intel

Status: live. Since 2026-12-30 the machine has 160 MB, a 1600x1200 picture in 32 bits, sound, three
SCSI disks and the video editor HiveCut; the hall shows it as an Intergraph TDZ 2000 (1998).
Candidate research: [`docs/lab/research/candidate-rhapsody.md`](../lab/research/candidate-rhapsody.md).

Why it is here: the hinge between the `nextstep` station (pure NeXT) and the
`macos` poster — Apple's Platinum Finder on the NeXT/Mach substrate, the
release where "Mac OS X" (as Mac OS X Server 1.0) starts.

## Identity and source

- Public ID / tile directory: `rhapsody`
- Reserved slot / UDP port: `146` / `54146` (`kh-claim take udp 54146` during bring-up)
- Archetype: `beige-tower-crt`
- OS: **Rhapsody 5.1 Developer Release 2 (DR2) for Intel**, kernel banner
  `Rhapsody Operating System Release 5.1 ... Apple 5.1 Mach for Intel`,
  built `Fri Apr 17 1998` — Apple, preservation-class (commercial, no freeware
  re-release; same posture as NeXTSTEP 3.3).
- Media: archive.org item **`rhapsody5.1`** ("Apple Rhapsody 5.1 DR2 for i386"),
  directory `Rhapsody_5.1/`, three gzipped raw images (md5 as published by
  archive.org, verified after download):
  - `rhapsody_5.1_boot.img.gz` — 1,003,159 B, md5 `3ecf7b827aeacba44c57ab834d02d942`
    → `rhapsody_5.1_boot.img` 1,474,560 B (1.44 MB boot floppy)
  - `rhapsody_5.1_drivers.img.gz` — 454,392 B, md5 `001b684b921cd10b39f8463860f77985`
    → `rhapsody_5.1_drivers.img` 1,474,560 B (Device Drivers floppy)
  - `rhapsody_5.1_install_cd.img.gz` — 261,172,123 B, md5 `f3d7d0766abe320aa52e100a4cbca803`
    → `rhapsody_5.1_install_cd.img` 630,116,352 B (raw CD image, label `RhapsodyDR2`)
  - Staged in the sandbox at `/data/vms/sandbox/rhapsody/media/`.
- Reference only (not used by the station): archive.org
  `rhapsody-install-ready-to-configure` — a DR2 disk (`rhapsody.vmdk`, 8 GiB
  virtual) installed by someone else on a **patched QEMU 0.9.0**
  (`-rhapsodymouse`, `-m 128`, `-hda`, `-cdrom`, `-net nic,model=ne2k_pci`).
  It documents which QEMU generation the community had this working on, and
  is kept as a fallback disk at `media/r2c-preinstalled.qcow2`.

## Boot ladder (what actually happened, in order)

All on the box's stock `qemu-system-i386` 11.0.2 (pve-qemu) unless noted,
`-M pc-i440fx-11.0 -cpu pentium2 -m 64`, one IDE disk (2 GB qcow2), IDE
ATAPI CD, floppy, `-vga std`, `ne2k_pci`, serial Microsoft mouse
(`-chardev msmouse -serial chardev:`), `-display dbus,p2p=on`.

(The install-phase rig used `-vga std`, `ne2k_pci` and a serial Microsoft
mouse; the installed system's device set is what the launcher ships — see
"Install" below.)

1. Boot floppy boots on QEMU 11 under TCG: language prompt (720x400 text)
   → "prepare to install" → asks for the Device Drivers floppy (`change floppy0`
   over QMP). The drivers disk lists SCSI adapters first; **page 3, option 4
   "Intel PIIX PCI EIDE/ATAPI Device Controller (v5.01)"** is our i440fx and
   is auto-detected as `Dev:1 Func:1 Bus:0`. Then "no more drivers" (1) loads
   the Mach kernel from the CD.
2. Kernel comes up (640x480 installer window), sees `IDE Disk 0 (Type 255) -
   2047 MB` and the ATAPI CD (`sd0: QEMU DVD-ROM`); erase whole disk → "Copying
   base system…".
3. **The wall**: after 0–90 MB, `hc0: interrupt timeout, cmd: 0xc5` (Write
   Multiple) or `hc1: interrupt timeout, cmd: 0x28` (ATAPI READ), "Resetting
   drives…", and every later IDE command times out (writes trickle at
   ~1 MB/min through retries). Under KVM it happens on the first ATAPI read.
   This is the "endless lockups with the EIDE driver" the community reports for
   every QEMU newer than ~0.9, and the reason VOM pins 0.8.2.
4. Dead ends tried: KVM with its own in-kernel PIC (worse; KVM with QEMU's PIC works, see "KVM and disk DMA"), `-M isapc` + the generic "EIDE and ATAPI"
   driver (garbage screen under KVM), QEMU 7.0.0 build (moot once the root
   cause was found — its IDE/PIC core is the same as 11's).

## Root cause: a guest PIC race QEMU makes frequent

Traced with `-trace enable=pic_*,ide_*` (QMP `info pic` shows the end state:
master `isr=04 irr=04`, slave `irr=80 isr=00`). Sequence at the last IRQ15
that was ever delivered:

1. The ATAPI read completes; QEMU raises IRQ15 (slave line 7 → master IRQ2,
   edge-latched into the master's IRR). The 100 Hz timer (IRQ0) fires in the
   same window — under TCG both land between two TB boundaries.
2. The CPU takes IRQ0 (higher priority). Mach's interrupt prologue **masks the
   slave PIC (`imr=0xff`) and the master except the cascade (`0xfb`), then sends
   a non-specific EOI to both PICs before running the handler**. Masking the
   slave drops the slave INT line, but the master's edge-latched IRR2 stays.
3. The master's EOI clears ISR0; the master now delivers IRQ2 → INTA → the
   slave has nothing unmasked → **spurious IRQ15** (vector 0x4f). Rhapsody's
   handler reads the slave ISR, sees 0, and returns **without EOI'ing the
   master** — leaving ISR2 in service forever. From then on no slave interrupt
   (IDE 14/15) can be delivered: `interrupt timeout`.

A real 8259 pair behaves the same way, but the coincidence is rare on hardware
and constant under QEMU. Fix: `hw/intc/i8259.c` — on a spurious cascaded INTA
(slave supplied 7 with nothing in service) take the master's ISR2 back out of
service. Opt-in via `KH_I8259_LENIENT_CASCADE=1` so the same tree stays stock
otherwise. Built as a station-specific `qemu-system-i386` from the kernel-hive
QEMU fork (11.0.2 + fast-poll) into **`/opt/qemu-rhapsody`**, like
`/opt/qemu-hppa` for hpuxvue; patch source
`streamhost/qemu-patches/0006-i8259-lenient-spurious-cascade.patch`.

## KVM and disk DMA (2026-12-29)

The station ran on TCG until 2026-12-29 and was slow to use. It runs on KVM since,
and needs two things for that. Either one missing makes it unusable.

1. **The PIC must be QEMU's**: `-machine ...,accel=kvm,kernel-irqchip=split` with
   `KH_I8259_LENIENT_CASCADE=1`. KVM's in-kernel PIC does not have the cascade fix
   above, and the guest wedges in the boot's first disk reads with the same end
   state (master `isr=04`, slave `irr=c0`). `kernel-irqchip=off` works too, but
   only with `-cpu pentium2,-apic`.
2. **The disk must be on bus-master DMA.** Apple's EIDE driver does PIO with a loop
   of single 32-bit `in` instructions, one KVM exit each: about 300 KB/s, slower
   than TCG. DMA has two switches:
   - `"Bus Master" = "Yes";` in `/private/Drivers/i386/EIDE.config/Instance0.table`
     (the old file is beside it as `Instance0.table.pio`);
   - bit 2 of the IDE function's PCI command register. The driver reads it and
     stays on PIO when it is clear. A period BIOS sets it, SeaBIOS does not. The
     launcher sets it over QMP on a cold boot, while the boot prompt counts down.
     The golden carries the bit, so a reset needs nothing.

   `dmesg` says `hc0: PCI bus master DMA: Enabled` and `hd0: using DMA transfers.`

A golden made under TCG does not run under KVM: `KVM: entry failed, hardware error
0x80000021` (the saved task register is marked available, not busy; that is the
likely reason, not a proven one). So the move took a cold boot and a new golden.

Measured on two clones side by side, the old golden on TCG and the new one on KVM:

| | TCG, PIO | KVM, DMA |
|---|---|---|
| perl loop, 300 000 rounds | 2.38 s | 0.19 s |
| 20 MB from the raw disk | 9.64 s | 0.26 s |
| TextEdit, double-click to its window | 9.5 s | 1.3 s |

About 50 s of disk reads and copies with the mouse moving throughout lost no
interrupt. The emulator's idle CPU use is the same as before, about 40 % of a core.

## Install (what was done, in order)

- Rig: `/data/vms/sandbox/rhapsody/rig/launch.sh` (kills by pidfile, boots,
  restarts the borrowed daemon; `BOOT=disk|floppy`, `QEMU=`, `ACCEL=`, `FDA=`,
  `VGA=`, `NIC=`), `drive-install.sh` (the installer keystrokes via
  `qmp-type.py --qmp`), `k.sh <wait> [keys]` (keys + screendump to
  `shot/cur.png`), `goto.sh X Y [click]` / `mm.py dx dy step` (paced PS/2
  pointer moves; see the pointer note below).
- Text installer (boot floppy → drivers floppy → CD): English (1) → 1 →
  drivers floppy (`change floppy0` over QMP) → 7, 7, 4 (Intel PIIX PCI
  EIDE/ATAPI) → 1 → Ok (1) → IDE Disk 0 (1) → erase entire disk (1) → start
  (1). ~450 MB of writes, ~35 min under TCG on a loaded box. Ends with
  "Copying of Files Completed … Remove the disk … press Return" →
  `eject -f floppy0`, Return → reboots from the disk.
- First disk boot lands in the graphical **Configure.app** (640x480, grey
  desktop pattern, Platinum look). Choices made there:
  - Display: **Cirrus Logic GD5446 PCI Display Adapter (2MB) (v5.00)** — an
    exact match for QEMU `-vga cirrus`; mode **800x600 60 Hz RGB:555/16**
    (list goes up to 1152x864; 640x480 and 1024x768 exist too). "Default VGA
    Adapter" and "Generic SVGA Adapter" also exist but were not needed.
  - Pointing Device: **PS/2 Mouse** (the default — so the candidate note's
    "serial mouse only" was wrong: the serial mouse is what VOM chose, not
    what DR2 requires; the rig now runs without `msmouse`).
  - Network: **Intel EtherExpress PRO/100B PCI LAN Adapter (v5.00)** — QEMU
    `-device i82557b`. No NE2000/PCnet driver in DR2's list. **This pairing is
    TX-only** and was later replaced by **DEC Generic 21X4X** (QEMU `tulip`)
    when the station joined the retronet: QEMU's `eepro100` does not implement
    the flexible receive-buffer-descriptor mode Apple's driver programs, so
    `Ipkts` never leaves 0 — see
    [`../lab/retronet/WEB-STATION-rhapsody.md`](../lab/retronet/WEB-STATION-rhapsody.md).
  - Save → the graphical **Install Rhapsody** package picker (Essentials
    104 MB + all Other Packages = 384 MB) → Install.
- Setup Assistant (after the first disk boot on the final device set): USA
  keyboard; LAN, manual IP **10.0.2.15/24**, router **10.0.2.2**, DNS
  **10.0.2.3** (slirp — all three superseded by the retronet addressing below),
  hostname `rhapsody`; no NetInfo; time zone "Turkey"
  (the EET band — Helsinki is not in DR2's list); no NTP; date left at the
  kernel's May-1998 default; local user **guest** with **autologin**; root
  password set (credentials: `guest/rhapsody` in the private store).
- Shutdown from the desktop: File → Log Out → **Power Off** ("It's safe to
  turn off the computer"), then kill QEMU by pidfile. A pristine copy of the
  installed disk (before any golden) is at
  `/data/vms/build/Rhapsody/rhapsody-installed-pristine.qcow2`; the three media
  `.gz` are in the media cache (`media_cache_put`, labels
  `rhapsody-5.1-{boot-floppy,drivers-floppy,install-cd}`), so the builder's
  media phase is a cache hit.
- Pointer facts (measured with QMP `mouse_move` + screendump diffs):
  **1 unit → 0.478 px** in both axes (`SH_CURSOR_SCALE=2.09`); the guest's
  PS/2 driver decodes garbage (sign flips, jumps to the far corner) when
  moves are pushed faster than it drains the i8042 queue — pace moves
  (~150 ms apart in the rig helper) and keep single deltas ≤ ~100 units. None of
  this constrains the SHIPPED pointer any more, which injects a single 2-unit
  nudge and never a walk; it still constrains any rig that drives the guest by
  relative motion. In NeXT lists, Return = default button (Add),
  but inside a table Return moves the selection — click OK with the pointer.

## Device set (2026-12-30)

`streamhost/stations/rhapsody/qemu-streamhost.sh` is the list; this says why.

| Part | What | Why this |
|---|---|---|
| QEMU | `/opt/qemu-museum-15`, KVM, `kernel-irqchip=split`, `pentium2` | see "KVM and disk DMA" |
| Processors | 1 | DR2's kernel is built for one. A second is never started |
| Memory | 160 MB | the most with which the kernel still maps the framebuffer of 1600x1200 in 32 bits (7.3 MB). It does not boot above 192 MB |
| Display | `-vga none -device VGA,vgamem_mb=8`, 1600x1200x32 | our own driver `BochsFB` (`streamhost/guest-agents/rhapsody/bochsfb`). DR2 has no driver that reaches this on a card QEMU has |
| Sound | `sb16,reset-irq=off` | Apple's SoundBlaster16 driver; see "Sound" |
| Disks | 2 GB IDE (system), 2 x 9 GB SCSI `Media` and `Projects`, 1 GB Jaz `Movies` | `lsi53c810`, driven by Apple's own Symbios driver |
| Network, pointer, COM1 | tulip on the retronet, PS/2 with `kh-ramabs`, root shell | as before |

What the period had and what is ours: DR2 brings its own drivers for the Sound Blaster 16, the Symbios 53C8xx SCSI chips and
the Matrox Millennium, so a developer's PC of 1998 could have had such parts. The display driver here is the museum's. So is
the choice of the TDZ 2000 for the hall: the machine is emulated as an ordinary PC, and we know of no TDZ 2000 that ran
Rhapsody.

### Disks

- The golden lies in all four images (`SH_GOLDEN_DISKS`), and they belong together.
- `Media` and `Projects` are **not** in `/etc/fstab`: the check at boot reads that file before the SCSI bus is ready and
  stops in single-user mode. `/etc/startup/2650_Disks` checks and mounts them.
- The Workspace mounts the Jaz itself, as `/Movies`, and draws it as a removable disk. A halt leaves it marked as in use;
  `2650_Disks` checks it too, or the Workspace asks to repair it.
- The QEMU drive is called `jaz` because the lamp of the Jaz box in the hall follows a removable drive of that name
  (`streamhost/streamhost/src/lamps.rs`).

### Sound

QEMU's `sb16` raises an extra interrupt when the DSP is reset after auto-init DMA. Apple's driver counts it as a finished
block and clears the one being played, so every sound but the first had holes. `reset-irq=off` (QEMU 15) leaves the
interrupt out. Nine sounds in a row, also after `loadvm` and in a new process, had the level of the source file.

The audiodev carries `nsamples=960,timer-period=2500`, as in [FreeDOS](freedos.md) and the [G4 Cube](g4cube.md). With the
D-Bus defaults QEMU takes at most 10 ms of sound per tick and sets the next tick 10 ms after the last one ran, so every
late tick is lost sound. HiveCut's film, seconds of sound per second in a clone: default 0.81, tick of 2.5 ms 0.99, with
960 samples too 1.00. In a visitor's Chrome, 40 s of it: 240 holes and 14.5 % silence before, 2 holes and 0.1 % after.
A program that keeps time by the sound card, as HiveCut does, ran as much too slow.

### Background picture

The login window sets it from a hidden setting of Apple's, `DeskTopImage`, a 1600x1200 TIFF:

```sh
defaults write NSGlobalDomain DeskTopImage /Local/Library/Backgrounds/Rhapsody.tiff   # as guest and as root
```

A window of one's own behind everything hides the icons, because the Viewer draws them into its own desktop window. The icon
places are in `Default.WSShelf` of `Viewer.app` (the first one is beside it as `.orig`; ours is `streamhost/guest-agents/rhapsody/desktop/Default.WSShelf`).

The login opens the guest folder as icons. A double click in the second row of that window opens the icon after the one
clicked: HiveWrite.app turned into a second Library, every time. The start state therefore has that window shut (`bake.sh view`);
the guest icon on the desktop opens a list, which is right.

Rhapsody has two places for programs: `/Local/Applications`, which is Programs on the desktop, and the Apple menu, a property list of
AppKit's (`English.lproj/NSAppleMenu-i386.plist`). `desktop/applemenu.pl` adds HiveCut, HivePaint and HiveWrite to the menu, and
keeps the first list as `.orig`.

## Commands in the guest

`labctl exec rhapsody '<cmd>'` (`exec_kind serial_sh`): init keeps `kh-serial`, a root shell, on COM1. Only root on labhost
opens the other end. 50 calls took 2.2 s; 260 KB of output 12.6 s. A hanging command is ended with Control-C; one that
ignores it holds the line until it ends. In the visitor's session: `gopen <app or file>`, `inlogin <cmd>`, `gkill <app>`.
Sources: `streamhost/guest-agents/rhapsody/`. The guest's `sh` garbles a here-document of a few kilobytes without a word, so send
a file in short `echo`s of hex and compare `cksum`.

### Compiling

The developer tools are on the disk: ProjectBuilder, InterfaceBuilder and FileMerge in `/System/Developer/Applications`, `cc`, `/bin/make`
and `/bin/gnumake`, and the headers of all frameworks.

## Programs

From the NeXT and Rhapsody archives, each opened on the machine: Create, OmniImage, OmniPDF, OmniWeb, PixelNhance, Resound,
TIFFany3, ToyViewer, RhapsoDoom, Risk, Hextris, SokoSave, Balling, Mesa3, GIFfun, Fiend, Nailer, AppleMenuOptions,
SystemProfiler. ToyAlbum crashes and CuttingRoom opens no window; both are gone again.

**HiveCut** is ours: a video editor with several tracks (`streamhost/guest-agents/rhapsody/hivecut`). Its films are on the
Jaz, which it finds as `/Local/Movies`. Its source is a ProjectBuilder project that a visitor can change, build and run:
`sh tools/install.sh` in the guest puts it in `/Local/Users/guest/HiveCut`. The demo project is the museum's 83 s
trailer in its parts, with seven tracks. With the window as large as the screen it drew 1566 of 1570 frames with unbroken sound; "Make Movie" of the first, 42 s demo took about 70 s. Apple's QuickTimePlayer keeps time as well.

**HivePaint** and **HiveWrite** are ours too (`streamhost/guest-agents/rhapsody/hiveoffice`): a paint program in the manner of
Microsoft Paint, and a word processor with pages, styles, pictures and WordArt. Both print to `hpm477`. `tools/pack.sh` on the host
makes `hiveoffice-src.tar.gz`; `sh hiveoffice/install.sh` in the guest compiles both, puts them in `/Local/Applications` and in
guest's home, and leaves their ProjectBuilder projects in `/Local/Users/guest/HivePaint` and `HiveWrite`.

- HiveWrite saves RTFD, which TextEdit opens. A WordArt is an EPS file in it; its text and settings are in the comment
  `%%HiveWordArt:`, so a double-click can change it again. On paper it is outlines, not pixels.
- DR2 cannot draw a letter's outline (`appendBezierPathWithGlyph:` ends in a DPS error), so `outline.c` reads the Type 1 and
  TrueType files itself. AppKit writes no BMP, and turns a new page into a new line in RTF; HiveWrite writes `\page` itself.
- `addTextContainer:` fails in DR2 when a part of the text has no page yet ("index beyond array bounds"), and in the middle of
  a layout it leaves the program in an endless loop. HiveWrite therefore adds pages itself after a change (`paginate`).
- The program that a double click opens for a kind of file is `DefaultApp.<ending>` in the domain `Viewer`, a program's name:
  `defaults write Viewer DefaultApp.rtfd HiveWrite` as guest (`golden/in.sh`). It counts at once.
- A view that is printed must be in a window, or printing ends with "Error while printing!".

HiveCut, HivePaint and HiveWrite are also in a repository of their own under MIT, https://github.com/Wnt/hive-apps, in its folder
`rhapsody/`. The station is made from the copy here, so take a change to both.

**QuickTimePlayer's full screen** (`streamhost/guest-agents/rhapsody/moviekeys`): Apple's own never changes the display's mode.
It opens a window over the screen and paints past the window server, stretched to 4:3; the square that stayed was the menu under
the pointer, which the window server put back. Esc and the space bar did nothing, and the last picture stayed, so the machine
looked dead (2026-12-30); Command-1, which is Alt+1 on a visitor's keyboard, was the way out. `MovieKeys.dylib` keeps the
film's shape on black, makes Esc and the space bar work and goes back to the window at the end. The player loads it by one more
load command (`addlib.pl`; Apple's program is beside it as `.apple`). Its Mach-O header must keep the "prebound" flag, or the
program dies in `_start`. DR2 does not load bundles from `InputManagers`; two programs were tried.

QuickTime's own stretch is slow at any size but 1x and 2x: 3 to 6 pictures a second at 3.3x, and the sound got only 62-80 % of
the time it needed. Now QuickTime draws at the film's own size into memory, and `stretch()` in the library puts that on the
screen (`NSFramebuffer` of `Interceptor.framework` has the address; QuickTime's own main device says 0). In a clone: about 23 new
pictures a second, sound at 100 %.

**The clock is repaired** (`streamhost/guest-agents/rhapsody/clockfix.pl`, run as root in the guest, needs a boot). DR2's kernel
adds the timer chip's count to its count of ticks. When the chip starts again, there is a moment before the interrupt; the first
reading in it is right, the second is 10 ms too early. In a virtual machine that moment is long enough: 1111 steps back in 40 s
for a program that only reads the time. QuickTime takes a negative step for a very long one, so a film **jumped to its end or
stood still**, in the window too. After: none in 433 000 readings. The script checks Apple's kernel and refuses any other file.

## Networking

On the retronet web plane since 2026-08-23: bridged `tulip` NIC on `vmbr-rn`
via the persistent tap `rhaprn0`, **static** `10.99.0.22/24` (DR2 has no DHCP
client), DNS `10.99.0.2`, **no default route**, contained by the fail-closed
`RHAPRN-IN` chain. The address lives in `/etc/iftab`, the resolver in NetInfo
`/locations/resolver`, the absent route in `/etc/hostconfig`. As-built, traps
and the measurements:
[`../lab/retronet/WEB-STATION-rhapsody.md`](../lab/retronet/WEB-STATION-rhapsody.md).

## Web browser

DR2 ships **no** web browser — `/Local/Applications` is empty and
`/System/Applications` holds only Clock, Grab, HelpViewer, MailViewer,
Preferences, PrintManager, Preview and TextEdit. The registry's
`periodBrowser: "OmniWeb 3"` was aspiration until **OmniWeb 3.0 final** (Omni
Group, July 1999, fat i486+ppc, frameworks and licence bundled inside the app)
was installed into `/Local/Applications`, with a real bundle copy in the `guest`
home so the open home window carries a one-double-click icon. It browses the
corpus through the gateway's **`:80` origin door with no proxy** — OmniWeb sends
a `Host:` header, unlike os2warp's WebExplorer. Installed and verified by
`scripts/dev/rhapsody-install-browser.sh`; provenance, the raw-second-IDE-disk
delivery path and the desktop traps (a symlinked `.app` launches as "damaged";
autolaunched apps start hidden; the Dock is not scriptable):
[`../lab/retronet/WEB-BROWSER-rhapsody.md`](../lab/retronet/WEB-BROWSER-rhapsody.md).

## The pointer is an absolute write, not a loop and not a device

Rhapsody DR2 keeps **its own** pointer coordinate in guest RAM, as a
`Point{int16 x, int16 y}` at guest-physical **`0x0081f1ac`**. So the browser's
absolute pixel is not dead-reckoned and not converged on — it is **written
there**, and published with one small relative event.

`-device kh-ramabs` (`streamhost/qemu-patches/0007-kh-ramabs-guest-ram-absolute-pointer.patch`)
serves the station's `ptr.sock`; the daemon's `ramabs` backend is the wire to it.
Per `MOVEA x y`:

1. pre-compensate for the publish nudge and write the coordinate;
2. inject **one 2-unit relative PS/2 event** — a write alone repaints nothing,
   because the window server redraws the cursor on an *event*;
3. **read the coordinate back**, and re-issue the whole absolute write if the
   publish did not land.

**There is no hotspot in this path.** The hotspot is real and per-glyph — `(1,1)`
for the arrow, `(3,3)` for the Bookmarks-window glyph, `(6,1)` over the OmniWeb
page — but it belongs to the *drawn sprite*, and nothing here needs to know it.
That is the whole reason this route was chosen over a hardware-cursor closed
loop: measuring the hotspot is the hardest part of every closed-loop station, and
a guessed one behaves as a magnet rather than a small error.

**Step 3 is not optional.** DR2's PS/2 driver scales by ~0.478 px/unit through a
fractional accumulator, so a 2-unit nudge is 1 px on 38 of 40 measured trials and
**0 px on the other 2**. The read-back catches those. It is a re-issued absolute
write, not a loop step: no gain, and each attempt is complete in itself.

**The two PS/2 drivers are repaired** (`streamhost/guest-agents/rhapsody/ps2fix.pl`, run as root in the
guest). Apple's drivers have two faults that put the mouse driver out of step with its 3-byte packets. It then
reads the wrong byte as the flags: **a held button looks released**, nudges land 10 to 28 px off, clicks miss.

- `PS2Mouse` begins a new packet when more than 250 ms went by since the last byte. DR2's clock could step back by
  one 10 ms tick between two bytes, and the unsigned compare takes that for a very long time. One jump is now signed.
  `clockfix.pl` has since taken away the steps themselves (see QuickTimePlayer above).
- `PS2Keyboard` asks "is there a byte from the keyboard?" by bit 0 of port 0x64 alone, which a byte of the mouse
  sets too. When a key and a mouse byte came together, its thread waited for a byte with interrupts held off and took
  the next one of the mouse. The check and the interrupt handler now want bit 5 (the mouse's) clear.

Before: 0 to 4 lost holds in 45 s of dragging, with or without typing (about ten with QEMU tracing on). After: none in 5 minutes at 60 and 120 Hz
with typing and with host stalls up to 60 ms, none while HiveCut played, and 250 of 250 quick clicks landed.
The script checks Apple's bytes and refuses any other file. The drivers load at a **cold boot**. A golden made from a
restored one keeps the old code in memory: write the same bytes there too, with the guest stopped, before `savevm`
(keyboard driver at `0x272297` and `0x2725bd`; mouse driver at `0x42ecc9d` in the golden of 2026-12-30, or search
for the script's bytes).

**`ps2-resync=on` stays as a safety net.** A nudge that is lost or lands on one axis only leaves the pointer within
1 px of the written or the wanted place, so a landing further off means that the driver is out of step. `kh-ramabs`
then sends one filler byte `0x00` and repeats the write. With the repaired drivers `STAT` shows `fillers=0`; any
other number means that something new makes the driver lose its place.

**The address is bound to the golden, and the device fails closed.**
`0x0081f1ac` is not architectural — it is fixed only because `loadvm golden`
restores RAM verbatim, so it is valid for the life of *that* checkpoint.
`kh-ramabs` therefore verifies it at connect (the value must be a plausible
on-screen point, and a probe publish must land) and **refuses every write** if it
cannot, so a stale address degrades the station to its relative path instead of
corrupting guest memory. `STAT` reports `pos=unknown` in that state.
**A new golden means a new search for the address**:
`python3 ptraddr.py <station dir>` (`streamhost/guest-agents/rhapsody/`) moves the mouse to five places, reads the arrow
from the picture and searches the RAM, in half a minute. Of the addresses it prints, the lowest is the input; the others
are copies. Three cold boots of the present device set gave the same one. Background:
[`../lab/RHAPSODY-ABSOLUTE-POINTER.md`](../lab/RHAPSODY-ABSOLUTE-POINTER.md).

**No golden recapture was needed.** `kh-ramabs` registers no
`VMStateDescription` and models no hardware, so it adds no section to the
migration stream; the device set and `deviceSetId` are unchanged. Demonstrated,
not argued: the sandbox clone restored `loadvm golden` with the device present,
and the device's connect-time probe then logged `address 0x50fdac VERIFIED
(probe landed at 122,0)` — `122,0` being the golden's own baked pointer position.

**The first `MOVEA` of a connection is refused**, by design: it arrives while
the connect-time probe is still in flight, and an unverified address is never
written. `ERR` is a liveness ack on this wire, so nothing stalls, and the next
target lands. `STAT` shows it as `refused=1`.

**Install order is binding**: QEMU binary before the launcher (`-device
kh-ramabs` is an unknown device on an older binary and QEMU refuses to start),
streamhost binary before the env fixture. **Rollback is two lines**: drop the
`-device kh-ramabs` line and set `SH_INPUT_BACKEND=dbus-rel` with
`SH_CURSOR_SCALE=2.09`.

**Why not a native absolute device**, since this is NeXT lineage: the `nextstep`
station won with a real SummaGraphics tablet on the **NeXT's own SCC serial
port**, which is m68k-hardware specific. DR2 for Intel has no USB stack (so
`usb-tablet` binds nothing), no VMware tools (so `vmmouse` is out), and
Configure.app offers only PS/2 / bus / serial mice. There is no absolute device
on this machine to find — do not re-run that search.

**Proof (rule 9)**, on a sandbox clone, run twice — once through QEMU's gdbstub
while establishing feasibility, and again with every target commanded over the
`ramabs/1` socket into the real `-device kh-ramabs`. The two runs are identical
to the pixel. Three observers at every target
(commanded / the guest's own coordinate / `cursor-locate.py` on a QMP
screendump): six targets — both screen edges, two window frames, the OmniWeb page
and the desktop — all `err=+0,+0` at `--tol 1`; the true corner `(1023,767)`
exact on the sensor (the sprite is clipped there, so no exact glyph match is
possible); and a click at a commanded pixel that raised a buried window and
switched the active application, 265 062 pixels repainted.


## The walk-in clone ran this guest with the i8259 fix OFF

**The bug: "on Rhapsody the mouse cursor is not moving" on the landing page.**
Root-caused 2026-09-15. The live station was never affected; only the walk-in
CLONES were, and the cause is one missing environment variable.

This station's launcher opts into its own QEMU patch with a shell `export`:

```sh
export KH_I8259_LENIENT_CASCADE=1
```

The walk-in broker **reads** a station launcher and rewrites its argv — it never
executes it (`scripts/serve/walkin/README.md`). It carried the argv and dropped
the exports, so every clone ran `/opt/qemu-rhapsody` — the right binary, pinned
by `registry/walkin/rhapsody.json` — **with the patch switched off**, which is
the one configuration this guest cannot survive.

What that does, and why it looks like a pointer bug:

1. The i8259 spurious-cascade race fires (frequent under QEMU, see "Root cause"
   above) and leaves the master PIC with **ISR2 permanently in service**.
2. From that moment **no slave-PIC interrupt can ever be delivered**. The doc
   above tells this story about IDE (IRQ14/15). **The PS/2 mouse is IRQ12 — also
   on the slave.**
3. The guest keeps running: the timer is IRQ0 on the MASTER, so the desktop and
   the OmniWeb ticker animate normally and the machine looks alive.
4. `kh-ramabs` keeps working too, because a guest-RAM write needs no interrupt —
   so the commanded coordinate at `0x0081f1ac` tracks the visitor's mouse
   exactly. But the publish nudge is a PS/2 event the guest can no longer take,
   so the window server never repaints, the device gives up after 6 tries, and
   **the only visible symptom on a static 1998 desktop is a frozen cursor.**

Measured, on a clone and then reproduced causally on a sandbox rig that differed
in nothing else:

```
pic0: irr=04 isr=04      <- master, ISR2 stuck in service
pic1: irr=90 isr=00      <- slave: IRQ15 and IRQ12 pending, undeliverable
kh-ramabs: gave up publishing 227,272 after 6 tries (guest holds 226,271)
```

`guest holds` is always the target plus the nudge — i.e. the write landed and the
guest applied nothing. WITH the variable the same rig ran hundreds of moves with
**zero** give-ups; the live station has logged zero since it was built.

**Fix:** `launcher.py` now captures a launcher's `export`ed variables and
`clone.py` passes them to the clone's unit with `--setenv`. Note `systemd-run`
starts a unit from a CLEAN environment, so an export reaches a clone only if it
is named there — and a missing one is silent, because the emulator just behaves
as though nobody had opted in. All three walk-in stations were also missing
`SH_DBUS_UPDATE_MS=4` this way; 64 station launchers export something.

**The general lesson, which is not about rhapsody:** a clone that is built from a
launcher's ARGV alone runs the station's binary with the station's CONFIGURATION
missing. Anything a launcher says in its environment — an opt-in, a tuning knob,
a workaround for a guest that cannot boot without it — is part of the machine,
and a derivation that keeps only the command line is not running the same
machine. It fails silently and it fails as a symptom in a different subsystem.

Two clone behaviours that are **not** faults, and were both chased first:

* **Four `ERR unverified-address` in the first lines of every clone's
  `streamhost.log`.** A pool member is `-loadvm golden -S` and stays PAUSED
  until claimed, while its daemon connects to the control object immediately —
  and the control object will not verify against a stopped guest by design.
  Those four refusals are the daemon's connect-time reset batch. Verification
  completes about 0.2 s after the claim resumes the guest (measured at 0.20 s
  even after the member had sat paused for 240 s).
* **`[input-router] ramabs accepted=0` on an idle pool member** means nobody has
  driven it. That counter is what separates "the browser never sent the records"
  from "the device refused them" — see
  [`../lab/INPUT-DEBUGGING.md`](../lab/INPUT-DEBUGGING.md) §"Is this the live
  station, or a walk-in clone?".


## Printing to hpm477

`rhapsody` prints to the retronet printer `hpm477` (10.99.0.50, see
[`hpm477.md`](hpm477.md)) through its own BSD `lpd` and the printer's LPD (port
515, queue `raw`). Display PostScript means every Print panel already makes
PostScript: no filter, no driver, only HP's own `HP_DeskJet_1200C%PS.ppd` from
`/System/Library/Printers/PPDs/HP`, which `ty` names. As root over the serial
line, then baked into the golden (2026-12-24):

```sh
niutil -create . /machines/hpm477
niutil -createprop . /machines/hpm477 ip_address 10.99.0.50
P=/printers/hpm477
niutil -create . $P
niutil -createprop . $P lp
niutil -createprop . $P rm hpm477
niutil -createprop . $P rp raw
niutil -createprop . $P sd /private/var/spool/lpd/hpm477
niutil -createprop . $P lf /var/log/lpr.log
niutil -createprop . $P mx 0
niutil -createprop . $P ty "HP DeskJet 1200C/PS"
niutil -createprop . $P note "HP Color LaserJet M477"
niutil -createprop . $P nxformat 3.0
niutil -createprop . $P sh
mkdir /private/var/spool/lpd/hpm477
chown nobody.daemon /private/var/spool/lpd/hpm477
chmod 770 /private/var/spool/lpd/hpm477
su guest -c "defaults write NSGlobalDomain NSPrinter hpm477"
su guest -c "defaults write NSGlobalDomain NSPrinterHost hpm477"
```

- **The default printer is `NSPrinter` and `NSPrinterHost`** in the user's global
  domain, not NeXTSTEP's `Printer`/`PrinterHost`. Without them the Print panel
  says "(No printer chosen)" and the visitor has to click the printer in its
  list. Programs already running (OmniWeb in the golden) see them at once.
- **Banner page:** as on `nextstep`, every job is followed by the printer's own
  `User:/Host:/Class:/Job:` sheet.
- **Proof, 2026-12-24:** OmniWeb's Alt-P, Return on the live station put the
  Apple page of 8 May 1998 in the printer's bin in colour in 19 s.
- **The walk-in seed has no printer**: a walk-in clone is on `vmbr-wi`, from
  which the printer cannot be reached. The seed is the same cold boot as the
  station's golden with the printer's NetInfo entries and defaults removed, so
  the pointer address is the same. Launcher and seed must change together.

## Golden, input, and rollback

- `golden` is from a cold boot on 2026-12-30 at 16:35 with the launcher's own device set: only the desktop, no window
  open, with the icons of HiveWrite, HivePaint and HiveCut at the bottom right. The station's and the walk-in seed are of the same boot, seconds apart: the
  seed was saved before the printer was added. Seeds: `/data/vms/walkin/seeds/rhapsody/`.
- Pointer: absolute, see above. `SH_INPUT_BACKEND=ramabs`.
- Credentials reference only (never values): `guest/rhapsody`
- **Rollback**: `.pre-20261230h` is the state of 16:21, whose HiveWrite has no lists and no Find and Replace.
  `.pre-20261230g` is the state of 16:15, whose HiveWrite hangs when the text runs over to a new page.
  `.pre-20261230f` is the state of 13:57, with ProjectBuilder and HiveCut open and without the three in the Apple menu.
  `.pre-20261230e` (station directory and seeds) is the state of 13:36, without those two icons and with the
  folder window open. `.pre-20261230d` (station directory and seeds) is the state of 05:11, without HivePaint and HiveWrite.
  The files with the ending `.pre-20261230b` in the station directory (four disks, launcher, `station.env`) and
  `/data/vms/walkin/seeds/rhapsody.pre-20261230b/` are the first 1600x1200 machine
  (`rhapsody.pre-20261230c/` is a seed of 03:42, before the films' sound and the clock were repaired). `.pre-tdz-20261230` is the 64 MB machine:
  one disk, launcher and `station.env`. Files of one ending go together.

### A new golden

`streamhost/guest-agents/rhapsody/golden/bake.sh` does the work on labhost, as root, in `/data/vms/sandbox/rhapsody-golden`: about
six minutes without the checks. `src/` there holds the four disks after a clean halt, `pay/` what goes in.

1. Put the new parts in `pay/`: `hivecut-src.tar.gz` (`tar` of the `hivecut` directory), `hivecut-films.tar.gz` if films changed,
   `hiveoffice-src.tar.gz`, `moviekeys/`, `ps2fix.pl`, `clockfix.pl`. A part that is not there stays as it is on the disk.
2. `bake.sh install`: cold boot of a copy of `src/`, `in.sh` as root in the guest, tidy up, halt. The copy becomes `src/`.
3. `bake.sh boot`: cold boot with the launcher's device set. It prints the pointer's address; the lowest must be the launcher's.
4. `bake.sh view`: shuts the folder window and writes `view.png`: only the desktop. Look at it.
5. `bake.sh save`: golden, seed, printer, golden again.
6. `bake.sh try`, then `bake.sh hmp try cont`: a copy to check. What was checked on 2026-12-30: HiveCut plays with sound through
   a daemon of its own, full screen in QuickTimePlayer with Esc, a changed colour built and launched from ProjectBuilder, a
   window held for 45 s while keys are typed, 250 clicks, HiveCut from its icon, and the seed in a walk-in cell of its own.
7. `bake.sh swap <name>`, only when `kh-viewers rhapsody` says `free`, and `bake.sh seed <name>`. Then restart the walk-in clones
   (`systemctl restart kh-gallery-ops`, when none of them has a visitor).

The network of a clone is `-netdev hubport`: `-netdev user` puts a `slirp` section into the saved state, and the station then
refuses it ("Unknown section or instance 'slirp'"). The MAC must be the real one of `registry/local.env`; the launcher reads it.
