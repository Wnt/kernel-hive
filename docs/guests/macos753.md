# macos753 — Mac OS 7.5.3 (Quadra 800, m68k)

**Status:** LIVE. Built, checkpointed, wired, deployed and streaming; the
station serves on udp/54142 and its reset endpoint restores the checkpoint.
**On the retronet web plane since 2026-08-23** — see
[`../lab/retronet/WEB-STATION-macos753.md`](../lab/retronet/WEB-STATION-macos753.md).

The fleet's **first foreign-architecture QEMU station**. Every other QEMU
station launches `qemu-system-x86_64` or `qemu-system-i386`; the two non-x86
exhibits (`w2kalpha`/`tru64` on es40, `irix` on MAME) reached their architecture
by other means. This one runs `qemu-system-m68k -M q800`.

## Machine

| | |
|---|---|
| Emulator | `qemu-system-m68k` 11.0.2, built from `github.com/Wnt/qemu` @ `kernel-hive` |
| Binary | `/opt/qemu-m68k/bin/qemu-system-m68k` — **not** pve-qemu |
| Machine | `q800` (Macintosh Quadra 800), `-cpu m68040`, 128 MB |
| Acceleration | **TCG only.** There is no KVM path for m68k. |
| Display | `macfb` at **1152x870x8** (the Apple 21-inch mode) |
| Pointer | **Absolute** — `kh-ramabs` writes Mac OS's own low-memory pointer globals (no absolute *device* exists on this machine, and no hardware cursor either) |
| Keyboard | ADB. Command reaches the guest as `meta_l` → ADB `0x37`. |
| Audio | Apple Sound Chip (`asc`) over `-audiodev dbus` |
| Disk | 1900 MB qcow2, single HFS partition, ~29.5 MB used |
| Network | **`dp83932` (SONIC), on the retronet bridge `vmbr-rn` at `10.99.0.23`** (2026-08-23) |
| Printer | **hpm477 by LPR**, the default printer ([Printing to hpm477](#printing-to-hpm477)) |

### Why not pve-qemu

The fleet package builds `x86_64`, `i386`, `arm` and `aarch64` and **no m68k
target at all**. Adding one would mean rebuilding and reinstalling the `.deb`
that every other station runs, for the benefit of one exhibit. So this station
takes the `nt4` route instead — a standalone build under `/opt/` — and the usual
objection does not apply: an upstream binary cannot `loadvm` a checkpoint
carrying pve's `pbs-state` vmstate section, but this station's checkpoint is
baked *and* restored by this binary and never contains that section.

## Media

Both artifacts are preservation-class, staged on labhost, **never committed**.
Recorded in [`ASSETS-MANIFEST.md`](../lab/ASSETS-MANIFEST.md).

| Artifact | Source | sha256 |
|---|---|---|
| `800.ROM` (1 MiB) | archive.org `800_20250604` | `05ad753f…6b09ca` |
| `System753 691-1079-A.iso` (268 MB) | archive.org `Macintosh-68K-PPC-System-7.5.3-Bootable-ISO` (Apple part 691-1079-A) | zip `b65d41bd…9e19dc` |

## Device set, and the two flags that are load-bearing

```
-M q800,audiodev=snd0 -cpu m68040 -m 128
-bios .../800.ROM -g 1152x870x8
-display dbus,p2p=on,audiodev=snd0
-audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16
-drive file=pram-golden.qcow2,format=qcow2,if=mtd
-device scsi-hd,scsi-id=6,drive=hd0
-drive file=macos753-golden.qcow2,format=qcow2,cache=writeback,aio=threads,if=none,id=hd0
```

- **`audiodev=snd0` on `-M` is required.** The Apple Sound Chip is part of the
  machine and QEMU exits with `Initializing audio stream failed` without it.
  This station cannot be made silent by removing the audio device.
- **The PRAM must be qcow2.** As a raw `if=mtd` drive it makes `savevm` refuse
  outright — `Device 'mtd0' is writable but does not support snapshots` — which
  takes the entire checkpoint plane with it. The PRAM is also fixture state, not
  scratch: it carries the boot device (offset 120) and the mouse-tracking
  setting the pointer calibration depends on.

## Checkpoint

`resetMode: loadvm`, snapshot `golden`. Measured on the production device set:

| | |
|---|---|
| `savevm golden` | 0.5 s, 130 MiB vmstate |
| `loadvm golden` | **0.32 s** |
| Restore proof | window opened = 86 357 px differ; after restore **0 px** differ |

**The vmstate is in the PRAM image, not the disk.** QEMU writes it to the first
snapshot-capable drive, and on this machine that is the 256-byte PRAM. The two
qcow2 files are therefore one unit: back up or clone `macos753-golden.qcow2`
alone and you have a `golden` tag with no machine state behind it.

The scene is a quiet Finder desktop: `Macintosh HD` top-right, empty Trash
bottom-right, the printer's icon below the hard disk, no window open, nothing
selected.

**Baked into the checkpoint, and none of it cosmetic:**

- **Mouse tracking = "Very Slow".** The only *non-accelerated* setting Mac OS
  offers. Under any other setting 1:1 pointing is unreachable by construction,
  because the OS is applying a curve.
- **Double-click speed = slowest**, which widens the window a click pair has to
  land in over a video stream.
- **32-bit addressing ON.** It defaults **off**, which caps usable memory at
  8 MB of the 128 installed.
- **Disk cache 32K → 7680K**, which matters more than usual because every
  emulated SCSI transaction is TCG work.

## Networking — MacTCP, and four facts that mislead

The station joined the retronet on 2026-08-23. The bridge as-built is in
[`WEB-STATION-macos753.md`](../lab/retronet/WEB-STATION-macos753.md); these are
the *guest* facts, which are true of Mac OS 7.5.3 on this machine regardless of
what it is plugged into.

- **The NIC is not a choice.** `-M q800 -nic model=help` offers exactly one
  model, `dp8393x` (aka `dp83932`) — the SONIC the real Quadra 800 had on its
  logic board. Mac OS 7.5.3 drives it with **nothing installed**: MacTCP lists
  `Ethernet` beside `LocalTalk` on the first cold boot with the card present.
- **MacTCP 2.0.6 has no DHCP client.** Its "Obtain Address" choices are
  **Manually**, **Server** (BOOTP/RARP — the 1993 mechanism) and **Dynamically**.
  There is no DHCP anywhere in it, so this guest is addressed statically. MacTCP
  stores its settings in the **`MacTCP Prep`** file in the System Folder — on the
  **disk**, not in PRAM — so they survive a cold boot and are bakeable, and every
  change demands a guest restart (MacTCP says so itself in an alert).
- **MacTCP is dormant until an application opens it.** With no TCP/IP app
  running the stack is inactive and the guest emits nothing at all — not even an
  ARP reply, so it does not answer ping. **Silence on the wire is the resting
  state**, never evidence of a broken NIC.
- **MacTCP does not survive a force-quit** of an application holding it open: the
  next app to start hangs forever on its first name lookup with nothing on the
  wire. Only a guest restart clears it.

### Two checkpoint settings that are NOT on the disk

Cold-booting this guest (which a device-set change forces) revealed that two of
the settings the checkpoint records lived only in the **checkpoint's RAM state**
and were never written to disk or PRAM. A cold boot brings back the defaults:

- **32-bit addressing OFF**, capping usable RAM at 8 MB of the 128 installed;
- **disk cache back to 32K**, not the 7680K the fixture records.

Both are in the **Memory** control panel and both need a restart. Any future cold
re-bake of this station must re-apply them, or the guest comes up with 5.9 MB
free and most period software will not launch at all.

### Browsers

**Netscape Navigator 3.04 (68K)** is installed (`Macintosh HD:Netscape
Navigator™ Folder:`) and renders the museum corpus. Two things it needs, both
learned the hard way:

- **Raise its memory partition** — Get Info → Preferred size **24000K**. At the
  9000K default it dies at launch with a **type 16** (floating-point) or
  **type 1** (bus) error, which is classic-Mac heap exhaustion, not an FPU fault.
- Even at 24000K it is **intermittently unstable** on this emulated 68040 —
  some launches hang spinning with a blank window. It is the best renderer
  available for this guest and it does work, but it is not reliable.

**MacWeb 2.0** is also installed and is far lighter, but it sends **no `Host:`
header**, so it cannot use the retronet's `:80` origin at all (the origin answers
`400`). It is set to the `:3128` forward proxy (Édition → Préférences →
Coupe-feu, http `10.99.0.2` port `3128`; in the golden since 2026-12-23) and
browses from there. The copy sourced is the French build. Its start page,
`galaxy.einet.net`, is not in the corpus, so it opens on the museum's "Not in the
Museum's Internet" page with the search box; the "URL de base" field could not be
edited.

**Rare crashes, cause unknown (2026-12-23):** in about 60 resets, one came up
with an empty system-bomb dialog, and one Netscape launch after MacWeb ended with
"error of type 16"; a second reset cleared both. Once the reset of a guest that
had been idle-paused for 7 minutes ended QEMU itself (`qemu: fatal: DOUBLE MMU
FAULT` in `qemu.log`): the station then shows nothing until
`systemctl restart streamhost@macos753`. The bomb also followed a long idle pause
(34 minutes); 3-minute pauses never reproduced it.

### Getting files into this guest

It has no shell, no telnet, no serial console — and, before the NIC, no network.
Files go in **offline** with `hfsutils` against a raw copy of the disk:
`qemu-img convert` to raw → `hmount` → `hcopy -b` (BinHex `.hqx`) or `hcopy -m`
(MacBinary `.bin`) → `humount` → convert back to qcow2. **The resource fork is
the whole point** — a classic Mac application *is* its resource fork, so a plain
`.zip` of one is useless. The proof it worked is the file appearing in the Finder
with its real icon.

## Printing to hpm477

File > Print in Note Pad or Netscape goes to the museum's printer
([`hpm477.md`](hpm477.md), 10.99.0.50) with nothing to choose first: the desktop
printer **HP Color LaserJet MFP M477fdw** is the default, and its icon is on the
desktop. The page is in the output bin about 25 s later.

| | |
|---|---|
| Driver | Apple **LaserWriter 8.5.1** (October 1997), Easy Install over the 8.3.4 that System 7.5.3 brings. It adds ColorSync, Desktop Printer Extension/Spooler and PrintingLib; Desktop Printer Utility is in `Apple Extras:Apple LaserWriter Software`. |
| Transport | **LPR** to `10.99.0.50:515`, queue `raw`, over **MacTCP 2.0.6**. Open Transport is not needed: PrintingLib has a MacTCP sender and uses it when the system has no Open Transport. |
| PPD | our own [`hpm477.ppd`](../../scripts/build-guests/tiles/macos753-print/hpm477.ppd) (level 3, colour, duplex; Page Setup still opens at US Letter, the driver's own default, and the printer lays it on A4), in `Extensions:Printer Descriptions` as `HP Color LaserJet M477` |
| Sender | the job comes from 10.99.0.23, user `Visitor`, host `Quadra800` (Sharing Setup: owner `Visitor`, Macintosh `Quadra 800`; with those empty the driver sends the literal words `username` and `hostname`) |
| Printing | in the background (Desktop PrintMonitor); the visitor goes on working |

**The one-byte fix, and why it is there.** As shipped, the job never ended: the
page came out, but the queue stayed busy and held the printer's LPD connection.
PrintingLib's MacTCP sender sets `urgentFlag` beside `pushFlag` in every TCPSend
(68K half, `move.b #1,$24(a3)`), so every send carries one TCP urgent byte. The
printer takes that byte out of the stream, as TCP receivers do, and waits for a
data file that stays a byte short. The guest's PrintingLib has that flag set to 0
([`mac_files.py fix`](../../scripts/build-guests/tiles/macos753-print/mac_files.py));
the exchange then runs to its last acknowledgement in about 7 s. **Installing the
LaserWriter software again brings the fault back.**

**Traps.**

- `unar -forks visible` writes AppleDouble `.rsrc` files, not bare resource forks;
  an application packed from one refuses to open with "error of type -50".
- A raw HFS image on `scsi-cd` is not mounted (the guest offers to initialize it).
  Files go in with `hcopy` on the hard disk image instead.
- Cancelled jobs go to the Trash; empty it before a capture.
- A cold boot can fail; boot again. See
  [Aborts and bombs after a reset](#aborts-and-bombs-after-a-reset).
- **For a clone, slirp `guestfwd …-cmd:nc` is wrong for LPR**: `nc` outlives the
  guest's connection and keeps the printer's LPD busy for everybody. Use a tap in a
  network namespace with SNAT to a claimed retronet address, so the guest can keep
  10.99.0.23.

A rebuild does this in the builder's `--print` phase; MacTCP must be configured
for it to print.

## Aborts and bombs after a reset

**Cause (2026-12-23): a `loadvm` into a paused guest.** QEMU 11.0.2 throws away its
translated 68040 code for a `loadvm` only when it stops a *running* guest for it. The
station is paused after 60 s without a visitor, and `reset-tile.sh` sent its `loadvm`
straight into that. The restored RAM then ran under the last visitor's translations:
a bomb without text, a dead desktop, an application that dies at launch, or QEMU's
own aborts (`DOUBLE MMU FAULT`, `insn_opsize: code should not be reached`).

On clones. A round opens the hard disk, restores, and opens it again; "with a
program" opens a program or folder on it as well, before and after the restore:

| | broken after the restore | QEMU aborted, with a program |
|---|---|---|
| `loadvm` while paused | **24 of 25** | **15 of 35** (both messages) |
| `loadvm` while running | 0 of 25 | |
| `reset-tile.sh` on a paused guest, with its `cont` | 0 of 25 | |
| `loadvm` while paused, QEMU with `qemu-patches/0013` and `0014` | 0 of 25 | 0 of 40 |

- `info jit` shows it without a crash: the TB flush count stays the same.
- Fixed in the binary since 2026-12-24: `/opt/qemu-m68k` (this station and `aux`)
  has [`qemu-patches/0013`](../../streamhost/qemu-patches/README.md) and `0014`. The
  one before is `qemu-system-m68k.pre-0013-bak` beside it.
- `reset-tile.sh` sends `cont` before the `loadvm`, as `labctl reset` always did.
- The checkpoint is good; nothing needs recapturing for this.
- **Cold boots are a separate, open matter.** One aborted with `insn_opsize` during the
  printing work. 52 more on clones (20 plain, 13 with the pointer device driven
  throughout, 19 under broadcast traffic) gave no abort, and one hang on a white
  screen under broadcast traffic. The station starts from its checkpoint and never
  cold-boots by itself. `qemu-patches/0014` turns that abort into the 68040's
  illegal instruction exception.

## Pointer — absolute, by writing Mac OS's own globals

This station reaches a true 1:1 absolute pointer with **no absolute device and
no control loop**, and the reasoning is worth following because it is a third
mechanism, not a variant of the other two.

The Quadra 800 has no USB and no tablet, so there is no absolute input device.
Its on-board video has no hardware cursor either — **classic Mac OS composites
the cursor into the framebuffer in software** — so the fleet's other trick, a
closed loop that reads the pointer back out of a display adapter's cursor
registers, has no sensor here. Both known recipes fail.

Neither is needed. Mac OS keeps its pointer state in **low-memory globals** at
fixed documented addresses, identity-mapped to guest-physical RAM on q800 (RAM
starts at 0), so the emulator can read *and write* the guest's own idea of where
the pointer is. `-device kh-ramabs,layout=macpoint16be,publish=crsrnew`
(`streamhost/qemu-patches/0009-…`, a profile on rhapsody's `0007` device) does:

| global | address | role |
|---|---|---|
| `MTemp` | `$0828` | the ADB driver's interrupt-level accumulator — **written** |
| `RawMouse` | `$082C` | what the cursor VBL task consumes — **written** |
| `Mouse` | `$0830` | the VBL task's **output** — **read back, never written** |
| `CrsrPin` | `$0834` | the guest's own screen bounds (reads `0,0,1152,870`) |
| hotSpot | `$0884` | `TheCrsr`+64; the current cursor's hotspot (`1,1` for the arrow) |
| `CrsrNew` | `$08CE` | "a new position is pending" — the publish barrier |
| `CrsrCouple` | `$08CF` | "the cursor tracks the mouse" |

A Mac `Point` is **two signed 16-bit words, big-endian, VERTICAL FIRST**
(`{short v; short h;}`). Transposing it gives a pointer that tracks plausibly
and lands wrong.

### The trap: never write `Mouse`

The warp idiom is `MTemp := pt; RawMouse := pt; CrsrNew := CrsrCouple`. It is
tempting to write `Mouse` too, "so the Event Manager sees it immediately".
**Doing so silently stops the cursor moving.** Measured here, not theorised.

The cursor VBL task computes `Mouse := (RawMouse & MouseMask) + MouseOffset` and
repaints **only when that differs from the `Mouse` it already had**. Pre-writing
`Mouse` to the target makes its own change detector conclude nothing moved: it
clears `CrsrNew` and draws nothing — while every global reads back exactly
correct. "The write works and nothing happens" is the most misleading symptom
available, and it cost a debugging cycle.

### Why that trap and the verification strength are the same fact

Because `Mouse` is the task's *output*, it is also the **read-back sensor**, and
that makes this station's verification stronger than any other in the fleet:

> **The address written and the address read are different.** Every other
> station verifies against something it wrote itself, or something the hardware
> echoes. Here the guest's own VBL task has to compute `Mouse` from `RawMouse`
> and store it. So the read-back does not ask *"did my store stick"* — that is
> checked separately and immediately at the write — it asks **"did the guest
> act on it"**, by exact equality rather than an expected delta. A wedged or
> dead guest cannot fake that.

That property depends entirely on never writing `Mouse`. Anyone "simplifying"
the write set to include it destroys the verification and the movement together.
The trap and the strength are one fact seen from two sides.

### The hotspot is not in the control path

`Mouse` holds the **pointer**; QuickDraw subtracts the current cursor's hotspot
only when it blits the sprite. So there is no hotspot to measure and no "magnet"
failure mode — the thing that dominates the hardware-cursor ports simply does
not arise. The hotspot is read live from `$0884` for telemetry, so a framebuffer
check outside the emulator knows where to expect the sprite.

### Fail-closed

`kh-ramabs` refuses every write until it has verified the address at connect, by
**writing and publishing a position the guest is not at** (2 px inward from the
nearer edge) and requiring `Mouse` to arrive there. Re-stating the current
position would be a genuine no-op that a quiescent guest would pass — the exact
false positive the probe exists to prevent.

That the probe really is not a no-op is **shown, not asserted**: three
successive connections to the same running guest walked the pointer
**15 → 17 → 19 → 21**, two pixels per connect, each step being that
connection's probe moving the cursor and reading it back. A quiescent guest
would have left it at 15 and the probe would have failed, which is the whole
point. (`Mouse` reads `15,15` at the golden — see the `SH_REL_HOME_TO` note
below.) Every write is also read straight
back, because a write to unbacked guest memory is silently discarded and the
daemon restates the same position before every button edge, so a vanished write
to an already-correct pointer would otherwise read back equal and look verified.

### Why the `nudge-units` trap cannot reach this station

`kh-ramabs`'s other profiles publish by injecting a small relative event, and
pre-compensate the write for it: the guest is first made to hold a
**deliberately wrong** value, and the injected nudge has to carry it the rest of
the way. If `nudge-units` is wrong for that guest, the last *draw* can happen at
an intermediate value while the coordinate still converges — so the **read-back
agrees and `STAT` looks healthy while the sprite is 1–2 px off**. BeOS measured
exactly that at rhapsody's `nudge-units=2` (`reissued=24`), and it went away at
`nudge-units=1`.

**This station is structurally immune, and the reason is worth stating precisely
because it is not "because it is a Mac".** `publish=crsrnew` writes the *exact*
target and injects no motion at all, so no intermediate value is ever written
and there is no guest-side scaling to get wrong; `nudge-units`/`nudge-px` are
not merely unused on this path but **unreachable** (the branch returns before
the nudge code, and `realize` only validates them for `publish=nudge`). The
immunity comes from **having no pre-compensation** — any future profile that
reintroduces pre-compensation reintroduces the failure, whatever guest it is on.

Consistent with that, `reissued` is **0** on every run here, against BeOS's 24.

But do not read that as "the read-back was sufficient". The general lesson holds
everywhere: **a converged read-back does not prove the drawn sprite is at the
target.** It is only ever a claim about a number in RAM. That is exactly why the
proof below carries a third observer that looks at pixels, and why it would have
caught the BeOS failure on this station too.

> **SCOPE OF THIS PROOF — read before trusting it.** Everything below drove
> `ramabs/1` INTO THE QEMU DEVICE DIRECTLY, over the chardev socket, with a
> purpose-built client. `streamhost` was never running. So this validates the
> MECHANISM and the DEVICE, and the daemon sink (`ram_abs.rs`) sat entirely
> outside the boundary — it was never exercised once, at any target, in either
> run. That is a boundary gap, not a sampling gap: no amount of repetition here
> could reach the untested component.
>
> The gap is real but **unillustrated**, and the distinction matters. This
> paragraph used to cite rhapsody's cutover as an instance of it — every browser
> session after the first timing out, attributed to per-session sink state never
> released at teardown. **That diagnosis was wrong and is withdrawn.**
>
> A four-run control matrix found the cause was daemon-wide **QMP contention
> created by the OBSERVATION HARNESS**: `observe.py` held QEMU's QMP monitor for
> its whole run, QEMU serves one monitor at a time, so the idle pauser's `cont`
> hit its 2 s timeout and returned `EAGAIN` — and `IdlePauser::session_started()`
> holds the `st` mutex ACROSS that blocking call, while `handle_session` awaits
> it before any keyframe work. `dbus-rel`, which builds no `InputRouter` at all,
> fails identically with the holder running.
>
> There was never any per-session sink state to leak, and this is provable from
> the code rather than from a run: `RealtimeInputSink` has no session lifecycle
> hook, and `InputRouter` is built ONCE PER STATION in `transport::serve`,
> outside the accept loop. aix432 has run the same sink shape at 46 accepted /
> 46 ended over three days, and `ram_abs.rs` is byte-identical to `mga_ctl.rs`
> apart from names.
>
> So the boundary below remains a true statement about THIS station's evidence —
> `streamhost` genuinely never ran — but nothing has yet been observed failing
> inside it, and it must not be argued for with someone else's incident.
>
> **This station is therefore NOT yet proven end to end.** The bar for its
> cutover is a harness that drives the real SPA through the daemon in a browser
> session, run repeatedly, with at least one session abandoned mid-stream.
> Build it from `scripts/e2e/idle-wake-browser-probe.mjs` and
> `scripts/e2e/paused-sink-resume-probe.mjs` rather than by extending the socket
> client below — they already drive the real SPA from CT950, and they already
> encode the half of this lesson that generalises: `videoWidth`, `readyState`
> and a non-black percentage ALL PASS on a stream that has stopped, so the only
> honest signal is MOTION (hash decoded frames, count distinct ones).
>
> And note what the corrected rhapsody diagnosis actually was: **an observation
> harness that starved the thing it was watching.** A measuring tool is part of
> the system under test. On this station that has now been the answer three
> times — a buffered `readline` that went silent after a timeout, a template
> learned from a stale frame, and a glyph whose own template framed another —
> more often than any device fault.

Proven on the framebuffer twice, at the same targets: once with the writes made
through the QEMU gdb stub (proving the mechanism) and once with every target
commanded over `ramabs/1` into the real device (proving the thing that ships).
**8/8 targets agree to the pixel between the two runs and with
`cursor-locate.py`**, including all four screen edges; plus a double-click
commanded over the device that opened the Macintosh HD window (85391 pixels
repainted). `converged=8 gaveup=0 refused=0 probefail=0`.

### Two live-fleet notes

`SH_CURSOR_SCALE=2.7778`, `SH_REL_HOME_ON/TO` and the checkpoint's "Very Slow"
mouse-tracking setting are now **inert** — writing the position bypasses the
tracking curve entirely — but are deliberately retained as the rollback target
until a separate commit retires them, so that rolling back one does not strand
the other.

**`SH_REL_HOME_TO=599,500` is wrong**, and this is recorded rather than fixed.
The golden's actual baked cursor position is **(15,15)**, read from the restored
vmstate (`Mouse` at `$0830`) *before* `cont`. The 599,500 was measured
2026-08-18; the golden was cold re-baked 2026-08-23/24 for the SONIC NIC and the
constant was never re-measured. It is inert under `ramabs` but wrong today on
the relative path.

### Tooling gotcha

`scripts/dev/cursor-locate.py`'s plain two-frame `learn` **drowns on this
desktop**: the 50% grey dither yields a degenerate template that matches at
thousands of positions (`AMBIGUOUS`). Use `learn A.ppm B.ppm --at X,Y --size 16`
with a position you already know. It reports the sprite ORIGIN, so it is
honestly `NOTFOUND` when the sprite is clipped at a screen corner — verify those
against the RAM read-back instead.

## Pointer — the relative path (rollback, and the install-time harness)

`SH_INPUT_BACKEND=dbus-rel`, `SH_CURSOR_SCALE=2.7778`.

The guest moves **exactly 0.36 px per delta unit** — measured on the
framebuffer, linear, and identical at every send chunk size from 1 to 32 units
(1000 → 360 px, 1500 → 540, 2000 → 720, 3000 → 1079). `cursor_scale` is that
factor's reciprocal. Re-measure with:

```bash
scripts/install-vision/adb_pointer.py --qmp <CLONE>/qmp.sock gain
```

**This station is why `HOME_PIN` is now scaled by `cursor_scale`.** The daemon's
corner-slam was a fixed 2048 units, documented as "exceeds the largest guest
surface we drive" — a pixel claim about a value sent in guest units, which
silently assumes gain 1.0. At 0.36 it travels 737 px and cannot cross this
station's 1152 px screen, leaving the cursor stranded while the daemon's model
believed it was pinned at 0,0.

## Driving the guest (clone only)

System 7.5.3 has **no shell, no telnet, no serial console**. The framebuffer is
the only observation surface and the pointer is the only control surface, so
there is no `labctl exec` for this station and there never will be. Use
`scripts/install-vision/adb_pointer.py`, which encodes what works:

- **Double-clicks are unreliable** over an emulated ADB mouse — select, then
  **Command-O** (`pointer open X Y`).
- **Targeting must be closed-loop.** Slam to a known origin, then correct
  against the framebuffer.
- **Menus need the button held** (`pointer menu TX TY IX IY`); a click-release
  on the title leaves nothing for a screendump to catch.
- **Drops carry a ~(+31,+11) grab offset** (`pointer drag ... --onto`). Three
  drags "failed" before this was measured — they had actually succeeded, one
  icon-width to the right of the Trash.
- **QMP `system_reset` hangs the q800.** A guest-initiated `Special → Restart`
  works; otherwise relaunch the process.

## Rebuild

```bash
scripts/build-guests/tiles/macos753.sh --all      # or a single --phase
```

The builder encodes the whole recipe, including the disk trick that avoids a
four-hour surface verify: initialize a **300 MB** disk (~4 min) purely to get the
`Apple_Driver43` boot partition, grow the image to 1900 MB, extend the Apple
Partition Map host-side, then let Finder's *instant* Erase Disk lay HFS across
all of it. Patch images through `qemu-nbd`; `qemu-img dd` writes a **raw** image
and destroys a qcow2 header.

## Proven live (2026-08-16)

| Check | Result |
|---|---|
| Capture | `first frame 1152x870 (shm=true)`; x264 encoder up at 1152x870 |
| Audio | dbus `AudioOutListener` registered, Opus @96k, `Init bits=16 freq=48000 ch=2` — the Apple Sound Chip reaches the daemon |
| Signaling | `/signal/macos753.json` → 200, udpPort 54142, cert hash present |
| Framebuffer | `labctl shot macos753` = the checkpoint scene |
| Reset endpoint | `POST /restore/macos753` → 200, `loadvm golden on macos753: OK` |
| **Idle auto-pause** | guest **paused** with no visitor, **0.50 % of one core** measured over 20 s |

The idle result is the one that matters most for this station: m68k is TCG-only,
so an unpaused idle exhibit would burn a real core continuously. It does not.

## Blockers

1. **Pointer and keyboard are UNVERIFIED through a browser** — deliberately, and
   the registry says so. The daemon only injects while a client is connected, so
   1:1 pointing and the XT set1 → qcode → ADB keyboard path (Command and Option
   arrive from a browser as Meta and Alt) are an operator eyeball pass. The
   `classicmac` on-screen keyboard profile exists for exactly that reason.
2. **No interactive latency number yet.** TCG latency is a finding about the
   *tier*, and it should be measured before HP-UX/SunOS are planned on this
   pattern.
3. **Cosmetic:** an empty `untitled folder` inside the System Folder, from a
   stray Command-N while hand-driving. Invisible to visitors; the builder does
   not create it.

## Rollback

The station is additive: a new `stationDir`, a new slot, a new `/opt/` binary.
Nothing existing shares any of them. To remove it, disable the registry entry
and regenerate; to revert the checkpoint alone, `loadvm golden` is idempotent
and the pre-change `macos753-golden.qcow2` should be kept until repeated cold
boots and restores have passed.
