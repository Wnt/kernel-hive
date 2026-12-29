# rhapsody guest — Rhapsody 5.1 Developer Release 2 for Intel

Status: **INSTALLED, golden baked, running as `streamhost@rhapsody`,
dark-launched** (`/os/rhapsody` resolves through a darklaunch overlay;
`listing.state=hidden` until the operator eyeballs desktop, pointer and
keyboard). Installed on camera 2026-08-18. The one real blocker — a guest PIC
race that QEMU makes frequent — is diagnosed and fixed with a station-specific
QEMU build (below).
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

## Build and device set

- Builder: `scripts/build-guests/tiles/rhapsody.sh` (TODO — recipe from the rig)
- Canonical output: `rhapsody-golden.qcow2` + internal `golden` snapshot
- QEMU: `/opt/qemu-museum-14/bin/qemu-system-i386`, `pc-i440fx-11.0`, KVM with
  `kernel-irqchip=split`, `pentium2`, 64 MB, `-vga cirrus`
  (GD5446, 800x600x16), IDE disk 2 GB, `-device tulip` on the retronet tap
  `rhaprn0` (was `-device i82557b` user-net), PS/2 mouse, COM1 to
  `serial.log`, `-display dbus,p2p=on`.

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
`Point{int16 x, int16 y}` at guest-physical **`0x00515dac`**. So the browser's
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

**`ps2-resync=on` keeps the driver in step.** DR2's PS/2 driver can miss a byte of
a 3-byte mouse packet when the guest is busy (typing, or a host stall is enough).
It then reads the flag byte as motion: every nudge lands 10 to 28 px off and
clicks miss. Only 200 to 400 ms without a single byte bring it back, and a moving
hand never leaves that silence: on `/opt/qemu-museum-12`, which publishes while
the hand moves, 51 of 64 button edges landed under load, and no `settle-ms` cured
it. A nudge that is lost or lands on one axis only leaves the pointer within 1 px
of the written or the wanted place, so a landing further off means that the driver
is out of step. `kh-ramabs` then sends one filler byte `0x00` and repeats the
write. One or two fillers bring the driver back: 104 of 104 edges landed in 75 s
under load, with about one filler in 80 landings.

**The address is bound to the golden, and the device fails closed.**
`0x00515dac` is not architectural — it is fixed only because `loadvm golden`
restores RAM verbatim, so it is valid for the life of *that* checkpoint.
`kh-ramabs` therefore verifies it at connect (the value must be a plausible
on-screen point, and a probe publish must land) and **refuses every write** if it
cannot, so a stale address degrades the station to its relative path instead of
corrupting guest memory. `STAT` reports `pos=unknown` in that state.
**Re-baking the golden means re-deriving the address** — four RAM dumps at
four framebuffer-verified positions and a search for the address whose
`value − observed` bias is constant; about an hour, written up in
[`../lab/RHAPSODY-ABSOLUTE-POINTER.md`](../lab/RHAPSODY-ABSOLUTE-POINTER.md).
A second, derived copy at `0x0106a020` tracks the coordinate but is **not** an
input; writing it alone does nothing.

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
   so the commanded coordinate at `0x00515dac` tracks the visitor's mouse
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

## The glyph bank no longer matches this golden

`tests/cursor-banks/rhapsody.json` was learned against the golden baked
2026-08-23, and the pointer write-up says in terms that a re-bake invalidates
it. A `checkpoint-guard recapture` landed on **2026-09-14**, and the bank now
resolves nothing: `cursor-locate.py find` returns `NOTFOUND` at all four
commanded targets on the current golden, where the 2026-08-30 proof matched the
arrow at six widely separated ones including both screen edges.

**A `NOTFOUND` from this bank is therefore no longer evidence** — it is a
question about the templates, which is exactly the trap
[`../lab/RHAPSODY-ABSOLUTE-POINTER.md`](../lab/RHAPSODY-ABSOLUTE-POINTER.md)
§"The glyph bank" warns about. Re-learn it before using it as this station's
oracle again. Until then prove motion with a frame diff instead: the
changed-pixel bounding box brackets the commanded target.

## Printing to hpm477

`rhapsody` prints to the retronet printer `hpm477` (10.99.0.50, see
[`hpm477.md`](hpm477.md)) through its own BSD `lpd` and the printer's LPD (port
515, queue `raw`). Display PostScript means every Print panel already makes
PostScript: no filter, no driver, only HP's own `HP_DeskJet_1200C%PS.ppd` from
`/System/Library/Printers/PPDs/HP`, which `ty` names. As root over the serial
getty, then baked into the golden (2026-12-24):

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

- `golden` baked 2026-12-29 from a cold boot under KVM (printer kept, OmniWeb on the
  Apple page); the TCG one is `rhapsody-golden.qcow2.pre-kvm-20261229` beside it and
  needs the launcher `qemu-streamhost.sh.pre-kvm-20261229`. First baked 2026-08-18 on the station itself
  (`/data/vms/streamhost/stations/rhapsody/rhapsody-golden.qcow2`, internal
  snapshot, 52.5 MiB vmstate) from a cold boot on the production launcher's
  device set: the desktop after autologin, nothing curated. `loadvm golden -S`
  restores the identical frame; `SH_RESET_MODE=loadvm`, `SH_IDLE_PAUSE_SECS=60`.
- Pointer: **truly absolute**, by writing the guest's own coordinate — see
  "The pointer is an absolute write" above. `SH_INPUT_BACKEND=ramabs`.
- Credentials reference only (never values): `guest/rhapsody`
- Rollback: `systemctl stop streamhost@rhapsody`; the station's single disk is
  the whole state — replace it with the pristine copy above (or rebuild with
  `tiles/rhapsody.sh`) and re-bake. Withdraw the dark launch with
  `darklaunch-station.py withdraw rhapsody`.

## labctl exec, resolution, absolute pointer (2026-08-18)

- **Resolution 1024×768** (up from 800×600). Set in Configure.app → Display →
  Cirrus GD5446 → 1024×768 RGB:555/16 @60, saved to the driver Instance table;
  Preferences → Monitor "Minutes Until Screen Dims" set to **Never** so the
  exhibit never blanks. Modes up to 1152×864 are offered.
- **labctl exec** over a getty on COM1 (`exec_kind: serial_getty`). DR2 has no
  network exec, so the launcher exposes COM1 as `<dir>/serial.sock` and the
  guest runs a getty on `ttyda`: added the **TTY Port Server** pseudo-driver
  in Configure.app → Other (it provides the `/dev/tty*`/`cu*` nodes the bare
  ISASerialPort driver does not), then `ttyda "/usr/libexec/getty std.9600"
  ... on` in `/etc/ttys`. `scripts/labctl.d/serialexec.py` logs in as `root`
  (password in the gitignored `<dir>/serial-exec.passwd`, never the registry),
  runs one command per session between sentinels, and returns the guest's exit
  code. Verified: `labctl exec rhapsody "uname -sr"` etc., exit codes and
  quoting propagate, five back-to-back calls clean.
- **Absolute pointer**: see "The pointer is an absolute write" above. (The
  abs→rel dead-reckoning bridge this station shipped with — `dbus-rel`,
  `SH_CURSOR_SCALE=2.09`, `SH_REL_MAX_STEP=24` — is now the ROLLBACK path, not
  the shipped one.)

## HiveCut, the video editor

A multi-track editor written for this station, with the museum's trailers as its clips. The source,
the build and the clip format are in
[`streamhost/guest-agents/rhapsody/hivecut/`](../../streamhost/guest-agents/rhapsody/hivecut/README.md).
It is built in the guest with the system's own compiler.

- The program is in `/Local/Applications`, with a copy in the guest account's home folder.
- The clips are on a UFS disk labelled `Movies`, mounted at `/Local/Movies` from `/etc/fstab`. Make
  the label in a clone with `/sbin/disk -l Movies -i /dev/rhd1a`. A second disk without a label
  makes the Workspace ask to initialize it at every login.
- The Workspace starts only programs that carry an `__ICON` segment.

## Open

- Operator eyeball of desktop/pointer feel/keyboard at `/os/rhapsody`, then
  drop `listing` and republish the three runtime documents (coordinated with
  the other dark launches — a republish wipes every overlay).
- Push the QEMU patch (`0006-i8259-lenient-spurious-cascade.patch`, now the
  level-cascade version) to the `Wnt/qemu` `kernel-hive` branch + submodule
  bump; `/opt/qemu-rhapsody` on the box is already built from it.
- After landing, rebuild+deploy the daemon from main
  (`build-deploy.sh --canary rhapsody`) so `current` points at a
  `streamhost-<gitsha>` instead of the hand-built canary.
- Real poster hero (a desktop screenshot) instead of the placeholder card.
- Builder `tiles/rhapsody.sh` has not been run end-to-end.

## Seen once: the window server quit

On 2026-12-23 at 12:11 UTC the window server exited during a mouse test, just
after a drag from the lower left of the desktop to the right edge (`PostScript
error dps_err_write ... loginwindow: Exceeded 20 PostScript errors, exiting`).
The desktop came back 40 seconds later without its windows. On 2026-12-24 about
120 drags through the same input path did not repeat it: the same drag 25 times,
then icons, windows, menus and the right button, to and past every edge. The
cause is unknown. A reset restores the desktop.
