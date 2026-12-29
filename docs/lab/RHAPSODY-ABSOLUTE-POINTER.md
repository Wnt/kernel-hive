# Rhapsody DR2 absolute pointer — writing the guest's own coordinate

**Status: live since 2026-08-30.**
Angle `guest-ram-write` of the `rhapsody` pointer problem. This page is the
record of *why* and of how to redo the measurement; what ships is
[`docs/guests/rhapsody.md`](../guests/rhapsody.md) §pointer,
`streamhost/qemu-patches/0007-kh-ramabs-guest-ram-absolute-pointer.patch` and
the station's launcher + fixture.

Sibling records: [`NEXTSTEP-ABSOLUTE-POINTER.md`](NEXTSTEP-ABSOLUTE-POINTER.md)
(the station that won with a real tablet), and the two closed-loop stations
`irix` and `aix432` ([`docs/guests/aix432.md`](../guests/aix432.md) §"The
pointer is a closed loop").

## The result in one line

Rhapsody DR2 keeps its **own** pointer coordinate in guest RAM, so the browser's
absolute pixel is simply **written there** and published with one small relative
event — no control loop, no gain, no hotspot, no adapter change and **no golden
recapture**. Measured on a sandbox clone: the guest's coordinate equalled the
commanded pixel at **every** target, and `cursor-locate.py` matched the drawn
sprite at `err=+0,+0` with `--tol 1` at six targets including two screen edges,
two window frames and the OmniWeb page.

## Why not the two routes that already exist here

**Not a native absolute device (the `nextstep` win).** That win was Previous
emulating a SummaGraphics MM 1201 digitiser on the **NeXT's own SCC serial port
B**, driven by NeXTSTEP 3.3's `InstallTablet.app` kernel server. It is
m68k-NeXT-hardware specific and there is no such device on this machine.
Rhapsody DR2 for Intel has **no USB stack at all**, so `usb-tablet` has no
driver to bind; it has no VMware tools, so `vmmouse` is out; and Configure.app's
Pointing Device list is PS/2 / bus / serial mice — all relative. Do not re-run
this search: the NeXT lineage does not carry a tablet onto x86.

**Not a closed loop over a hardware cursor.** That needs the guest's display
driver to drive an adapter's hardware cursor and the device model to hold the
position. Even where it works it costs the hardest part of the whole exercise —
a per-glyph **hotspot**, which must be measured, and which as a guessed value
behaves as a magnet rather than a small error. It would also have meant an
adapter swap here, and an adapter swap changes the device set, which invalidates
the golden. None of that is necessary once the guest will simply tell you where
its pointer is.

## The sensor, and how it was found

**To find the address again, run `streamhost/guest-agents/rhapsody/ptraddr.py <station dir>`; it does the steps below in half a
minute.** The address in this record, `0x00515dac`, belonged to a golden that is gone.

Established **entirely from outside the emulator**: no patch, no trace build, no
C. That is the point — a negative result would have cost almost nothing.

1. Clone the station under `/data/vms/sandbox/` with the SAME device set so
   `loadvm golden` restores (only the netdev backend differs: `user` instead of
   the retronet tap).
2. Place the pointer at four framebuffer-verified positions. Position it however
   you like — a diff against a reference frame with the pointer parked elsewhere
   is enough to read the sprite back.
3. At each position, stop the VM and take a full guest-physical RAM dump with
   QMP `pmemsave` (64 MB here, so four dumps is nothing).
4. Search every byte offset, in `int16`/`uint16`/`int32`/`uint32`, for an address
   where `value - observed` is the **same constant at all four positions**. A
   constant bias is exactly what a pointer coordinate looks like: the constant
   absorbs the hotspot, or is zero when the value is the pointer itself.

That search returned, with no ambiguity:

| guest-physical | what it is |
|---|---|
| **`0x0050fdac`** | `Point{int16 x, int16 y}` — the **input**. Writing it moves the pointer. |
| `0x00eae020` | an exact copy that **follows** it. Writing this one alone does nothing. |
| `0x00eaee24`…`0x00eaee46` | the cursor's damage rectangles (`x, x+16, y, y+16`) — noise for this purpose, but a useful confirmation that the sprite is 16×16. |

`0x0050fdac` holds the **pointer**, not the sprite origin: at every target it
equals the commanded pixel exactly, while the drawn sprite sits at
`pointer − hotspot` with a hotspot that is `(1,1)` for the arrow, `(3,3)` for the
Bookmarks-window glyph and `(6,1)` over the OmniWeb page. **That is the whole
argument for this route**: the hotspot is real, it is per-glyph, and it never
enters the control path.

Reading it live needs nothing special either — HMP `xp /4xb 0x0050fdac` over the
station's existing QMP socket.

**Current address: `0x00515dac`** (golden of 2026-12-29, KVM). The numbers on this
page are from the golden before it, `0x0050fdac`; the copy that follows is now at
`0x0106a020`. Under `kh-emu-run` the emulator cannot write a `pmemsave` file:
read the 64 MB from `/proc/<pid>/mem` at the address HMP `gpa2hva 0` gives.

## Writing it: the write is not enough, and the publish is not exact

A write alone repaints nothing. The window server redraws the cursor when an
**input event** arrives, not when memory changes — confirmed directly: after a
write, the coordinate reads the new value while the framebuffer still shows the
old position, indefinitely. So each write is followed by a **publish**: one
small relative PS/2 event, with the write pre-compensated by the delta the event
is expected to produce.

The publish is *not* deterministic, and designing around that is load-bearing.
DR2's PS/2 driver scales by ~0.478 px/unit through a fractional accumulator:

| injected units | measured pixels (40 trials each, from a written start) |
|---|---|
| 1 | alternates 1, 0, 1, 0 |
| **2** | **1 px ×38, 0 px ×2** |
| 3 | 1 px ×23, 2 px ×16, 0 px ×1 |

Two units is therefore the publish quantum, and the ~5 % that publish 0 px are
caught by **reading the coordinate back** and re-issuing the absolute write.
That is a re-issued write, not a loop step: there is no gain to get wrong and
each attempt is complete in itself. In the proof sweep four of six targets landed
in one round, one in two, one in three.

The nudge direction is chosen **away from the nearer screen edge** on each axis,
so the pre-compensated write is never off-screen and the guest's own clamp can
never eat the publish. That is what makes `(0,0)` and `(1023,767)` land exactly.

## Fail closed — the address is bound to the golden

This is the one genuinely dangerous property of the route and it is designed
against rather than commented about. `0x0050fdac` is **not** an architectural
constant, and it must not be read as one merely because it shares a `method`
name with `macos753`. That station's addresses are **architectural low-memory
globals** — properties of the machine, durable across any rebuild. This one is
a property of **one RAM snapshot**. It is fixed only because `loadvm golden` restores RAM verbatim, so it
is valid for the life of **that checkpoint** and no longer. A write to a stale
address is not a pointer bug — it is memory corruption in whatever structure now
occupies the page, and it would surface later as "the guest randomly
misbehaves", to someone who has never heard of any of this.

So `kh-ramabs` **verifies before it will write anything**:

1. the value at the address must already be a plausible on-screen point;
2. **every write is read straight back**, and a write that does not read back is
   a hard failure;
3. a probe publish (re-stating where the guest already is, so the visitor sees
   nothing) must land where it was aimed.

Step 2 is not belt-and-braces, and it is the one that is easy to leave out. A
write to unbacked guest-physical memory is **silently discarded**. Without the
read-back, the probe would then read the guest's real, untouched pointer, find it
exactly where it wanted it, and declare the address good — a false positive that
would have passed every target in the sweep below. **Proving the write landed is
the half of verification that a probe cannot supply.**

Step 3 cannot pass from a standing start either, which is the other half of the
same lesson: the probe writes a deliberately WRONG value (the target minus the
nudge), so the guest has to actively turn it into the right one. Quiescence
fails the probe rather than passing it.

Until both hold, `verified` is false, **every** `MOVEA` is refused with an error,
and `STAT` answers `pos=unknown`. Refusing is the right outcome: the station
falls back to its relative path, which is merely worse. `absolute: true` stays
earned — the read-back is in the shipped path, not only in the proof.

**Re-baking the golden requires re-deriving the address.** Redo §"The sensor"
above; it is about an hour. The address and the golden it was derived against are
recorded together in `registry/stations/rhapsody.json`
(`runtime.qemu.pointerRamAddress`), and the device's own verification failure
message says so too.

## What ships, and the install order

| piece | where |
|---|---|
| QEMU device | `streamhost/qemu-patches/0007-kh-ramabs-guest-ram-absolute-pointer.patch` → `hw/misc/kh-ramabs.c`, built into `/opt/qemu-rhapsody` |
| launcher | `-chardev socket,id=ptr0,path=$D/ptr.sock` + `-device kh-ramabs,chardev=ptr0,addr=0x0050fdac,…` |
| daemon | `SH_INPUT_BACKEND=ramabs`, `SH_RAMABS_SOCK=<dir>/ptr.sock` |
| registry | `stream.pointer.method = qemu-guestram-abswrite`, `backend = ramabs`, `absolute: true`, `spa.pointerRel: false` |

**Install order is binding**: the **QEMU binary before the launcher**
(`-device kh-ramabs` is an unknown device on an older binary and QEMU refuses to
start), and the **streamhost binary before the env fixture**
(`SH_INPUT_BACKEND=ramabs` is unknown to an older daemon).

**Rollback is two lines**: drop the `-device kh-ramabs` line from the launcher
and set `SH_INPUT_BACKEND=dbus-rel` with `SH_CURSOR_SCALE=2.09` in the fixture —
and it is two lines *only because* the fixture also still carries
`SH_REL_MAX_STEP=24` / `SH_REL_STEP_PACE_MS=16`. Those are dead weight under
`ramabs` and load-bearing the instant `dbus-rel` returns: DR2's PS/2 driver takes
only the first packet of a chained relative move and desyncs above ~30 units/send
at any pace. They went missing from the original absolute fixture and were
restored 2026-08-31; a rollback in that window would have recovered onto a
pointer that desyncs on a fast drag, with nothing failing and nothing logged.

**A value that is dormant under the shipped configuration and load-bearing on
the recovery path is more dangerous than one that is simply wrong**, because it
fires when someone is already dealing with a problem, under pressure, in a file
they did not write — and because "unused" is exactly what it looks like to
anyone tidying. Every such value in this station's fixture now says what it is
*for*, not just what it is.

What made this survivable was luck about **which rollback happened when**. The
rollback that was actually taken came after the *failed* cutover, returning the
pointer to a path it had never left. Had it come after the *successful* one, the
station would have recovered onto a subtly broken pointer while everyone
believed it had returned to a known-good state — which is the condition under
which people stop trusting the station rather than the change.

### The fence that was built instead of a fix

The same trace found that the type=4 DIRECT relative record is the ONE pointer
record `input.rs` routes to nobody: types 1/2/3/5 all consult the router, type=4
goes straight to D-Bus `Mouse.RelMotion`. On a routed backend that is a
single-injector violation waiting for a client to send one — and the only thing
holding it shut is `spa.pointerRel` being false, which nothing enforced.

`validate_rules.py` now enforces it: **a backend that constructs an
`InputRouter` may not advertise `spa.pointerRel: true`.** Keyed on the backend,
not the transport — `nt351` is transport `abs` on backend `dbus-rel`, and several
stations are transport `abs` with no backend at all; those build no router, so
type=4 is their ONLY injector and the flag is legitimate. The routed set is
derived as a NEGATIVE of `from_config`'s own first match arm
(`Disabled | DbusAbs | DbusRel => return None`), so it fails closed: a sink added
tomorrow counts as routed the day it is added, not the day someone remembers.

The router consultation on the type=4 arm is the proper fix and is deliberately
NOT done here — shared input routing is the last thing to change mid-wave.

**No golden recapture.** `kh-ramabs` registers no `VMStateDescription` and models
no hardware, so it adds no section to the migration stream; the device set and
`deviceSetId` are unchanged and the golden baked 2026-08-23 still restores.

## The proof (rule 9)

Three observers at every target — **commanded**, the **sensor** (the guest's own
coordinate) and **located** (`cursor-locate.py`'s exact glyph match on a QMP
screendump). Two of your own readings agreeing is not the claim; only the
commanded target separates "consistent" from "correct".

```
  (1, 1)       screen edge - top-left        sensor=(1, 1)       PASS err=+0,+0 id=e63fa3be82bc
  (1009, 752)  screen edge - bottom-right    sensor=(1009, 752)  PASS err=+0,+0 id=e63fa3be82bc
  (482, 84)    window frame - Space Jam      sensor=(482, 84)    PASS err=+0,+0 id=e63fa3be82bc
  (155, 76)    window frame - Bookmarks      sensor=(155, 76)    PASS err=+0,+0 id=c10b0ab605bc
  (500, 400)   web content (glyph swap)      sensor=(500, 400)   PASS err=+0,+0 id=3759b1ce8de5
  (880, 650)   desktop background            sensor=(880, 650)   PASS err=+0,+0 id=98f480249409
  (1023, 767)  true corner                   sensor=(1023, 767)  sprite clipped; sensor + picture
  per-glyph hotspot: e63f STABLE (1,1) · c10b STABLE (3,3) · 3759 STABLE (6,1) · 98f4 STABLE (1,1)
```

Plus a click at a commanded pixel that visibly repaints: press/release at
`(80,127)` raised the guest home window and switched the active application —
**265 062** pixels changed, bounding box `(79,1)-(1015,673)` — and the pointer
was still at exactly `(80,127)` afterwards.

Note the hotspot table: the arrow's `(1,1)` is stable across three widely
separated targets *including both screen edges*, and the three other glyphs each
report their own stable value. That is the measurement that would have been the
hard part of a closed loop, obtained here for free and needed by nothing.

**The sweep above was then re-run through the shipped path** — every target
commanded over the `ramabs/1` socket into the real `-device kh-ramabs`, rather
than through the gdbstub scaffolding the feasibility work used. The two runs are
**identical**: the same sensor value at every target, the same sprite origins,
the same four glyph ids, the same per-glyph hotspots, `err=+0,+0` at all six,
the true corner exact, and a click repaint of the same **265 062** pixels over
the same bounding box. That agreement is worth recording: the scaffolding and
the shipped device are doing the same thing, so the feasibility numbers were not
an artifact of the rig. (This wave produced the opposite case elsewhere —
`hpuxvue` had an internally consistent sensor that was uniformly 8 px wrong.)

Two things the shipped run showed that the rig could not:

- `loadvm golden` restored **with `-device kh-ramabs` present**, which is the
  direct evidence that this device changes neither the device set nor the
  migration stream — the claim the "no recapture" decision rests on.
- The device's own verification ran and logged
  `kh-ramabs: address 0x50fdac VERIFIED (probe landed at 122,0)` — `122,0` being
  the golden's own baked pointer position, at the top screen edge.
- Final `STAT`: `verified=yes pos=80,127 refused=1 reissued=0 probefail=0`. The
  one refusal is the **first** `MOVEA`, which arrived while the connect-time
  probe was still in flight and was correctly refused rather than served on an
  unverified address. That is not a fault: `ERR` is a liveness ack on this wire,
  the daemon does not stall on it, and the browser streams targets continuously,
  so the next one lands. Expect exactly one such refusal per connection.

## What the first proof could not see, and the two defects that hid there

**The rule-9 sweep above proved the mechanism, not the shipped path.** It
commanded every target over `ramabs/1` with its own socket client and
**`streamhost` was not running** — so `ram_abs.rs`, the daemon sink that
actually ships, sat entirely outside the proof boundary, and so did every
session boundary. Both proof runs used ONE session. That is invisible by
construction: the parts under test were the well-tested parts.

Re-proved at the shipping boundary — real daemon, real browser sessions over
WebTransport, sequential, one killed mid-stream with no clean close — two real
defects appeared immediately, neither of which any number of socket-client
repetitions could have found.

**1. Publishes accumulated in flight.** `kh_movea` issued on every target. The
daemon streams targets at pointer rates, and each nudge-publish injects a
relative event the guest consumes on its own schedule — so a second publish
issued before the first was consumed left BOTH deltas to land on top of the most
recent write, the read-back then disagreed and issued more. It ran away:
`gave up publishing 560,330 after 6 tries (guest holds 560,302)`, the first time
a browser drove it instead of one target at a time. Fixed by allowing **one
publish in flight**: a newer target supersedes an unconfirmed one (latest wins),
and `kh_tick` issues it once the wire is clear — and holds any deferred button
edge until the pointer is at the NEWEST target, not merely at some target.

**2. Verification could resolve against a stopped guest.** Stations launch
`-loadvm golden -S` and idle-auto-pause, so a stopped guest is a resting state,
not a corner. `kh_issue`'s paused branch writes the coordinate (correctly — it
is durable across the resume), but the tick would then read that write straight
back and call it convergence, and during the probe it would call it a **VERIFIED
address** — the same quiescence hole the read-back closes everywhere else, let
back in through the one path where the guest cannot act. Fixed by resolving
nothing while `!runstate_is_running()`: wait, without spending a try.

Neither defect was the reason the live cutover was rolled back. That was
[`STREAM-DEBUGGING.md`](STREAM-DEBUGGING.md) — an observation script holding the
station's QMP socket, which stalls the idle pauser and stops every session after
the first from negotiating, on **any** backend including `dbus-rel`, which builds
no sink at all. The live isolation compared this station *with* that observer
against a control *without* it.

## The paused seam: three defects behind one symptom

The reported regression was narrow — *a button edge issued while the guest is
stopped never acks* — and it was mine: a `kh_tick` runstate guard that conflated
**"do not resolve"** with **"do nothing"**. Ack-and-drop is scoped to "the guest
cannot possibly apply this", and a stopped guest is exactly that case, so a
deferred edge must still be released (with its `paused=1` reason) even though
verification must not resolve. Acking a verb the guest cannot possibly apply is
required; acking one you merely failed to land is a lie.

Releasing the edge in the stopped branch was necessary and **not sufficient**.
The acceptance test passed on that alone, and the build was still broken:

- **The stranded edge was a symptom.** `issued` survived a stop. `kh_movea`
  skips `kh_issue` while a publish is in flight — and `kh_arm` is only reached
  *through* `kh_issue`, so a stuck `issued` stopped the timer entirely and left
  nothing that could release anything. A stopped guest consumes no injected
  event, so nothing can be in flight across a stop: it is now cleared there, and
  `kh_movea` arms unconditionally so a target never waits on nothing.
- **A coordinate written while stopped was never published.** The paused branch
  writes and stops there; on resume the value matched what we wrote and the tick
  called that convergence — with the guest never having repainted, and anything
  it had queued before the stop landing *after* we declared success with nothing
  watching. Measured at the shipping boundary as a first session settling at
  **298,280 for a commanded 300,300**. A written-but-unpublished target is now
  re-published once the guest runs.

**Two lessons, and the second is the one that nearly shipped.** A test that
watches only the press passes a build whose release still hangs — `UP1` is the
half that leaves a button stuck down. And a test that asserts the *symptom* is
gone passes a build whose *mechanism* is still broken: `btn-paused.py` said PASS
while `btn-gap.py`, which pins the shape rather than the outcome, said the edge
was still stranded. The disagreement was the finding. Where they disagree,
believe the one that measures the mechanism.

Two of the three defects were only reachable through a stop/resume cycle, which
is a station's **resting** state — `-loadvm golden -S` plus idle-auto-pause — and
not a corner case at all.

### Harness trap that produced a false negative

A socket timeout raised inside a buffered `readline()` leaves the reader's
buffer unreliable, and it **does not raise again — it goes quiet**, so a verb
that did ack reads as "never acked" and the tool's fault reads as the device's.
Use timed reads with `select`/raw `recv` and assemble lines yourself; never
`makefile()` on a socket carrying a timeout. Note the bias: this failure mode
can only manufacture a false HANG, never a false ACK — so a PASS from such a
harness is still trustworthy, which is why the `btn-paused.py` PASS was
believable and still wrong for a different reason.

## The standard this leaves behind

- **A pointer proof must cross the boundary that ships.** Browser → daemon →
  sink → device → guest, multiple sequential sessions, at least one abandoned
  mid-stream. A socket client cannot see a session-lifetime defect at any
  repetition count.
- **Liveness is motion.** `videoWidth`, `readyState` and non-black percentage
  all pass on a stream that has stopped. Require media still arriving in a later
  window AND the guest's own coordinate landing where it was commanded.
- **Prove the mechanism, not the symptom.** A check that asserts the reported
  outcome is gone will pass a build whose cause is untouched.
- **Observe sparsely and never hold the monitor.** Connect, read four bytes,
  close. A 1 Hz screendump poller manufactures the failure it is testing for.

Re-proof on the shipped path, five sequential browser sessions, the third
SIGKILLed mid-stream with no WebTransport close:

```
session 1  target 300,300  negotiated, AU still flowing in window 2  guest coordinate 300,300
session 2  target 700,500  negotiated, AU still flowing              guest coordinate 700,500
session 3  target 150,620  ABANDONED mid-stream (SIGKILL)            guest coordinate 150,620
session 4  target 900,200  negotiated, AU still flowing              guest coordinate 900,200
session 5  target 500,400  negotiated, AU still flowing              guest coordinate 500,400
device: VERIFIED once, 0 give-ups, 0 re-issues, dropped=0 overflow=0 backend-down=0
```

and the framebuffer, sampled sparsely around one browser-driven move:
`226 pixels changed`, `cursor-locate check: OK cursor=900,200 want=900,200
err=+0,+0` at `--tol 1`, hotspot `(1,1)` — the same arrow hotspot measured
throughout.

## The glyph bank

`tests/cursor-banks/rhapsody.json` — four templates, hotspots `(1,1)` arrow,
`(3,3)` Bookmarks frame, `(6,1)` OmniWeb content, `(1,1)` a second arrow learned
over a different background. **Reuse it rather than learning a new one**: with a
known template set a `NOTFOUND` is evidence, and with a freshly learned one it is
a question about the templates. Bound to the golden re-baked 2026-08-23 at
1024x768 RGB:555/16 — a re-bake invalidates it. Usage, extension and how to read
`AMBIGUOUS`/`NOTFOUND`: `tests/cursor-banks/README.md`.

## Two traps worth keeping

- **`cursor-locate.py` rejects any placement that falls outside the frame**, so
  learning a template at a screen corner captures a *clipped* sprite, which then
  matches the full arrow everywhere and turns every later `find` into
  `AMBIGUOUS`. Learn templates only at fully-drawn positions; report the true
  corner with the sensor and a picture instead.
- **Learning the same glyph over two different backgrounds** yields two template
  ids that both match — harmless for position (they agree) but it reports as
  `AMBIGUOUS`. Build the bank incrementally and skip the learn when `find`
  already resolves the frame.

## The paused-clock hazard does not apply here, and it is worth saying why

The closed-loop stations run their engine on a `QEMU_CLOCK_VIRTUAL` window,
which does not tick while the guest is stopped — so a drain against a stopped
runstate loops forever. `rhapsody` also starts `-loadvm golden -S`, but **there
is no engine window**: `kh-ramabs` acts on the wire, and its read-back timer is
on `QEMU_CLOCK_REALTIME` with an explicit stopped-runstate branch that writes the
coordinate and waits rather than spinning. The hazard was never "the guest is
paused", it was "the engine's window is on the virtual clock".
