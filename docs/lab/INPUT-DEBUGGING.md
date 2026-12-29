# Debugging pointer input — read this before touching the input path

> **Pen taps registering as drags?** That was tap quantisation, and it shipped
> in 2026-08 — [PEN-TAP-PLAN.md](PEN-TAP-PLAN.md) is the record of the completed
> change (`spa/src/input/tapQuantiser.ts`), not pending work. Read it for the
> thresholds and the measurements behind them.

Input bugs in the gallery are reported as "it feels wrong", and the cause is
almost never where it feels like it is. This is the order to look, the tools
that answer each question, and the traps that have cost real sessions.

## Driving a live station without stopping it

**You do not have to take an exhibit off the air to drive it.** Every absolute
pointer backend — `ramabs`, `mgactl`, `artistctl` — reaches its guest over
`ptr.sock`, a QEMU *chardev* owned by the guest's own device and single-client
by design; each launcher says so in a comment, "SINGLE INJECTOR (BINDING)". The
running daemon is that one client, and a second `connect()` does not fail, it
**hangs with no HELLO**. Until 2026-09-14 the only way past that was
`systemctl stop streamhost@<x>`, re-running `qemu-streamhost.sh` by hand on the
same sockets, driving, recapturing, and starting the unit again — which is what
every scene change, pointer measurement and input-debugging session paid, with
the station dark throughout and a hand-rolled launcher running beside a live
golden.

The fix was not to hand out a second connection to the guest. **The daemon
already multiplexes** — N browser sessions and the Safari WebRTC fallback all
feed one `input::handle` pipeline and one `InputRouter`, which serialises onto
that single `ptr.sock` connection. So an agent becomes one more client of the
pipeline, never of the socket:

```bash
ssh lab 'python3 /data/vms/sandbox/<x>/repo/scripts/dev/station-drive.py os213 \
         --reason "curate the scene" --ttl 300 -- \
         move 400 300 click 400 300 key down type "dir"'
ssh lab '… station-drive.py os213 --who'     # who is driving, since when, until when
```

Because your records travel the browser's own path, everything the browser gets
applies to you too: the daemon-wide abs→rel bridge, `cseq` ordering, the carried
click position, per-tile key pacing, the button allowlist, the telemetry below.
A pointer you measure this way is the pointer a visitor has. That is the point
of the shape, and it is also its limit — see "what it does not cover".

**The drive lease.** Nothing is injected until the daemon grants one, and it is
deliberately unlike a wake lease:

- **It names a holder.** `--holder`, defaulting to `$KH_SESSION`; a request with
  no holder is refused. `--reason` is recorded with it.
- **One at a time.** A second driver is refused and *told who holds it and until
  when*, rather than quietly sharing the pointer — rule 8, "it exists" is not
  "it is mine".
- **It expires on its own**, clamped to 15 minutes. The daemon enforces the
  deadline and drops the client at it, so an agent that dies mid-drive does not
  leave a live exhibit held.
- **It is auditable while held**: `[drive] GRANTED/REFUSED/RELEASED/EXPIRED`
  lines in the station's journal, and a `drive-<tile>.lease.json` beside the
  socket that `--who` reads.

**It does not repeat the WakeLease trap.** `guest_wake.WakeLease` keeps a guest
awake by *adding a QMP client*, so an observer can itself cause the stall it is
watching for (below). A drive lease adds no client to anything: it holds the
daemon's own `idle::SessionGuard` — the same bookkeeping a browser session holds
— so the guest stays awake for the drive by being **counted**, not by being
poked.

**The fence is the filesystem, and the public plane is untouched.** The ingress
is a mode-0600 socket in a 0700 root-owned runtime directory: reachable only by
root on labhost, which is `ssh lab`, the one door. Root there could already stop
the unit and run the launcher by hand — **the capability is one root already
had; what is new is that using it no longer takes the station down.** Nothing in
`gate.py`, the invite roles, the anonymous budget or the walk-in fences changes,
and no visitor path reaches it. `SH_DRIVE_INGRESS=0` switches it off per
station.

**The lease fences other DRIVERS, not visitors.** It is exclusive against a
second agent, and deliberately not against the public: a visitor already on
`/os/<id>` keeps their session, and both of you then feed the same pipeline and
the same guest cursor. So you will fight each other for the pointer, and the
station's own telemetry cannot tell your records from theirs. Check
`labctl health <station>` for `Client sessions` before you take a lease on a
listed exhibit; a station with a visitor on it is one to leave alone, exactly as
it was before this existed.

**What it does not cover.** It drives a guest; it does not reconfigure one.
Anything that changes the **device set** or the launcher's arguments still needs
the stop-and-relaunch route, because `loadvm golden` requires the same device
set (rule 6). It is not a checkpoint tool either: driving a live station leaves
the scene changed until the next reset, and `checkpoint-guard recapture` is
still the only way to make a change survive one. And it proves nothing by
itself — the exit code says what was *sent*. **Rule 9 is unchanged: the
framebuffer is the only evidence the guest reacted.**

## Check this first: is the guest awake?

**A paused guest accepts every input event and reacts to none of them.** It is
the single most common cause of "input is dead" in this lab, and until
2026-08-24 nothing anywhere said so — QEMU's monitor acks `sendkey` on stopped
vCPUs, `input-send-event` returns `{"return": {}}`, and the screendump you take
afterwards shows a screen that never changed. That is indistinguishable from a
wedged guest, and it sent several 2026-08-23 investigations after the emulator
before anyone checked `query-status`.

streamhost idle-auto-pauses **every** station 60 s after its last browser
session (`SH_IDLE_PAUSE_SECS`; only `daybreak` opts out). So any tool driving a
station with no visitor attached is, by default, driving a frozen guest.

```bash
ssh lab 'labctl health <station>'      # "QEMU state: paused (idle-paused)"
```

### What the code now guarantees

**Input is a wake, and the wake is verified.** Nothing queues an event for
later — a click replayed seconds after it was made lands at a coordinate the
client has long since moved on from, and that is the same false evidence one
layer up. Instead:

| Plane | Behaviour |
|---|---|
| Browser session (`input::handle`) | `idle::wake_for_input()` runs before every record. One relaxed atomic load on a running guest; on a paused one it `cont`s and only then injects, so the event lands on a running guest at the point it was made. |
| Browser session, wake FAILS | The record is dropped and **said out loud**: `[idle] INPUT DROPPED (#n): guest is idle-auto-paused and the wake failed`. The reconciler retries `cont` every 5 s, so it self-heals. |
| `labctl type/key/sh/exec/mctl/shot/reset` | `common.ensure_running()` resumes **and verifies** with `query-status` (or `/proc` state, on the SIGSTOP stations). A guest that will not wake is **exit 4** with a message naming the pause — never a silent fall-through. |
| `scripts/dev/qmp-type.py` | Wakes + verifies before the first key, and asserts the guest is *still* running after the last one, so the screendump it prints cannot be a picture of a guest that missed half the sequence. |
| `scripts/dev/station-click.py` | The ABSOLUTE-pointer sibling of `qmp-type.py`: clicks or parks the pointer at framebuffer coordinates you read off a screendump, holding the lease for the whole sequence. Born 2026-09-24, when three raw `input-send-event` clicks in a row were swallowed by an idle-paused `win2000` and the screendump afterwards looked exactly like a missed click. Use it instead of hand-rolled QMP whenever the guest's mouse is a usb-tablet (where HMP `mouse_move` is relative, or a no-op). |
| Anything else you write | `scripts/lib/guest_wake.py` — `wake()`, `assert_running()`, `WakeLease` / `hold_lease()`. Use it. |

### The folklore this replaced

The workaround passed between agents during the 2026-08-23 wave was:

> send `cont` and your input events back-to-back on ONE QMP connection, because
> a separate `cont` followed by a separate call still loses the race

That was a real race, and it is now **fixed rather than dodged**. The daemon
re-asserts a believed pause every 60 s (`HEAL_EVERY`), which with zero sessions
landed in the *middle* of a driver's sequence and swallowed everything after it.
A driver now takes a **wake lease** — it touches
`/run/streamhost/wake/<station>.lease` (`SH_WAKE_LEASE`) while it is driving, and
the reconciler treats a fresh mtime exactly like a live visitor: it neither
pauses nor re-asserts a pause under it. `labctl` takes the lease for the
lifetime of the command and **the machine sleeps again about 30 s after it ends**
(`TAIL_SECS`; time for "type, wait a moment, take a picture"). If you start
something in the guest and wait longer than that, keep the command running or hold
a lease of your own, or the guest stands still meanwhile. A lease somebody else
holds is left as it is. `guest_wake.WakeLease` is the context manager for
everything else.

The lease is mtime-based on purpose. A driver that dies leaves a lease that
expires by itself (`LEASE_TTL`, 90 s), so the worst case is one station running
90 s longer than it had to — **idle auto-pause is not weakened**, which matters:
it is worth about 10% of a core per station, continuously.

## The idle-pause trap on an x11warp probe, and driving a GUI wizard through it

The wake-lease machinery above covers the daemon's own input paths
(`labctl`, `qmp-type.py`) because they call `guest_wake` themselves. A raw
X11 probe against an x11warp station's loopback forward does **not**, and it
fails differently: **a paused guest answers no TCP at all.** The forward is
alive, but the guest's own X server sits inside frozen vCPUs, so the connect
either hangs or the browser's own X client reports "stopped working" — not a
refusal, not an auth error, just silence. That reads exactly like a dead X
server or a wrong port, and it is neither: it is the same idle-auto-pause every
station gets 60 s after its last visitor. The daemon says so in its own log the
moment a driven input wakes it back up:

```
[idle] driver active but guest paused -> resumed
```

**Probe it awake, don't guess.** Either hold a `guest_wake.WakeLease` for the
duration (`scripts/dev/x11warp-probe.py --station <id> ...` does this
automatically whenever `--click` is given, because that is the QMP half that
knows the station name; the bare X11 warp+readback half has no station
concept and connects regardless of pause state, which is exactly why a
mismatch there can mean "paused", not "pointer broken" — check `labctl health
<id>` first), or keep a real `/os/<id>` browser tab open in another window so
streamhost never lets the guest go idle while you work it. `labctl health
<station>` reporting `QEMU state: paused (idle-paused)` is the tell.

## The pointer of an x11warp station trails or stops

Two causes that look the same to a visitor. Tell them apart before touching the guest.

- **The connection.** `rtt_ms` and `path_rtt_ms` in `vitals.db` are high for every open
  station at the same time. At home the round trip is 13 ms. On 2026-12-29 it was 50-100 ms
  while large files were copied from labhost to the M5 without a speed limit.
- **A packet left in the guest's network card.** The pointer stands for 1 to 1.7 seconds,
  then jumps. Clone the station and run
  `scripts/dev/x11warp-lag.py --display 127.0.0.1:<n>`: it prints every stall. Linux's 8390
  driver acknowledges the receive interrupt after it has emptied the ring. A packet that
  comes between the two steps stays there without an interrupt until the next one, and
  slirp waits 1.5 s before it sends again. It hits `ne2k_pci` and `ne2k_isa` guests on
  slirp most. From museum build 6 on the QEMU device looks at the ring again 1 ms after
  such an acknowledge. No checkpoint has to be taken again for it.

## Driving a keyboard-only guest's GUI wizard: warp, read back, then click

Several install-time wizards (an ICQ client's server-address dialog, a
network-settings applet) live behind a form a visitor would normally click
into, and the exhibit or the guest has no working absolute pointer of its own
— that is *why* it needs driving instead of just typing. The technique three
waves independently reinvented (each earning its own ruff pass on a slightly
different copy — see `scripts/dev/x11warp-probe.py`'s header for the exact
commits) is:

1. **Warp** the X pointer to the widget's coordinates (`XWarpPointer`) over
   the raw X11 wire against the station's loopback forward.
2. **Read it back** (`XQueryPointer`) and confirm the guest's own X server
   agrees — a warp that silently failed (auth, a stale connection, the guest
   still paused) must never be followed by a click aimed at nothing.
3. **Only then** send a **button-only** QMP `input-send-event` (press,
   release — no motion in the same event) so the click lands exactly where
   the confirmed warp put the pointer, through the same PS/2 path every other
   click on the station uses.

```
python3 scripts/dev/x11warp-probe.py --display 127.0.0.1:84 \
  --warp 220,140 --click --qmp /data/vms/streamhost/stations/<id>/qmp.sock \
  --station <id> --shot
```

This is the general form of the "confirmed position is not a held position"
property discussed below for `sunos414`'s production sink — the probe gets the
weaker, sufficient guarantee (warp, confirm, click, all inside one short
synchronous script) rather than the sink's continuous exclusion, which is
correct for a one-shot install driver and would be wrong for live production
input. `--shot` closes the loop with a `labctl shot`: a readback matching the
warp target is not proof the cursor is *visible* there (rule 9 — the
framebuffer is the only proof a guest reacted).

## Input on the WebRTC fallback (Safari 17, Firefox-Android)

A browser with no WebTransport or WebCodecs takes the native-decoder WebRTC
fallback, and its input travels a different CARRIER from every other station —
two WebRTC DataChannels through the Pion bridge to a per-tile daemon socket, not
QUIC. The RECORDS are identical (same `inputWire.ts` encoders, same
`input::handle`), so everything below about pointer paths, the button allowlist
and pacing applies unchanged once a record reaches the daemon. When a fallback
session streams video but eats input, debug the carrier first:
`docs/lab/STREAM-DEBUGGING.md` ("A walk-in fallback session that streams video
but eats input") and `docs/WEBRTC-PLATFORM.md` §Input path (the `webrtc-input`
rows and the ticket rule).

## Is this the live station, or a walk-in clone?

The landing page (`/`) hands a stranger a private CLONE of one of three stations
(`win311`, `os2warp`, `rhapsody`) — not the exhibit at `/os/<id>`. A complaint
that names only the OS ("the cursor is not moving on Rhapsody") does not say
which plane it came from, and the fix lives somewhere different for each. So
establish the plane before reading any code: the clone is a separate guest, a
separate daemon and a separate log.

| | live station | walk-in clone |
|---|---|---|
| guest dir | `/data/vms/streamhost/stations/<id>/` | `/data/vms/walkin/walkin-<id>-<n>/` |
| daemon log | `journalctl -u streamhost@<id>` | `/data/vms/walkin/walkin-<id>-<n>/streamhost.log` |
| drive ingress | `drive-<id>.sock` | `drive-walkin-<id>-<n>.sock` |

**A walk-in bug does not reproduce on the LAN origin, and the e2e README will
send you there.** `scripts/e2e/README.md` says `GALLERY_URL` must be the lab's
INTERNAL address — correct for a station probe, and exactly wrong here: the
walk-in PLANE (broker + auth) only runs behind the PUBLIC listener
(`spa/src/landing/heroAudience.ts`), so on the LAN origin `/walkin/state` never
reaches a broker, `walkinPlaneAvailable` is false, and `/grid` renders the plain
grid with no hero at all. Measured 2026-09-15: zero station chips and no
`.landing-stage` in the DOM on the LAN origin; the hero renders and claims real
pool clones on the public one. A probe pointed at the LAN origin reports "no
walk-in" and that is a fact about the ORIGIN, not about the station.

**A clone can run the station's BINARY with the station's CONFIGURATION
missing**, and it then fails as a symptom in a different subsystem. The walk-in
broker derives a clone's command line by READING the station launcher, so
anything that launcher puts in the ENVIRONMENT rather than the argv must be
carried on purpose. rhapsody's `export KH_I8259_LENIENT_CASCADE=1` was not, so
clones ran the station's own patched QEMU with the patch off, wedged the master
PIC with ISR2 in service, and lost IRQ12 — the PS/2 mouse — while the guest went
on running happily on the master's timer.

`info pic` is the cheap check whenever a guest is plainly alive but takes no
mouse or keyboard: a stuck `isr` on the master with interrupts sitting pending
in the slave's `irr` is not an input bug at all. And compare the emulator's real
environment against its launcher's before believing anything else —
`tr '\0' '\n' < /proc/<qemu-pid>/environ`.

**The one number that splits the problem** is the router counter both planes
print every 10 s:

```
[input-router] ramabs accepted=N coalesced=0 dropped=0 overflow=0 backend-down=0
```

`accepted` counts records that reached the sink, and it counts them on either
plane. Drive the pointer and read it again: if it does NOT move, the records
never arrived and the fault is in the SPA or the carrier; if it moves and the
cursor does not, the fault is below the router — the sink, the control object or
the guest. `scripts/dev/station-drive.py <tile>` drives either plane through the
same pipeline the browser feeds without stealing the single injector, and a
clone answers to its clone id (`station-drive.py walkin-rhapsody-12 …`).

**Expect a burst of refusals at clone startup, and do not chase them.** A pool
member is built `-loadvm golden -S` and stays PAUSED until a visitor claims it,
while its daemon connects to the pointer control object immediately. On a
backend that verifies itself against guest RAM (`ramabs`), verification cannot
resolve against a stopped guest *by design* — `kh_tick` returns early while
`!runstate_is_running()`, so a try is not even spent — so the daemon's
connect-time reset batch is refused and EVERY clone's log opens with exactly:

```
[ramabs] connected, HELLO verified .../ptr.sock
[ramabs] control object replied 1 ERR unverified-address
[ramabs] control object replied 2 ERR unverified-address
[ramabs] control object replied 3 ERR unverified-address
[ramabs] control object replied 4 ERR unverified-address
```

That is the fail-closed path working, not a fault. Verification completes about
0.2 s after the visitor's claim resumes the guest — measured on a rhapsody clone
at 0.20 s even after the member had sat paused for 240 s — and the pointer works
from there. The walk-in plane cannot prime this the way it primes ARP
(`clone.prime_network()`), because `warm.py` holds an explicit invariant that
priming must finish BEFORE `spawn_daemon()`: priming is a long QMP hold and
QEMU's QMP chardev serves one monitor at a time.

## The trap that costs the most: which code path is this?

A press arrives on **one of three** paths, and the choice is not made by the
visitor's hardware:

| Input | Path | Where |
|---|---|---|
| Mouse | mouse/pen branch | `useStreamInput.onDown` else-branch |
| **Stylus (S-Pen)** | **mouse/pen branch** | same — `pointerType` is `'pen'` |
| Finger | touch recognizer | `useTouchGestures` → `input/touchGestures` |
| Finger/pen on a PHONE exhibit | touch recognizer | `touchExhibit` is true |

`touchExhibit` (formerly the badly-named `isTouch`) means **the exhibit is a
touchscreen device** — android, postmarketOS, Sailfish — *not* that the visitor
is on one. For that, `env.isTouchDevice()` is the real device check. The two
names are one letter apart in meaning and opposite in effect.

**A finger then takes one of TWO models**, `useTouchControl.trackpadMode`: the
trackpad (a tap clicks a virtual cursor, a drag glides it with no button held)
or direct (press and release under the finger). A touch device starts every abs
station on the trackpad, and a finger contact puts it back there
(`input/pointerModeAuto`). The exception is a device drawing whose picture IS
the touchscreen (`touch: 'stream'`, the hpm477 panel): `directTouch` keeps it
direct. Without that, a phone's tap on the M477's Copy clicked the panel's
centre and a swipe never pressed (2026-12-20) — while a desktop mouse, which is
always direct, worked. "Mouse works, finger does nothing" → check the model first.

**The 3D museum uses the same model.** `museum/Seat.tsx` runs `useTouchControl` for the
machine one sits at, and `museum/seatInput.ts` feeds it. The differences: a drag that begins
beside the screen moves the cursor too, a tap there still gets up (or opens the keyboard),
the finger-to-guest scale is measured on the glass (`hall.pageOf`), and `SeatCursor.tsx`
draws the crosshair. The printer and the Nokia 9300 are touched directly.

**A stylus on a desktop exhibit therefore does NOT reach the touch recognizer.**
Two fixes were shipped to that recognizer on 2026-08-05 and changed nothing on
win311/IRIX, because the pen was never running that code. Tap quantisation lives
in `input/touchGestures.createTapQuantiser()` precisely so both paths can share
it; the stylus path drives its own instance through `input/penContact.ts`.

## "The pointer is perfect but clicks are wrong" — check the button allowlist

A sink can route MOTION and not route BUTTONS, and the symptom looks like
anything except that. `apply_move_abs` hands motion to whatever router exists,
unconditionally; the type=2 button branch only routes to a sink named in
`InputRouter::routes_buttons`. A backend missing from that list therefore gets
its moves through the sink's ordered queue and its clicks around it, straight
down the classic D-Bus PS/2 path — **two injectors on one guest pointer**.

The press then fires immediately, while the sink is still walking the cursor to
the point the click was aimed at (`ptr-move-step` at a time, one engine window
each). The guest sees **press-at-A, motion, release-at-B: a drag.** Links and
toolbar buttons tolerate that often enough to look healthy; an HTML form field
never takes keyboard focus from it.

**So it is reported as a keyboard bug.** aix432, 2026-08-30: "Netscape suddenly
stopped reacting to keyboard input, terminal text entry still works". Nothing
was wrong with the key path — QMP `sendkey` proved F10, Esc, Tab and Alt-F all
reached Netscape, and text typed straight into the Find dialog fine. What no
click could do any more was give a form field focus.

**The one-line check**, before anything else, on a station whose sink traces:

```sh
ssh lab 'journalctl -u streamhost@<station> --since "-1h" \
  | grep "\-trace\] tx" | sed "s/.*tx [0-9]* //" | awk "{print \$1}" | sort | uniq -c'
```

Motion verbs and no button verbs, while `[input] class stream tag=2
(mouse-button)` appears in the same log, is this bug and nothing else.
`routes_buttons_invariant_every_pointer_sink_takes_its_edges` now fails the
build for the next sink that forgets.

## The button verbs ARE there and the keyboard is still "broken" — suspect the CHECKPOINT

The section above ends "and nothing else". That was too strong, and aix432 cost
a second afternoon proving it: on 2026-08-31 the same station produced the same
operator sentence — "keyboard entry into Netscape is broken after a golden
restore" — with the button verbs present, acked, and reaching the guest. The
wire was clean. What was wrong was baked into the golden.

**The discriminator ladder**, cheapest first, and it is short:

1. **Type into a chrome widget** — a URL bar, a menu, a modal dialog. If the
   characters appear, the keys reach the app and the whole input plane is
   exonerated in one step.
2. **Click the CONTENT area, then press the app's menu key** (F10 in Netscape 4).
   No menu means the keys are no longer reaching the app AT ALL, and the thing
   that stopped them was the click — not the key path, not the sink, not the
   scancode set.
3. **Restore the PREVIOUS checkpoint into a sandbox clone and repeat.**
   `checkpoint-guard` keeps a verified byte copy of every checkpoint it replaces
   (`<disk>.cpg-bak-<stamp>`), which makes this a five-minute experiment: same
   launcher, same device set, same binaries, one variable. If the old checkpoint
   works, a RECAPTURE is the regression and no code change can fix it.

**Why a click can destroy keyboard focus and a picture cannot show it.** The
pointer converged, the click landed at the right pixel — the page's own submit
button visibly depressed while the edge was held — and the app still stopped
taking keys. Keyboard focus is X-server and toolkit state, not pixels; a
screenshot of a restored guest can look perfect and be unusable. That is the
same lesson `sunos414` taught from the other side (`SetInput: select` swallowed
every keystroke on a golden in which no window had ever been clicked), and it is
why [`checkpoint-guard`](checkpoint-guard.md)'s restore proof — "the framebuffer
moved and came back" — is not an acceptance test for an exhibit.

**Never conclude "typing works" from a chrome widget.** The 2026-08-30
investigation typed `khtest` into Netscape's Find dialog, saw it land, and
declared the key path innocent. It was innocent. The exhibit was still broken,
because the thing a visitor types into is a form field in the PAGE, and that is
a different widget under a different focus owner. Prove the widget the operator
named.

### A confirmed position is not a held one — the general property

Routing the edge to the sink is one way to make a click atomic with its
position. It is not the only one, and the fleet now has a second: `sunos414`'s
`x11warp` sink CANNOT inject an edge at all (its X server has no XTEST), so it
warps, reads the position back with `XQueryPointer`, and only then lets the edge
go down the D-Bus PS/2 path.

**A readback on its own does not buy atomicity.** Between the confirming query
and the moment the edge lands, nothing holds the pointer: a concurrent
`apply_move_abs` can be applied in that window, and the confirmation was true
when taken and false when the edge arrived — a click at the wrong place through
a check that passed. Retrying the confirmation does not help; retrying a stale
truth just re-confirms it faster. What the retry covers is a warp that has not
landed **yet**, which is a different failure.

So the question to ask of any two-channel pointer is not "did you verify?" but
**"what excludes a concurrent motion apply for the duration of confirm ->
inject?"** On `sunos414` there is a real answer: under `x11warp` the worker ARMS
on a confirmed readback and stops draining its move slot entirely until
`input.rs` signals `edge_done()` after the injection returns (bounded at 600 ms,
counted and logged if it expires). Moves keep arriving and keep updating browser
truth; they are simply not APPLIED. A sink that verifies without HOLDING has
documentation, not a guarantee.

**But be precise about what that rests on, because it is not enforced.** The
hold excludes a second motion only because motion reaches this guest through
exactly one path. Today that is true for a checkable reason —
`apply_move_abs` returns immediately after `router.try_move(...)` whenever a
router exists, so a routed station never reaches the D-Bus injection at all (on
`sunos414` that also means there is NO relative fallback: a `BackendDown` move is
dropped and counted, and the pointer stops until the guest's X server is back).
What is *not* true is that anything checks this. **Nothing in the code asserts
"no other component may move this guest's pointer."** The single-injector rule is
a convention enforced by launcher discipline and review, and every one of these
would break the exclusion silently, with the armed window still dutifully armed:

- a second sink, or a resume/reconnect path that re-homes the pointer by its own
  route rather than through the sink's queue;
- a `labctl` pointer helper, a QMP `input-send-event` / `mouse_move`, or an
  install-phase driver aimed at a live station;
- a future fallback that reroutes motion to D-Bus when the primary sink is down
  — the most likely one, because it looks like an improvement.

The failure mode is the worst kind: nothing errors, the confirmation still
passes, and the click simply lands somewhere else, occasionally. **If you add a
motion path to a station whose sink declares `VerifiedWarp`, the declaration
becomes false and no test will tell you** — the discharge table records a claim,
not a proof (see its own comment).

**Which is why the obvious repair is forbidden.** `sunos414` has no fallback: when
its X server is down the move is dropped and the pointer stops until X returns
(`on-backend-down=motion-stops` in its STAT, stated so nobody has to infer it
from a rising `backend-down` counter). Adding "reroute motion to D-Bus while the
sink is down" is the single most likely way anyone breaks the exclusion, because
it reads as an improvement. Weigh the two failures: **a pointer that visibly
stops is diagnosable in seconds; a click that occasionally lands in the wrong
place on a station reporting itself healthy is the failure this machinery exists
to prevent.** The worse-looking behaviour is the safer one. A safe version would
have to engage only when the sink is down AND no edge is armed, with an explicit
handoff rather than two live movers — a deliberate design, not a patch.

**The same loop has a second consumer, with the edge on a different wire.**
`amix` (host-native FS-UAE, `SH_INPUT_BACKEND=x11test` with
`SH_X11TEST_MOTION=warp`) reaches its AMIX X11R4 server the same way — a
loopback-only slirp redirect, WarpPointer, QueryPointer — but its buttons and
keys ride XTEST into the host Xvfb, because FS-UAE has no D-Bus edge path. The
exclusion is unchanged: the `x11test` pacer holds each button edge on the warp
sink's gate (`x11_warp::wait_settled`), injects, flushes, then `edge_done()`.
The single-injector rule is the same too, and easier to break there: an
`xdotool mousemove` on the station's Xvfb IS a second mover (FS-UAE turns host
motion into accelerated relative deltas the guest applies), so hand-driving the
live display invalidates the readback. See
[`../guests/amix.md`](../guests/amix.md).

And be precise about what a success means. An ack can report ACCEPTANCE or
APPLICATION and they are not the same claim: on the mgactl wire `MOVEA` acks in
~100-200 us (accepted) while `DOWN1`/`UP1` acked at 5637 us and 35559 us,
because an edge acks when it **applies**. A sink that hands its edge to a
channel it does not own can only witness the handoff. Its telemetry must say so
rather than let a reader assume the stronger claim.

## Where a guest RIGHT button is allowed to come from

Three gestures legitimately produce one, and `input/penRightClick.contextMenuAction`
is the pure decision that guards two of those. Anything else reaching the guest
as button 2 is a bug. The last two rows are the ones that must produce nothing
extra:

| Gesture | Route | Result |
|---|---|---|
| ⊕ **Right-click badge**, then tap | `TouchControlBadge` → `recognizer.setArm` | one-shot right press/release, and it can be press-DRAG-released |
| **S-Pen barrel** during a contact (≤ `BARREL_WINDOW_MS`, 250 ms) | native `contextmenu`, `pointerType: 'pen'` | `'convert'` — the live contact becomes a right-button HOLD, released on lift |
| **S-Pen barrel** with the tip off the glass | native `contextmenu`, `pointerType: 'pen'`, nothing held | `'synth'` — a standalone right-click, held `rightHoldMs()` so Motif/CDE actually posts its menu |
| **Finger long-press** | native `contextmenu`, `pointerType: 'touch'` | `'ignore'` — nothing goes to the guest |
| Real **mouse** right-click | pointerdown(button 2); the `contextmenu` that follows is de-duped within `RIGHT_SUPPRESS_MS` | one right-click, never two |

**`pointerType` is read FIRST, and this is why.** `heldContact` in that function
is `penDownBtn.size > 0` in the caller, and a **finger contact is not in
`penDownBtn`** — the touch recognizer owns it. So a finger long-press used to
look identical to a hovering pen (`heldContact === false`), take the `'synth'`
shortcut *before* the 250 ms barrel gate was consulted, and inject a right-click
on top of the left button the recognizer was still holding — the guest saw
buttons 1+3 at once. Reported on Android at `/os/rhapsody` and fixed 2026-08-24
by giving the function the event's own `pointerType`. Do not re-derive the
pointer kind from the absence of a tracked contact; the two are not the same
question.

**The arm badge is the only touch route to a right button, deliberately.** A
gesture the OS also owns cannot be borrowed for a guest button without stealing
it from the OS, and a long-press is the OS's.

## Four telemetry sources, cheapest first

**0. `ptr` pointer telemetry — the raw event stream, PUSHED.** The UI records
every pointer event (plus `contextmenu`/`auxclick`) and posts it to `/clientlog`
every ~2 s, so a reproduction is captured with the phone in a pocket and the tab
in the background. Decode it into gestures:

```bash
ssh lab 'python3 /data/vms/streamhost/serve/pen-trace.py --since-min 15'
ssh lab 'python3 .../pen-trace.py --session ab12cd34 --moves'
#   131704  down      btn=1 pt=p (188,283)
#   132303  ctxmenu   btn=0 pt=p (187,283)  +599 ms into a live contact
```

Four things it is built to show, each of which cost a round of fixes to learn:

- **`pt=` on a contextmenu — read this before the timing.** `p` is a pen, `t` is
  a finger, `-` is a UA that dispatched a plain MouseEvent. Chrome-Android tags
  these events with the originating pointer's type, and a finger has no barrel
  button, so `pt=t` on a `ctxmenu` row means the OS long-press and nothing else.
- **A contextmenu's real delay** into its contact, once `pt` says it is a pen:
  ~0 ms is the S-Pen barrel, ~600 ms is Android's long-press. The event's own
  `timeStamp` cannot tell them apart, because Chrome copies the originating
  pointerdown's stamp onto the synthesized event.
- An **ORPHAN** — motion carrying a button with no pointerdown, i.e. Android ate
  the press.
- **no-lift** — a contact never released, which is where a stuck guest button
  begins.

Source: `spa/src/input/pointerRecorder.ts`, armed by default while the pen work
is open; `?penrec=0` opts out. Its in-memory rings are still readable live with
`penRecorderDump()` through the operator eval plane — that path stays for poking
at a running tab, but it needs a FOREGROUND tab to answer its poll, which is
exactly what the push removes.

Mouse rows are dropped by default; for the relative-pointer bridge add
`?ptrrec=1` (or `window.__osgPtrRec = true`): mouse rows are kept and every
absolute move datagram adds a `w` row — the mapped guest point and the wire
`cseq`, which joins row-for-row with the daemon's `[input-tel rel] cseq=`
lines under `SH_INPUT_TELEMETRY=2` (`pen-trace.py --moves` prints both).

## Three further telemetry sources, cheapest first

**1. `pen-tap` / `drag-tel` / `hover-tel` in the client log.** No setup — the UI
already writes these. This answers "what did the browser see and decide?".

```bash
ssh lab 'grep pen-tap /data/vms/streamhost/serve/clientlog.jsonl | tail -20'
#   {"btn":0,"dbl":true,"x":223,"y":183}   <- dbl:true = a double-tap was RECOGNISED
```

`drag-tel` is one line per press/release with `from`/`to`/`bbox` (raw pointer
coords, before quantisation), `raw` (samples seen) and `fwd` (samples actually
sent). **`fwd=0` with `bbox=null` means the tap was clean** — the wobble was
swallowed, which is what a tap should look like. Uploads are batched ~5 s, so a
script must wait before reading.

**2. `SH_INPUT_TELEMETRY=1` on a station.** This answers "what did the DAEMON
receive?", which is the only way to prove a client fix reached the wire.

```bash
ssh lab 'mkdir -p /etc/systemd/system/streamhost@<tile>.service.d
  printf "[Service]\nEnvironment=SH_INPUT_TELEMETRY=1\n" \
    > /etc/systemd/system/streamhost@<tile>.service.d/input-telemetry.conf
  systemctl daemon-reload && systemctl restart streamhost@<tile>'
ssh lab 'journalctl -u streamhost@<tile> -f | grep input-tel'
#   [input-tel BTN win311] DOWN btn=0 mask=0x01 atMove=11
```

A double-tap should show **four** button lines, and the `atMove` counter is the
thing to read: **each click's own DOWN and UP must share one `atMove`.** If it
advances inside a click, the guest cursor moved while the button was held — that
is a drag, not a click, and no double-click can come of it. One move between the
two clicks (the second press's reposition) is expected.

```
DOWN atMove=4244  UP 4244   DOWN 4245  UP 4245     <- healthy
DOWN atMove=4064  UP 4065   DOWN 4065  UP 4067     <- cursor moving mid-click
```

**Remove the drop-in when you are done.**

**3. The framebuffer.** `labctl shot <tile>` is the only thing that proves the
guest ACTED. A click that reaches the daemon and does nothing visible is still a
failure.

## The corner teleport: `ABS->REL recv=(0,0)` with a button

On a **relative-pointer station** (`PTR rel` — the daemon converts an absolute
target into PS/2 deltas), one line in the daemon log settles an entire class of
"the cursor jumped to the top-left corner" report. Turn it on with
`SH_DEBUG_INPUT=1` alongside the telemetry drop-in above:

```
[input-tel BTN rhapsody] DOWN btn=0 mask=0x01 atMove=97
[input]                  ABS->REL recv=(0,0) off=(0,0) scale=2.09 -> target=(0,0)
[input-tel rel]          rehome pin=4280 target=(0,0)
[input-tel BTN rhapsody] UP btn=0 mask=0x00 atMove=184
```

**Read it as: the CLIENT SENT (0,0).** The daemon did not decide to go to the
corner — it was told to, and the `rehome pin` line is the consequence, not the
cause. Nothing on the daemon side is implicated: the bridge honoured a target it
was given. Two things this log rules out, both of which cost a wrong theory once:

* **It is not "the tap was the first motion".** `atMove=97` says 97 move samples
  had already been delivered. The glide worked.
* **It is not the rel-bridge triggers.** `SH_REL_PACED`, `SH_REL_HOME_ON`,
  `SH_REL_QUANTUM` and `SH_POINTER` were all unset — the daemon was on defaults.

**Where a client-sent (0,0) comes from.** A button record carries the position
the edge happens at (see `spa/src/three/streamClient/inputWire.ts`), and a caller
that gives no position gets the client's last absolute one substituted. A rel
station ships every sample as a type-4 RelMotion and **never sends an absolute
position at all**, so that cache stays empty for the whole session — and an empty
cache used to read as the literal corner. `input/trackpad.ts` omits a rel
station's button coordinates on purpose; the omission was being undone one layer
below it. The fix is that an unknown position is now written as a **3-byte button
record** (type, button, down — no point, no `cseq`), which `input.rs` case 2
applies no position from, because it takes a carried point only from a record of
11 bytes or more.

So the signature is worth memorising in both directions:

| On the wire | Means |
|---|---|
| button record, 11 bytes, `x=0 y=0`, on a **rel** station | a fabricated position — the corner teleport |
| button record, 3 bytes | "click where the guest's own cursor is" — correct on a rel station |
| button record, 11 bytes, `x,y` = the sprite | correct on an **abs** station |

It fires **once** per reload or resume, not on every tap, and that is diagnostic
too: after the first one the daemon's `last_abs` IS (0,0), so the next button at
(0,0) is suppressed as a no-op move and nothing further jumps.

**Sniffing the client half.** The daemon log says what arrived; to see what the
browser sent, patch `WritableStreamDefaultWriter.prototype.write` in a Playwright
`addInitScript` before any app code runs and record every chunk. Reliable input
records arrive length-prefixed (`u16` LE, then the self-describing record), and
datagrams arrive raw, so one hook catches moves and buttons alike. Drive the
gesture with `Input.dispatchTouchEvent` over CDP — and **dismiss the touch
coachmark first** (`Got it`), or it swallows every contact and the probe reports
a silent wire.

## When a station "freezes": is it even the input plane?

Run `scripts/dev/input-wedge-repro/` FIRST. It drives keys straight into QEMU
over QMP on an isolated clone, so streamhost is not in the loop: a wedge there
is the guest or the emulator, and a clean run means the fault is above QEMU.

**Probe input LIVENESS, not framebuffer motion.** A station whose picture stops
changing is ambiguous — a game can legitimately stop animating, and reading a
static framebuffer as "the freeze" is what sent the 2026-08-17 win311
investigation through four wrong theories. The probe is Ctrl+Esc, which
Windows 3.x handles BELOW the focused app (it opens the Task List) and so
repaints even when a 16-bit app is wedged. Repaint = input alive.

```bash
NS=w311frz-a1 bash scripts/dev/input-wedge-repro/clone-setup.sh   # on labhost
/data/vms/sandbox/w311frz-a1/launch.sh
python3 keywedge.py --key left            # reproduces in ~6 s / ~44 key edges
python3 keywedge.py --key a --edges 200   # CONTROL: survives (not volume)
python3 keywedge.py --idle                # CONTROL: survives (not elapsed time)
```

The win311 result was root-caused on 2026-08-17: the guest ends up running with
the CPU interrupt flag clear, so timer and keyboard IRQs sit pending forever and
the WHOLE guest stops (the Clock stops too, not just the app). Full report,
evidence and the eleven hypotheses it killed:
[`win311-interrupts-disabled-freeze.md`](win311-interrupts-disabled-freeze.md).

Use `clockprobe.py` when a station has a clock visible: a passive probe beats an
injected one, because Ctrl+Esc cannot distinguish "input is dead" from "Windows
is dead" — it needs input to work in order to answer.

## Reproducing without the hardware

For a REAL stylus there is no substitute for the device: inject
`tests/e2e-live/pen-recorder.eval.js` into the live tab through the operator
eval plane (it works from a phone — an admin passkey session authenticates the
command poll, so no console is needed) and read the raw event stream back.

`tests/e2e-live/pen-doubletap-probe.mjs` drives a synthetic **pen** double-tap
through the deployed client — the real bundle, the real wire, the real guest:

```bash
cd tests/e2e-live
node pen-doubletap-probe.mjs "Windows 3.11" 218 178      # display name, guest x y
PROBE_GAP_MS=180 PROBE_OFFSET_PX=5 node pen-doubletap-probe.mjs ...
```

It emulates a touch context, opens the station the way the live suites do (click the
`.os-card`), and dispatches `PointerEvent`s with `pointerType: 'pen'`. Caveat
worth keeping in mind: a synthetic pen is not a real one. It reproduced the
transport behaviour faithfully but not the exact wobble/timing distribution of a
hand-held stylus, so a green probe is necessary, not sufficient.

## A letterboxed MAME-native station: the offset nobody reads

A MAME-native station publishes the fleet surface (usually 1024x768) and lets
MAME letterbox the guest's raster inside it at an integer scale. `macsys1`'s
Mac 128K is 512x342, drawn 2x as **1024x684 with a 42 px black band top and
bottom** — so the guest's own (0,0) is published **(0,42)**, and the bottom
84 px of the module's coordinate space addresses nothing at all. An open-loop
`MOVEA` homes by slamming into the corner *its belief* calls the origin, which
is published y=0, so every landing sits 42 px below where the visitor pointed.
`apple2e` (560x192) and `fmtowns` have the same shape.

**`stream.pointer.offset` in the registry row does not fix this, because
nothing reads it.** Grep before you spend an afternoon on it: the field is
written by the scaffolder (`scripts/stations_registry/scaffold.py`) and
consumed by no daemon, no SPA module and no launcher. The daemon's own
`--cursor-off-x/y` / `--cursor-scale` are real, but they are applied only on
the D-Bus paths (`input.rs`); a routed backend — `mamesock` included — hands
`InputRouter::try_move` the browser's surface pixel and `mame_sock.rs` puts
that number straight on the wire as `MOVEA x y`.

The control that DOES exist is in the module, and it is explicit:
`MAME_CTL_ABS_RECT=x,y,w,h` (the published rectangle the raster occupies) with
`MAME_CTL_ABS_GEOM=WxH` (the raster's size in guest px). See
`mame-ctlsock-abs-ram.patch` and `streamhost/stations/macsys1/station.env.fixture`.

## Finding the pointer in a frame, without a human looking at it

`scripts/dev/cursor-locate.py` turns a framebuffer capture into pointer
coordinates. Rule 9 says the framebuffer is the only proof a guest reacted, and
that rule is expensive the moment a check needs more than a handful of frames —
so this makes "where is the cursor" a command rather than an eyeball.

```bash
python3 scripts/dev/cursor-locate.py learn a.ppm b.ppm      # two frames, cursor moved
python3 scripts/dev/cursor-locate.py find  frame.ppm        # -> "x y glyph-id"
python3 scripts/dev/cursor-locate.py track *.ppm            # -> CSV
python3 scripts/dev/cursor-locate.py check frame.ppm 512 384 --tol 1
```

**It is an EXACT matcher, not a correlation matcher, and that is deliberate.** A
guest cursor is a hard-edged sprite with a 1-bit mask, blitted at integer
coordinates with no scaling or antialiasing, so every opaque pixel either equals
the template or this is not the sprite. The payoff is that it cannot report a
confident wrong answer: it says one position, or `NOTFOUND`, or `AMBIGUOUS`.
Evidence that quietly guesses is worse than none. It also needs only numpy and
PIL, which every box here already has, where OpenCV is not installed anywhere.

The corollary is that it must be pointed at **screendumps** (QMP `screendump`,
PPM), never at the H.264 stream — the encoder's ringing breaks the exact match
and it will honestly tell you it found nothing.

**When the cursor is XOR/INVERTING, not blitted**, the exact-match premise above
does not hold: the sprite's pixels depend on the background, so every candidate
position looks "changed" and `cursor-locate.py` returns `AMBIGUOUS` everywhere
(hit on `vision`, VisiCorp Visi On 1.0 — see `docs/lab/VISION-WAVE.md` Sec 4).
Reach for `scripts/dev/cursor-locate-cv.py` instead — same `learn`/`find`/`check`
verbs plus `react` (did the guest change independent of cursor motion), built on
OpenCV, which lives nowhere in labhost's or CT950's system python and never
will. Run `scripts/dev/cv-venv.sh` once per host first — it creates (or checks)
a per-host venv at `/data/vms/tools/cv-venv/$(hostname)` (labhost and CT950
have different pythons; `/data/vms` is shared and durable, unlike a sandbox
`wt.sh rm` deletes). After that, run `cursor-locate-cv.py` with plain
`python3` from either host: it tries `import cv2`, and on failure `execv`s
itself into that same per-host venv path, so the tool's CLI never changes. No
venv yet → it prints `run scripts/dev/cv-venv.sh first` and exits 2.
`cursor-locate.py` stays the default for every hard-edged sprite; the OpenCV
tool is strictly the XOR-cursor fallback.

**`scripts/dev/fb-react.py`** answers a narrower question than either locator:
not "where is the cursor" but "did the guest change at all", with a mask for
regions you don't care about (the cursor itself, a ticking clock) so a click
that moves a few hundred pixels isn't lost in noise, or mistaken for one that
didn't happen. Needs only numpy/PIL, no venv:

```bash
python3 scripts/dev/fb-react.py react before.png after.png --mask 0,0,32,32 --min-count 50
```

**`scripts/dev/fb-diff-bbox.py`** is the XOR-cursor readback tool: two frames
taken at two pointer positions differ in exactly two places (old position,
new position), and `--split` reports both clusters instead of one bbox over
both:

```bash
python3 scripts/dev/fb-diff-bbox.py before.png after.png --split
```

Two things to know before trusting a result:

- **It reports the sprite ORIGIN, not the pointer.** The guest draws the sprite
  at `pointer − hotspot`, and the hotspot is per-glyph software state no picture
  contains. Pass `--hotspot X,Y` when you know it (on `aix432` the engine
  reports it in `STAT`).
- **Learning assumes only the cursor moved**, which a real desktop rarely
  honours — the first attempt here drowned in 16385 changed pixels because
  Netscape repainted between frames. It says which cluster defeated it, and
  `--at X,Y` learns from a box at a position the caller already knows, which is
  the normal path on a busy exhibit.

Two more lessons from `amix`, where the oracle was the guest X server itself:

- **An exact readback is not an exact exhibit.** Every `XQueryPointer` on amix
  matched its warp target to the pixel, and the sprite in the captured frame
  was still off by up to 45 px at the far edge — FS-UAE's auto zoom was
  rendering the Amiga display *with its border* scaled into the 640×512
  window (host = 0.93·guest + 22 in x), so the guest was right and the
  CAPTURE was not 1:1 with it. The visitor clicks in capture space. Check the
  sprite in the frame against the readback at more than one point, and fix
  the scaling at the emulator (`zoom = 640x512`), never by rescaling clicks.
- **Exact matching needs a glyph learned over a solid background.** A cursor
  learned over a dithered root carries the dither's black/white pixels in its
  mask wherever the sprite happened to coincide with them, so it will not
  match at any other phase of the pattern; it returns `NOTFOUND` (honestly).
  Learn each glyph over a flat area (an xterm, a window header), or measure by
  differencing against a frame whose pointer sits elsewhere and reading the
  bounding box.

Validated on `aix432`, the one station with an independent oracle: against the
Matrox hardware-cursor registers it located the sprite **pixel-exact (±0) in
every frame**, having never seen the registers — and returned `NOTFOUND` rather
than a wrong answer on a frame carrying a glyph it had not been taught.

## What the guest end does to your timing

Some stations cannot be driven naively:

- **`SH_WARPD_BUTTONS=qemu` stations (win95, os2warp)** split the planes:
  buttons ride the instant PS/2 path, motion rides a warpd agent over a serial
  socket. `SH_WARPD_BUTTON_DELAY_MS` (80 ms on os2warp) makes the daemon *hold
  each button* until the cursor has provably caught up — and **every reposition
  re-arms that hold**. That is why a clean tap releases with NO coordinates: the
  cursor is already there, and re-sending it only held every click open ~81 ms.
  It is also why pen HOVER is muted for the double-tap window after a contact —
  moves and buttons ride separate streams, so a queued hover sample was being
  applied between the two clicks, moving the cursor off the pixel.
- **A pointer agent that is a program needs the guest to run it.** Windows 3.x
  shares the processor only when the program in front lets go. Paintbrush, and
  any program that follows the button in a loop of its own, does not: a stroke
  sent through the serial agent left two dots, one where the button went down and
  one where it came up. The cure is a mouse driver, which reports from the
  interrupt: `streamhost/guest-agents/win311/khmouse`.
- **A keystroke burst into win311 loses its OPENING characters.** Typing
  `the kernel hive` into Program Manager's Run dialog from the real SPA left the
  field reading `nel hive` / `nel h` / `nel hiv` across four separate recordings
  (2026-09-09, `scripts/e2e/readme-demo-capture.mjs`): two to seven characters
  gone from the FRONT, the rest intact and in order. It is not a focus race —
  the loss survived a 45-second wait for the dialog to finish painting — and it
  is not absorbed by a warm-up burst of six `ArrowRight` presses, which is what
  a queue that discards its first N EVENTS would have eaten instead. So it is
  neither "the field was not ready" nor "the first events were dropped", and it
  is still open. Anything that types into this station and then asserts on the
  result must read the field back rather than assume the string arrived.
- **`SH_ABS_PACE_MS` / `SH_WARPD_PACE_MS`** pace absolute moves (30 ms on the old
  GUI stations) — see the 2026-07-26 drag investigation.
- **QMP `abs`/`click` does nothing on a warpd station.** The guest has no working
  absolute pointer — that is *why* it runs an agent. Verified by screenshot:
  the framebuffer is byte-identical after `cdrv.py … abs x y`. Do not use QMP to
  "check" pointer behaviour on those stations.
- **QEMU's Sun mouse (sunos414) keeps a dx/dy ACCUMULATOR that drains only 127
  per sync**, so a big relative injection bleeds 127 px into *every* later event
  — including a button-only one, which walks the pointer mid-click through any
  check that already passed. Zero-valued relative events are dropped by QEMU and
  do NOT drain it; a residue needs real +/-1 events, one sync each. It never
  arises while the station runs `x11warp` (that sink moves relatively only in a
  drag, in steps of 100 or less), only on the fallback path. Measured evidence and the exact numbers are
  in [`../guests/sunos414.md`](../guests/sunos414.md#the-sun-mouse-accumulator-a-127-pixel-trap-on-the-fallback-path).
- **OpenWindows ships pointer acceleration `2/1`**, so a relative count moves the
  sunos414 pointer 2 px until acceleration is set to 1/1.
- **A drag that stops after its first step, on a station that warps through X,
  is an `XGrabServer`**: olwm holds one for every window move, resize and held
  menu, and a grabbed server reads nobody else's requests. Test it with a
  `QueryPointer` during the drag; the fix is `SH_X11WARP_GRAB=relative`
  ([`../guests/sunos414.md`](../guests/sunos414.md#dragging-a-window-olwm-grabs-the-x-server)).
  Measured on clones of every `x11warp` station, 2026-12-29: twm (netbsd14) and mwm (ataritt,
  drsnx) grab for a move, Enlightenment (redhat62), fvwm95 (slackware) and debian22's window
  manager for a resize only, KDE (suse64, freebsd411, pcbsd), ubuntu and tinycore did not. Try the
  resize too: a move that works proves nothing about it.
- **A title bar that answers no click at all, with the pointer moving normally, is a modifier
  left down in the guest.** `QueryPointer`'s mask shows it (0x1 Shift, 0x2 Caps Lock, 0x4 Ctrl);
  `key-trace.py` shows the press without a release. When the release IS in the trace, the guest
  lost it: on netbsd14 a getty
  read the same terminal as the X server and took 1 to 5 % of the scancodes (fixed 2026-12-29). When
  a guest loses keys at any pace, look with `labctl exec` for a getty or login on X's terminal: a
  login whose user name is a row of control characters has them. So a press on an `x11warp` station first releases every Shift, Ctrl and
  Alt that the guest holds and no session does (`x11_mods.rs`, `[x11warp] the guest holds a
  modifier nobody does` in the log).
- **`RelMotion ERR ... Mouse is not relative`**: QEMU's D-Bus refuses relative motion as long as the
  machine has any absolute pointer (`query-mice`), even one the guest does not use. QMP's
  `input-send-event` has no such check, so a clone driven by QMP drags and the station does not
  (ataritt, `seamless=off` in its launcher).
- **A quick drag that leaves the window short of the pointer** can be the guest's own: Window
  Maker (debian22) and Enlightenment (redhat62, a window in the background) do it with plain PS/2
  motion too. So does a background window under mwm (drsnx): a drag of 0.3 s only activates it.

## Thresholds, and what they are sized against

All in `input/touchGestures.TAP`, guest pixels. Two references, not taste: what
the GUEST will accept, and how big the thing being clicked is.

| Knob | Value | Sized against |
|---|---|---|
| `tapPx` | 24 | **One icon.** Era icons are 32x32 on a ~75 px grid, so a contact that stays inside the icon it started on has not "moved" in any sense the user meant. Also near Android's 8dp touch slop. Under it nothing is forwarded and the release lands on the press point; over it, every sample flows and it is a drag. |
| `doublePx` | 32 | **One icon wide**, comfortably inside the 75 px grid pitch: two taps within it were aimed at the same icon, and a tap on the neighbour is never snapped onto it. |
| `doubleMs` | 500 | **The guests' own timers** (below). |

Rough double-click intervals the guests themselves use:

| Guest | Default |
|---|---|
| Windows 3.x - 11 (`DoubleClickSpeed`) | ~500 ms |
| macOS | ~500 ms |
| GTK (`gtk-double-click-time`) | 400 ms |
| Qt (`doubleClickInterval`) | 400 ms |
| Xt / Motif — CDE, IRIX 4Dwm | **200-250 ms** |

(Approximate, from the platform defaults rather than measured here.) Note what
this means: OUR window only decides whether to snap the second tap onto the
first. The **guest** still has to pair them with its own timer, so on a Motif
desktop a leisurely double-tap can be snapped by us and still refused there.
That is a guest-side limit the client cannot paper over — the fix there is the
guest's own mouse control panel.

Windows also enforces a double-click DISTANCE (`SM_CXDOUBLECLK`, 4 px). Snapping
both clicks onto one pixel is what satisfies that, and it is why the position
work matters more than the timing work.

Measured S-Pen reality with a **steady hand in a calm room** (win311/IRIX,
2026-08-05): taps land **4-12 px apart**, **170-210 ms** apart, each wandering
**1-5 px** while down. Those are best-case numbers — one-handed on the move,
the same gesture scatters several times as far, which is why the thresholds
above are deliberately loose rather than fitted to that data.
