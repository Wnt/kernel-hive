# QEMU patches

**New work goes to branch `museum` of [github.com/Wnt/qemu](https://github.com/Wnt/qemu), as a commit
there, not as a patch file here.** That branch carries every patch below, LEMU, the Power Mac G5 and the
M477 printer on one current QEMU; see [MUSEUM-QEMU.md](../../docs/lab/MUSEUM-QEMU.md). The files here
stay for as long as a station runs one of the older builds. The rest of this page is about those builds.

## Patch numbers are allocated, not taken

Claim your number from the table below before you write a patch. Do **not** take
"the next free one" by listing the directory — that is check-then-create, and it
has already failed once: during the 2026-08-30 absolute-pointer wave `rhapsody`
and `hpuxvue` independently wrote `0007`, and one of them had to be renumbered
after the fact along with every reference to it (README, guest doc, and the
`launcherParity` reason in the station registry). "It is free" is not "it is
mine" — the same rule as AGENTS.md rule 7, applied to a filename.

| # | patch | station / purpose |
|---|---|---|
| 0001 | `dbus-display-fast-poll` | fleet-wide display capture |
| 0002 | `sphinx-serial-doc-build` | build fix |
| 0003 | `gallery-hid-device` | `gallery-hid` pointer/keyboard |
| 0004 | `cirrus-blt-rop1-fill` | Cirrus fix |
| 0005 | `cirrus-isa-vmstate-descend-substruct` | Cirrus fix |
| 0006 | `i8259-lenient-spurious-cascade` | interrupt fix |
| 0007 | `kh-ramabs-guest-ram-absolute-pointer` | `rhapsody` — absolute write into guest RAM |
| 0008 | `artist-closed-loop-pointer` | `hpuxvue` — closed loop over the Artist hardware cursor (published as `Wnt/qemu` 12305f6; the restore re-arm is part of the patch, the resize-border attempt is deliberately NOT — see `docs/lab/HPUXVUE-CURSOR-REGISTER-POINTER.md`) |
| ~~0009~~ | ~~`kh-ramabs-mac-lowmem-profile`~~ | **RETIRED 2026-08-30 — merged into `0007`** |
| ~~0010~~ | ~~`kh-ramabs-point32le-layout`~~ | **RETIRED 2026-08-30 — merged into `0007`** |
| 0011 | `hppa-loadvm-pci-windows-and-interval-timer` | `hpuxvue` — B160L `loadvm` into a fresh QEMU: re-map Dino's GSC→PCI windows and re-arm the CPU interval timer (published as `Wnt/qemu` 1686b93f5e) |
| 0012 | `cirrus-no-coalesce-blt-mmio` | Cirrus fix under KVM: the memory-mapped BitBLT registers are no longer coalesced, so a driver that feeds a blit from system memory (Windows 95's `cirrusmm.drv`) no longer hangs on BLT BUSY (published as `Wnt/qemu` 67f7e8b1e9; no station uses it yet) |
| 0013 | `tcg-flush-tbs-on-loadvm-into-stopped-vm` | every TCG station — a `loadvm` into a paused guest left the old translated code in place (not yet on the fork) |
| 0014 | `m68k-ori-size-3-is-illegal` | `macos753`, `aux` — opcodes `00c0`-`00cf` raise illegal instruction instead of aborting QEMU (not yet on the fork) |
| 0015 | `ppc-hash32-translation-banks` | `macosx`, `macos9` — a PowerPC guest keeps its translations over an address-space switch and a `tlbie`; widescreen modes for `qemu_vga.ndrv` (not yet on the fork) |
| 0016 | `ppc-decrementer-pending-over-loadvm` | `macosx`, `macos9` — a snapshot taken with the decrementer interrupt pending restored a guest with no clock (not yet on the fork) |
| 0017 | `openpic-lines-over-loadvm` | `macosx`, `macos9` — an external interrupt pending at the snapshot was lost, and the restored guest's network card stayed deaf (not yet on the fork; every `mac99` and OpenPIC station is exposed) |
| 0018 | `ui-absolute-pointer-when-any-tablet` | `macosx` — a visitor's pointer did not move when the guest had polled the built-in USB mouse last (not yet on the fork) |
| 0019 | `vga-panning-buffer-follows-width` | every build — backport of upstream `3ecb483c` (v11.0.4): the VGA panning buffer always fits the current scanline |
| 0020 | `vga-separate-text-geometry-cache` | every build — backport of upstream `fa6a6ab7` (v11.0.5): text mode keeps its own size cache and always matches the console surface |
| 0021 | `kh-ramabs-retry-overtaken-readback` | `oberon` — kh-ramabs: when the guest overwrites the cursor position between our write and the read-back, try again instead of failing the probe, which left the pointer dead for the whole run |
| 0022 | `mac99-screamer-sound` | `g4cube` — the sound chip of a `mac99`, from mcayland/qemu `screamer-v10.2.0`, with a vmstate and the volume taken from the new register value. Needs the OpenBIOS of the same branch (not yet on the fork) |
| 0023 | `ppc-hardfloat-single-precision` | `g4cube` — a PowerPC guest's scalar floating point on the host's FPU, bit for bit the same results; any `ppc` station may take it, no vmstate change (not yet on the fork) |
| 0024 | `sungem-receive-again-after-a-full-ring` | `macos9`, `macosx` and any Mac with the `sungem` card — after a long pause the guest sent but never received again, over every later `loadvm` too |
| 0025 | `rtl8139-receive-again-after-a-full-ring` | `ubuntu`, `winxp`, `win2000`, `proliant380`, `chokanji`, `beos` and any station with an `rtl8139` on a tap — the same deafness after a long pause (not yet on the fork) |

`0019` and `0020` belong in **every** QEMU a station runs. Drop them when the base
version is v11.0.5 or newer. They change display code only: no vmstate, no device.

Retired numbers are **not** reissued: `0009` and `0010` stay struck through so a
reference to them in an old report or registry field still resolves.

## Two categories of patch, and which one you are writing

The one-patch-per-station model above was already fiction by `0009`, which
restructured accessors `0007` shared, and untenable by the time a cross-cutting
fix had to touch all three profiles at once. Splitting that fix back into three
"independent" patches would have produced three artifacts that are not
independently applicable — worse than naming what the thing actually is:

* **`kh-ramabs` (`0007`) is ONE shared device patch** carrying per-guest
  *layouts* (`point16le`, `macpoint16be`, `point32le`, `point32le_yx`,
  `point16le_yup`, `point16le_yup_yx`, `point16le_yx`, `point16be`) and *publish modes*
  (`crsrnew`). Adding a guest to it is not a new patch.
* **`0008` (artist) is a genuinely independent per-station patch** — a different
  file (`hw/display/artist.c`), a different device, no shared state.

**The rule for the next station:** a new *guest profile* extends the shared
patch and takes **no** number; a new *device* takes the next number. If you are
adding a `layout=` or a `publish=` value, you are in the first case.

Next free: **0026**. Add your row in the same commit that adds the patch, so the
number and the claim land together rather than the claim living in someone's
chat scrollback.

## The station binary: `/opt/qemu-station`

Stations on the stock machine types do not run the Proxmox package. They run
`/opt/qemu-station/bin/qemu-system-{x86_64,i386}`: the same package source
(11.0.2-1, its whole quilt series, its configure switches) plus `0001`-`0003`,
`0019` and `0020`, with its own copy of the package's firmware under
`/opt/qemu-station/share/kvm`. The package serves other projects' VMs on the same
host and can now be upgraded without touching a museum checkpoint, and the other
way round. Source, patches and hardening switches of each build:
`scripts/provision/build-station-qemu.sh`. libslirp is linked in statically at a
pinned version, so one binary is one file and rollback is one `mv`.

## Patch vs. fork — which one to edit

The `.patch` files in this directory are **the maintained source**. The
published fork (`github.com/Wnt/qemu`, consumed as the
`third_party/qemu-kernel-hive` git submodule, branch `kernel-hive`) is **the
published, consumable form** — one commit per shipped patch (`0001`-`0003`
plus the two Cirrus fixes below). They are not two independent copies to
keep in sync by hand:

1. Edit the patch here (or its source under `gallery-hid/` for `0003`; see
   that directory's "Regenerating the quilt patch").
2. Apply the regenerated patch to a checkout of the fork and bring its
   `kernel-hive` branch to that state, then push.

**What the fork guarantees is TREE EQUALITY, not commit shape.** Its HEAD tree
matches what applying the series in order produces. Its commits do **not** map
one-to-one onto the patch files, and after a merge round they cannot: when
`0009` and `0010` were merged into `0007` on 2026-08-30 the branch already
carried them as separate commits, and the correction landed as a further commit
rather than a force-push. **Published history is not rewritten** — the branch
shows the journey. Consumers need the tree; nothing consumes the commit
boundaries. A drift check on this fork must therefore compare **trees**, not
commit counts or subjects.
3. Run `git submodule update --remote third_party/qemu-kernel-hive` in this
   repo and commit the bumped gitlink.

Never edit the fork's checked-out tree directly and call that the source of
truth — the patch files are.

**Steps 2 and 3 are part of editing a patch, not a follow-up.** They have now
been skipped once in each direction. On 2026-08-30 the FORK moved under the
series: one agent pushed the fork and a second regenerated a patch and found the
fork had moved underneath. On 2026-09-13 the SERIES moved under the fork: the
`oberon` and `os213` bring-ups each added a `layout=` to `0007` — four layouts
and a table-driven rewrite of the decode — and landed them in the patch file
only, so `Wnt/qemu@kernel-hive` stayed at the 2026-08-30 tree while the recipe
grew. Reconciled 2026-09-14 by pushing the series' tree as `72825889` and
bumping the gitlink; nothing was lost, because the diff proved the fork carried
no content the patch lacked. **Decide which side moved from the git history on
both sides before you reconcile** — regenerating whichever side is easier to
regenerate silently drops whatever the other side actually gained.

**Two representations of one artifact drift, and this pair drifts INVISIBLY.**
`git apply` of a file-creating patch fails only once the file exists, so in both
cases there was no symptom at all until a build attempt. Before you regenerate a
patch, push the fork, or trust a recorded `forkCommit`, run the check that
answers it without building:

```sh
python3 scripts/lint/published-form-drift.py          # ls-remote + reverse-apply
python3 scripts/lint/published-form-drift.py --offline # skip the network leg
```

It is a REPORT and must never be wired into the push gate — see
docs/lab/CONTINUOUS-DEPLOY-PROPOSAL.md §2.5 for why, and for the standing rule
that a recorded pointer at a mutable branch (`qemuBuild.forkCommit`, the
submodule gitlink) goes stale in silence.

**Where the submodule is and is not initialised** — this differs by checkout and
the difference is load-bearing:

| checkout | `third_party/qemu-kernel-hive` |
|---|---|
| CT950 `/home/wnt/kernel-hive` | **initialised** — do `git submodule update --remote` and gitlink bumps here (git history is authored on CT950, never over `ssh lab`) |
| labhost `/data/kernel-hive` | **not initialised** — a plain unpacked tree, no `.git` |

So on the box, `build-pve-qemu-fastpoll.sh` takes its fallback branch and builds
from the committed loose `.patch` files. **That is the intended path there**, and
it is why the box's unpacked copy being stale against the superproject's gitlink
is harmless: `box-deploy` does not carry that path and nothing updates it, but
nothing on the box reads it either. If you ever make the box build from the
submodule, that stops being true and the stale tree becomes a real bug.

**Do not test for it with `git rev-parse --is-inside-work-tree`.** It returns
**true** inside an *uninitialised* submodule path, because the directory sits
inside the superproject's work tree — it answers "am I inside some repo", not "is
this path its own repo". Measured 2026-08-30 on `/data/kernel-hive`: 107 entries,
no `.git`, and `--is-inside-work-tree` still said true. Test `[ -e <path>/.git ]`,
or read `git submodule status` (a leading `-` means uninitialised). `scripts/provision/build-pve-qemu-fastpoll.sh`
builds the patch trio (fast-poll, sphinx, gallery-hid) from the submodule
when it's initialized (the patches already land as commits there, via
`git format-patch`) and falls back to the loose `.patch` files in this
directory otherwise — both paths produce the same text. `0004` and `0005`
(the two Cirrus fixes) are applied directly to the per-tile custom build,
not through that script, but are published on the same fork branch.

**Not published**: `cirrus-blt-trace.patch` (debug-only tracing aid) and the
in-repo tooling (`g2g_*.py`, `harness/`, `tools/`, `build-standalone.sh`,
`golden-bake-*.py`, `launch-*.sh`) stay development-only and are not part of
the fork.

## `0007-kh-ramabs-guest-ram-absolute-pointer.patch` — absolute pointer, no adapter

`hw/misc/kh-ramabs.c` (plus one unconditional line in `hw/misc/meson.build`): a
bus-less, user-creatable `-device kh-ramabs` that gives a guest an ABSOLUTE
pointer without an absolute input device, without a hardware cursor and without
a control loop — by writing the commanded pixel into the **guest's own** pointer
coordinate in guest RAM and injecting one small relative event to make the guest
republish it. The hotspot never enters the path, which is what every closed-loop
station spends its hardest work on.

It models no hardware and registers **no `VMStateDescription`**, so it adds no
section to the migration stream: adding it does not change a station's device set
and does not invalidate a golden checkpoint.

It **fails closed**. The guest-physical address is per-guest and, for a station
whose golden is a RAM snapshot, per-golden — so the device verifies it at connect
(the value must be a plausible on-screen point, and a probe publish must land)
and refuses every write otherwise, leaving the station to fall back to its
relative path rather than scribbling on guest memory.

First station: `rhapsody` (Rhapsody 5.1 DR2 for Intel, `Point{int16 x, int16 y}`
at `0x00515dac`). Applied by `scripts/build-guests/tiles/rhapsody.sh` on top of
`0006` into `/opt/qemu-rhapsody`; **not** part of the pve-qemu quilt series.
Rationale, the four-`pmemsave` recipe for deriving an address, and the rule-9
proof: [`docs/lab/RHAPSODY-ABSOLUTE-POINTER.md`](../../docs/lab/RHAPSODY-ABSOLUTE-POINTER.md).

## `0012-cirrus-no-coalesce-blt-mmio.patch` — Cirrus BitBLT over MMIO under KVM

`hw/display/cirrus_vga.c`, one hunk: the legacy window `0xA0000-0xBFFFF` stays
coalesced except the 256 bytes at `0xB8000-0xB80FF`, the memory-mapped BitBLT
registers. Coalesced, the write that starts a CPU-to-video blit is queued instead
of delivered, the source data that follows goes to plain video RAM, and the blit
then starts late and waits for data that already came: the "Windows 95 Cirrus
driver deadlocks under KVM" finding of 2026-07, which was QEMU all along. TCG has
no coalesced MMIO and is unaffected. Mechanism, proof and what was not checked:
[`docs/lab/research/cirrus-kvm-coalesced-mmio.md`](../../docs/lab/research/cirrus-kvm-coalesced-mmio.md).

It is on the fork branch, so every build cloned from `kernel-hive` after
67f7e8b1e9 carries it (`rhapsody.sh`-style per-station builds). It is **not** in
the pve-qemu quilt series: the fleet's stock `/usr/bin/qemu-system-x86_64` does
not have it, and a station that wants `-vga cirrus` for a Win9x guest under KVM
needs a fork build. It adds no device and no vmstate, so swapping it under an
existing Cirrus golden restores as before (checked on a suse64 clone).

## `0013-tcg-flush-tbs-on-loadvm-into-stopped-vm.patch` — reset of a paused TCG guest

`accel/tcg/`, two files. QEMU 11.0.2 flushes its translated code for a `loadvm`
only when `vm_stop()` stops a running guest; for a guest that is already stopped
(our idle auto-pause) nothing is flushed, and the restored RAM runs under the
previous visitor's translations. `info jit` shows the flush count standing still.
Every TCG station is affected, KVM stations are not. Until a station's binary has
the patch, the `cont` that `reset-tile.sh` sends before its `loadvm` does the same
job. Measurements: [`docs/guests/macos753.md`](../../docs/guests/macos753.md#aborts-and-bombs-after-a-reset).

## `0014-m68k-ori-size-3-is-illegal.patch` — a guest that runs into data

`target/m68k/translate.c`, one line. A guest that has already lost its way hits
opcode `00c0` and gets the exception a 68040 raises; before, QEMU aborted with
`insn_opsize: code should not be reached`.

## `0015-ppc-hash32-translation-banks.patch` — Mac OS X at half the host CPU

`target/ppc/` and `accel/tcg/`. On a G3/G4 the segment registers *are* the address
space, and Mac OS X rewrites them on every kernel entry and exit; QEMU threw away
the whole softmmu TLB and the jump cache each time. The patch keeps seven sets of
translations and swaps them. For the same work the `macosx` guest needs half the
host CPU (120 process starts 14.6 s before, 7.6 s after; `openssl md5` 6.6 s and
3.5 s). The EDID hunk is what offers 1680x1050 to a Mac guest.

**Build.** Fork `kernel-hive` 67f7e8b1e9 + `0013` + `0015` to `0018` + `0024`, configured as in
`streamhost/stations/macos9/qemu-streamhost.sh`, stripped to
`/opt/qemu-ppc-fast/bin`; `share/qemu` is a copy of `/opt/qemu-ppc/share/qemu`.
`/opt/qemu-ppc` stays as it is for the goldens baked before 2026-12-23. The
vmstate format is the same in both.

## `0016-ppc-decrementer-pending-over-loadvm.patch` — a restored Mac with no clock

`target/ppc/machine.c`, one hunk. On a loaded host the decrementer often runs out a
moment before `savevm`, and the interrupt it owes the guest was not saved. The
restored `macos9` looked perfect, passed `checkpoint-guard`'s framebuffer proof and
never ticked again. The sign: `info registers` shows `DECR` above `80000000` and
falling steadily. It is a property of the snapshot, so every restore of that golden
fails the same way; with the patch the same golden runs.

## `0017-openpic-lines-over-loadvm.patch` — a restored Mac that hears no network

`hw/intc/openpic.c`, `target/ppc/machine.c`. The same loss as `0016`, for external
interrupts. The signs in `macosx`: ARP requests go unanswered while the guest sends
SYNs, and any other interrupt (one pointer move) cures it. That is why a test that
drives the guest first never sees it: **leave a restored guest alone for a minute and
look whether its messenger signs in.**

## `0018-ui-absolute-pointer-when-any-tablet.patch` — a pointer that ignores visitors

`ui/input.c`. `info mice` shows the state: a star at *QEMU HID Mouse* instead of the
tablet. QMP `input-send-event` finds the tablet either way, so prove a pointer through
the daemon, with `scripts/dev/station-drive.py`. To force the bad order: `mouse_set 2`.

## `0024-sungem-receive-again-after-a-full-ring.patch` — a Mac that hears nothing after a long sleep

`hw/net/sungem.c`, `net/net.c`. While a guest is paused its tap collects the
retronet's broadcasts, and they all arrive when it runs again. They fill the card's
receive ring (128 buffers), QEMU stops reading the tap, and upstream QEMU never starts
again: the guest announces free buffers with `RXDMA_KICK`, and that write did not wake
the queue. A `loadvm` did not cure it, because `receive_disabled` is not part of the
restored state; only a new process did.

The signs, against `0017`: a pointer move does **not** cure it, the guest's ARP requests
are answered on the tap and asked again, and `RXDMA_DONE` stands still. Read it in a
running guest with HMP `xp /1wx 0x82204104` (kick: `0x82204100`; bytes swapped).
Reproduced on a clone with a tap of its own: `stop`, 600 broadcast frames, `cont`, one
ARP request to the guest. The vmstate format does not change.

## `0025-rtl8139-receive-again-after-a-full-ring.patch` — Ubuntu without pointer or network

`hw/net/rtl8139.c`, and the same `net/net.c` change as `0024`; a build takes one of
the two. Linux's `8139too` takes a limited number of packets per poll and acknowledges
the interrupt after each. When a paused guest wakes to a full tap, the poll can end
with the ring full and nothing pending; the next packet waits for room, so no
interrupt ever comes. Station `ubuntu` lost its pointer with it, because the daemon
reaches the guest's X server over that card. BeOS R5 instead takes the overflow interrupt and restarts the
receiver through `RxConfig`, which empties the ring; the packets that waited for room
were not tried again, so it went deaf on the first such wake.

The signs: the guest's ARP requests are answered and asked again, and in a running
guest the registers of the card's I/O range (HMP `info pci`, then `i /1hx`) stand
still with the interrupt status `+0x3e` at 0 and less than 1514 bytes between the
writer `+0x3a` and the reader `+0x38` plus 16 (`beos`: the ring empty, both at their
reset values, and the missed count `+0x4c` above 0). Reproduced on a clone with a tap of its
own: `stop`, 1500 broadcast frames of mixed sizes, `cont`, `ping`. The vmstate format
does not change.

## `seabios/` — firmware patches (not QEMU, not on the fork)

`seabios/0001-kbd-check-keystroke-returns-with-interrupts-enabled.patch` is a
one-hunk patch against SeaBIOS `rel-1.17.0` (the release pve-qemu-kvm ships
prebuilt as `/usr/share/kvm/bios-256k.bin`): INT 16h "check keystroke"
(AH=01h/11h) returns with IF=1, the IBM AT BIOS contract (`STI` … `RET 2`).
Stock SeaBIOS returns the *pushed* IF, and DOS POWER.EXE's INT 16h chain turns
that into a WfW 3.11 guest running with interrupts disabled — the win311
freeze, [`docs/lab/win311-interrupts-disabled-freeze.md`](../../docs/lab/win311-interrupts-disabled-freeze.md).
Built and installed on labhost by `scripts/provision/build-seabios-int16if.sh`
→ `/data/vms/streamhost/firmware/bios-256k-int16if.bin`; consumed by the win311
launcher's `-bios`. It is **not** part of the pve-qemu quilt series or the QEMU
fork — a different tree, its own build. Any station that switches ROM must
re-bake its golden from a cold boot (the ROM bytes are in the vmstate).

# QEMU display-capture fast-poll patch

Cuts the **capture-wait** — the time a finished guest frame sits idle before
QEMU's dbus display listener notices it — which is the dominant slice of the
~25–33 ms glass-to-glass floor for the streamhost tiles.

## Root cause (measured)

Tiles capture via `-display dbus,p2p=on`. QEMU pulls the guest framebuffer on a
**poll timer**, not on damage. `ui/console.c` sets the display's scan interval to
the *minimum* `update_interval` over all registered display listeners, or
`GUI_REFRESH_INTERVAL_DEFAULT` (**30 ms**, `include/ui/console.h:47`) when a
listener sets none. The dbus listener (`ui/dbus-listener.c`, `dbus_dcl_ops`) sets
**no** custom `update_interval`, so it scans at 30 ms (≈33 Hz). A finished frame
therefore waits on average **~15 ms** (uniform 0–30 ms) for the next poll before
`dbus_refresh → graphic_hw_update → vga_update_display → dbus_gfx_update` even
emits the Update to streamhost.

Faster polling is nearly free *per tick*: `graphic_hw_update` on an unchanged
surface just checks the dirty bitmap and emits nothing; the pixel copy only
happens on real damage. **But the tick still fires.** `gui_update()` in
`ui/console.c` re-arms the refresh timer at `min(GUI_REFRESH_INTERVAL_IDLE=3 s,
listener intervals)` — and since it always takes the *min*, a listener asking
for 4 ms pins the timer at 4 ms **regardless of damage or vCPU run-state**.
There is **no** damage-based fall-back to the 3 s idle poll (an earlier
assumption that was measured false: a paused tile with a 4 ms listener kept
polling at ~250/s and burned ~1–2 % of a core each — ~4 % host across 26 tiles).
So the fast interval has to be gated on run-state, or the idle cost lands on
every tile whether or not anyone is watching.

## The patch — `0001-dbus-display-fast-poll.patch`

Two files, three changes:

1. **Fast poll (functional, `ui/dbus-listener.c`).** In
   `dbus_display_listener_constructed`, set `ddl->dcl.update_interval` from
   **`SH_DBUS_UPDATE_MS`** (clamped 1..29 ms). Unset / 0 / out-of-range keeps the
   stock 30 ms behavior, so the patch is **inert by default**.
2. **Idle gate (functional, `ui/console.c`).** In `gui_update`, after the
   min-interval loop, cap the interval back at `GUI_REFRESH_INTERVAL_DEFAULT`
   (30 ms) whenever `!runstate_is_running()`. A stopped guest's display cannot
   change, and streamhost pauses unwatched tiles, so this keeps
   **paused/unwatched tiles at ~0 idle cost** — the fast scan is spent **only
   while a tile is running (watched)**. It only ever *lengthens* the interval,
   never shortens it, so a running tile is unaffected and the failure mode is
   benign (a wrong interval, never a crash). On resume the next tick (≤30 ms)
   restores the fast rate, so join latency is unaffected.
3. **Poll-cadence probe (measurement-only, `ui/dbus-listener.c`).** In
   `dbus_refresh` (one call per poll tick), `SH_DBUS_TRACE=1` prints the tick
   rate to stderr every ~2 s. Inert unless the env is set.

There is **no CLI/QMP knob** for this in stock QEMU; the poll interval is an
internal timer, so a rebuilt `qemu-system-x86_64` is required.

## Build (measurement binary — what these numbers were taken on)

Upstream QEMU 11.0.0 (matches the box's `pve-qemu-kvm 11.0.0-3`), one target,
dbus display + slirp:

```sh
apt-get install -y --no-install-recommends \
  meson libglib2.0-dev libpixman-1-dev libslirp-dev flex bison   # ninja/gcc already present
wget https://download.qemu.org/qemu-11.0.0.tar.xz && tar xf qemu-11.0.0.tar.xz
cd qemu-11.0.0
patch -p1 < 0001-dbus-display-fast-poll.patch
mkdir build && cd build
../configure --target-list=x86_64-softmmu --enable-kvm --enable-slirp \
  --enable-dbus-display --disable-docs --disable-gtk --disable-sdl \
  --disable-vnc --disable-spice --disable-opengl --disable-werror --disable-tools
ninja qemu-system-x86_64          # ~4 min on the box (16 threads)
```

Run a tile's QEMU under it with e.g. `SH_DBUS_UPDATE_MS=4` in the environment.

## Production rollout — as a pve-qemu quilt patch (validated 2026-07-15)

**Turnkey:** `scripts/provision/build-pve-qemu-fastpoll.sh` resolves the exact installed
`pve-qemu-kvm` version to its packaging commit, inserts the fast-poll patch in
the next numbered slot after the final PVE patch, downloads pinned Meson
subprojects, builds at `nice -n15`, and verifies both fast-poll code paths.
`rollout-fastpoll.sh` derives the expected SHA-256 from the installed binary
after first verifying its `SH_DBUS_UPDATE_MS` marker; it has no version-specific
binary hash.

Validated for 11.0.2-1: pve-qemu commit
`f17b668feb67097891a5f7012a99bcc1687c2584`, QEMU submodule
`e545d8bb9d63e9dd61542b88463183314cff9482`, fast-poll quilt slot
`pve/0047` (both hunks applied with no offset/fuzz). A build-only `pve/0048`
patch serializes Sphinx because Sphinx 8.1.3/Python 3.13 can lose parallel
workers with `EOFError`; Ninja compilation remains parallel.

The same build script also carries **`0003-gallery-hid-device.patch` in slot
`pve/0049`** — the `gallery-hid-pci` low-latency-input device (PCI `1b36:0015`,
class `ff00`; sources under `gallery-hid/`) that is LIVE on the `solaris`
tile. It adds only a new optional device (guarded by `CONFIG_GALLERY_HID`) plus
its qtest, so the rebuilt binary is a strict superset of the fleet binary: every
existing tile is byte-for-byte identical in behavior, and `solaris`
additionally gets `-device gallery-hid-pci`. Packaging it as a quilt patch
replaces the old standalone `qemu-gallery-hid` binary (a carried-patch/upgrade
risk) so it is built from source and survives QEMU version bumps. Because the
device model (and its VMState `gallery-hid-pci`, version 1) is identical to the
standalone build that baked `solaris`'s golden, `-loadvm golden` restores
cleanly on the packaged binary. Regenerate the patch from the device sources per
`gallery-hid/README.md` § "Regenerating the quilt patch".

The live tiles run the packaged `pve-qemu-kvm`, and an **upstream** binary can't
`loadvm golden` (the golden snapshots carry a pve-only `pbs-state` vmstate
section), so this **must** ship as a pve-qemu quilt patch — a rebuilt `.deb`
that keeps every pve patch (incl. `pbs-state`) plus this one. Exact steps used:

```sh
# The script defaults to the installed version and a PID-namespaced WORK dir.
WORK=/data/vms/qemu-fastpoll-build.$$ \
  scripts/provision/build-pve-qemu-fastpoll.sh
# Output: $WORK/pve-qemu/pve-qemu-kvm_<installed-version>_amd64.deb
# Metadata/logs: $WORK/fastpoll-build-metadata.txt, quilt-apply.log,
#                meson-subprojects.log, dpkg-build.log
```

Then, gated:

1. **Stage the rollback deb first** — download the stock `.deb` for the
   *installed* version with
   `apt-get download "pve-qemu-kvm=$(dpkg-query -W -f='${Version}' pve-qemu-kvm)"`
   and keep it durably. `dpkg -i` it to roll back (same version = clean file
   swap).
2. `dpkg -i` the rebuilt `.deb` (replaces the on-disk binary; **running QEMUs
   keep the old one until relaunched**, so this alone touches nothing live).
3. **Canary one tile.** Add `export SH_DBUS_UPDATE_MS="${SH_DBUS_UPDATE_MS:-4}"`
   to its `qemu-streamhost.sh`, stop the daemon, relaunch qemu (kills old pid,
   launches new binary + knob, `-loadvm golden` restores state), restart the
   daemon. **Verify `loadvm golden` succeeds** (the whole point),
   `SH_DBUS_TRACE=1` poll rate ~230–250/s, and the tile streams
   (WebTransport probe / ff-check).
4. **Fleet.** Repeat step 3 per tile (bridge tiles c64/atarist/amiga must
   relaunch inside their `qcap-*` 3 G `systemd-run --scope`). The idle gate
   (§2 of the patch) means paused/unwatched tiles pay ~0, so the fast scan is
   spent only on tiles a viewer is connected to.

The tile launchers are emitted by `../scripts/streamhost-station.sh`, which now bakes
the `SH_DBUS_UPDATE_MS` export (default 4, per-tile overridable) so regenerated
launchers keep the knob.

## Harness (also here for reproduction)

- `g2g_key_inject.py <qmp.sock> <n> <gap_s>` — keystroke stimulus from a clean
  FreeCom prompt; stamps `t0` (CLOCK_REALTIME) per key.
- `g2g_key_detect.py <probe.csv> <inject.log> <workdir>` — pixel-verified
  inject→wire join (each key's glyph detected in its own cell; blink-immune).
  Pairs with the rig's `wt_probe.py` (WebTransport AU capture).

Full run scripts live on the box under `/data/vms/sandbox/freedos-fastpoll/`
(`launch-qemu.sh`, `launch-streamhost.sh`, `measure.sh` cadence, `g2g-run.sh`).

---

# `0008-artist-closed-loop-pointer.patch` — hpuxvue's 1:1 absolute pointer

Against the `kernel-hive` branch of `github.com/Wnt/qemu` (11.0.2), touching
only `hw/display/artist.c`. It is built into `/opt/qemu-hppa` for the `hpuxvue`
station and is inert on every other station, because the engine arms only when
the `ptrctl` chardev property is set.

**What it does.** The HP 9000/778 B160L has no absolute pointer path at all —
LASI PS/2, relative only, no USB, no tablet. But HP-UX 10.20's X server drives
the Artist framebuffer's *hardware* cursor, so the guest continuously publishes
its own idea of the pointer position into `CURSOR_POS`/`CURSOR_CTRL`. That is a
sensor, so the control loop closes inside QEMU: read the guest's position, take
the error against the daemon's absolute target, inject one bounded step of
relative counts, repeat. `absolute: true` on this station is earned by
measurement, not provided by a device. Same idea as `mga.c` on aix432 and
`ctlsock.cpp` on irix; see `docs/lab/INPUT-DEBUGGING.md`.

**Read the position through `artist_get_cursor_pos()`, never from the raw
registers.** `CURSOR_CTRL`'s low nibbles are an offset the accessor subtracts to
reach the drawn sprite origin; they are *not* a hotspot. A loop closed on a
private decode of `CURSOR_POS` lands every target a constant 8 px left — and the
raw register and the framebuffer still agree with each other exactly, err
`+0,+0`, at every target. Two observers agreeing is not proof. Only the
commanded target is the third observer that separates *self-consistent* from
*correct*.

**Nothing is added to `vmstate_artist`.** Every engine field is re-derived from
registers the guest owns or from the live socket, so the migration format is
untouched and the station's golden checkpoint keeps restoring. Arming the loop
needs **no golden re-bake**. Do not migrate any of it.

**Three guest-specific things this port had to solve**, none of which transfer
from aix432 or irix:

- *Hotspot.* Measured, never guessed, by driving the pointer into the top-left
  clamp where the pointer is known to be `(0,0)`, so the sprite origin is the
  negated hotspot. Measured `(2,1)` for the VUE arrow, agreeing at both the
  top-left and bottom-right clamps. Other glyphs are derived at the swap by the
  continuity rule (`d(origin) == -d(hotspot)` while the pointer is at rest) and
  cached by a signature over the sprite planes.
- *"Pinned" is verified, not inferred.* Under TCG the guest consumes PS/2
  packets on its own schedule, so three windows can pass with motion still
  queued and a naive homing step concludes on a mid-flight reading. Homing here
  requires proof of **motion** (the reading changed at least once — with a kick
  outward first, since a reconnecting session usually finds the pointer already
  parked in the corner) *and* proof of **place** (the reading is within one
  sprite of the corner, which is the only place it can be if pinned), and every
  path that records a hotspot bounds it to the sprite. When it cannot establish
  the value it reports `hot_exact=0` over `STAT` rather than asserting one.
- *Bounded in-flight gate + settle-before-converged.* Never issue a step while
  the previous one is unconsumed (bounded at 6 windows, or a screen clamp wedges
  the loop forever), and do not declare a target reached while counts are still
  queued — those counts carry the pointer past it, usually into a clamp it
  cannot return from. Without the gate: give-ups and 9–35 px misses. With it:
  7/7 targets at `--tol 1`, zero give-ups.

**Device properties** (all optional, defaults shown): `ptrctl` (chardev; absent
= engine never arms), `ptr-window-ms` 16, `ptr-deadband` 1, `ptr-move-step` 48,
`ptr-tries` 90, `ptr-btn-gap-ms` 24, `ptr-gain-x100` 190, `ptr-trace`,
`ptr-trace-pos`.

**Wire dialect `artistptr/1`**, served on the chardev, spoken by the daemon's
`artistctl` sink (`streamhost/streamhost/src/artist_ctl.rs`):

```
<- HELLO artistptr/1 caps=movea,btn,sync,stat surf=1280x1024
-> <seq> MOVEA <x> <y>        <- <seq> OK   (acks on target-ACCEPT)
-> <seq> DOWN1|UP1|DOWN2|...  <- <seq> OK   (acks when the edge APPLIES)
-> <seq> SYNC | STAT          <- <seq> OK [k=v ...]
```

`MOVEA` acking on *accept* rather than on convergence is load-bearing on this
station: `hpuxvue` starts `-loadvm golden -S` **and** idle-auto-pauses after
60 s, and the engine's window timer is `QEMU_CLOCK_VIRTUAL`, so it does not tick
while the guest is stopped. A returning visitor is therefore the common path,
not an edge case. Verified: `STAT` answers while paused (reporting
`running=0`), `MOVEA` acks in 40 ms while paused, and the loop converges on the
commanded target after `cont` with zero give-ups.

**Build** (the recipe in `streamhost/stations/hpuxvue/qemu-streamhost.sh`):

```
git clone -b kernel-hive https://github.com/Wnt/qemu && cd qemu
git am ../0008-artist-closed-loop-pointer.patch
mkdir build && cd build
../configure --target-list=hppa-softmmu --enable-slirp --enable-dbus-display \
  --disable-docs --disable-gtk --disable-sdl --disable-vnc --disable-spice \
  --disable-opengl --disable-werror --disable-tools --prefix=/opt/qemu-hppa
ninja && ninja install
```

**Install order is binding**: the QEMU binary lands *before* the launcher
(`-global artist.ptrctl=` is an unknown property on an older build and QEMU
refuses to start), and the streamhost binary lands *before* the env fixture
(`SH_INPUT_BACKEND=artistctl` panics an older daemon at startup). **Rollback is
two lines**: drop the `-chardev`/`-global artist.ptrctl=` pair from the launcher
and set `SH_INPUT_BACKEND=dbus-rel`. The device set is otherwise unchanged, so
the golden restores either way.
