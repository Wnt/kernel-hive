# Commodore VIC-20 (PAL) — gallery station notes (udp/54085)

**Guest:** a captured **Debian 13 (trixie) x86_64 kiosk** running **VICE `xvic`**,
emulating a **PAL Commodore VIC-20** that boots its ROM to the **CBM BASIC V2**
`READY.` prompt. An **"emulator bridge"** kiosk — streamhost captures the Linux
framebuffer + AC97 audio (the VIC-I sound routed through ALSA) exactly like
every other station. See **`streamhost/docs/BRIDGE.md`**.

**Shared seed:** `/data/vms/bridge/bridge-base-trixie.qcow2` (read-only backing; built
by `scripts/build-guests/lib/bridge-base.sh --suite trixie`). It already contains the whole VICE
family, `xvic` included — the seed builds VICE from source for the `c64` station
and `make install` ships every emulator in the suite.
**Build script (station):** `scripts/build-guests/tiles/vic20.sh` — thin overlay + kiosk
`launch.sh` + quiet console + checkpoint capture + framebuffer/keyboard proof, fully
automated, ~2–4 minutes.
**Station dir (labhost):** `/data/vms/streamhost/stations/vic20/` — `overlay.qcow2`
(thin, on the shared seed; holds the INTERNAL `golden` checkpoint),
`qemu-streamhost.sh`, `station.env`, `evidence/`.
**Registry entry:** `registry/stations/vic20.json` (slot 85, udp 54085, VMID 221,
ssh hostfwd 127.0.0.1:5821).

## Media and license — the machine itself needs none

This is the cheapest station in the lineup to reproduce: **no ISO, no cartridge, no
disk image, no licensed ROM to fetch.** VICE bundles the Commodore ROMs (which
is exactly why Debian cannot ship VICE and why the bridge seed builds it from
source), and an unexpanded VIC-20 needs nothing beyond them. Consequently there
is no `docs/lab/ASSETS-MANIFEST.md` row and no `check-assets.sh` entry: the
builder's only external input is the frozen bridge seed.

- **VICE 3.9** — GPLv2; bundles the VIC-20 BASIC/KERNAL/character ROMs for
  emulation use.

## The cartridge: Write Now!

`-cartA` puts the word processor Write Now! (Cardco, 1983) at $A000. It has no autostart: the
power-on screen and its 3583 bytes stay, and `SYS 41000` starts it.
`scripts/build-guests/tiles/cbm-apps.py vic20` puts it in `assets/vic20/media/`: the pinned
`vic20/roms/tools/8k/Write Now-sys41000.prg` of zimmers.net (sha256 `9265bdeb3fd7…`). Cartridge
and checkpoint belong together: after a change run `vice-bake.sh vic20 --force`.

## Acceptance criteria

- **Ready framebuffer:** the PAL power-on screen — `**** CBM BASIC V2 ****`,
  `3583 BYTES FREE`, `READY.` — in blue on white paper inside a cyan border,
  drawn double-size (`-VICdsize`) on an 800×600 X root, with the cursor block
  present. No Linux console, no X log, no pointer.
- **Reset mode:** `loadvm`, internal checkpoint `golden`. No post-restore keys.
- **Pointer:** none. `--pointer none --input-backend disabled`; X runs with
  `-nocursor`. The real machine had no pointing device (its other input was a
  joystick), so there is nothing to emulate and nothing to calibrate.
- **Keyboard:** host-native `vicectl` (no PS/2 since the 2026-08-16
  de-bridge), paced inside the module at 60 ms hold / 60 ms gap with EXCL —
  see "Keyboard" below. A pasted listing of any length arrives whole.
- **Login:** none. `credentialsRef` is `guest/vic20` for form only; the guest
  Debian kiosk is reached with the shared bridge key, never a password.

## Device set

Identical in shape to its kiosk siblings (`c64`, `apple2`, `atarist`, `amiga`,
`mpf2`), which is what makes the checkpoint portable and the launcher parity claim
honest:

```
qemu-system-x86_64 -name streamhost-vic20
  -enable-kvm -machine pc-i440fx-11.0,vmport=off -m 1536 -smp 2 -cpu host
  -rtc base=localtime
  -drive file="$OVERLAY",if=ide,format=qcow2 -boot c
  -vga std
  -display dbus,p2p=on,audiodev=snd0
  -audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16
  -device AC97,audiodev=snd0
  -usb
  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:5821-:22 -device e1000,netdev=n0
  [-loadvm golden] -qmp unix:$BASE/qmp.sock,server=on,wait=off
  -pidfile $BASE/qemu.pid
```

`vmport=off` and the absence of a tablet are part of the device set: adding
either invalidates `loadvm golden`.

## The kiosk launcher

```
export XDG_RUNTIME_DIR=/run/user/$(id -u)
export SDL_RENDER_DRIVER=software
export SDL_VIDEODRIVER=x11
xrandr --output <first connected> --mode 800x600
exec xvic -sounddev alsa -VICdsize -VICborders 0 -pal
```

- **800×600, not the seed's stock 1024×768.** VICE's SDL window is a fixed size
  and cannot grow; SDL real fullscreen (`-VICfull`) renders **black** under
  std-VGA capture (the trap `scripts/build-guests/tiles/amstradcpc.sh` records). So
  the root shrinks to the smallest advertised mode that contains the window,
  exactly as the `c64` station does. The captured frame is then mostly picture,
  with thin black bands top and bottom.
- **`-pal`.** The exhibit is the European machine: 1.108 MHz, 50 Hz, and the
  familiar `3583 BYTES FREE`.

## THE TRAP THAT COST THIS ADD ITS FIRST TWO HOURS

**VICE 3.9 segfaults at startup whenever its stdout is not a terminal**, and it
prints nothing at all when it does.

The mpf2 overlay starts its kiosk with `exec startx -- -nocursor
>"$HOME"/startx.log 2>&1` to keep console text off the visible VT, which is
correct and harmless for MAME. Copy that line for a VICE station and the emulator
dies instantly: `vice_banner()` → `log_message(" ")` → `log_helper()` hands a
NULL string to `log_archdep()`, and `strlen(NULL)` kills the process before a
single byte of output. Confirmed by gdb backtrace on the station, 2026-08-08:

```
#0  __strlen_evex () at ../sysdeps/x86_64/multiarch/strlen-evex.S:79
#1  log_archdep (logtxt=0x0, pretxt=0x0) at log.c:610
#2  log_helper (..., format=" ") at log.c:757
#3  log_message (log=-1, format=" ") at log.c:809
#4  vice_banner () at main.c:140
```

What you observe instead is X dying about a second after it starts and
`getty@tty1` looping until `start-limit-hit`, with an Xorg log containing no
`(EE)` lines and a startx log containing nothing from the emulator. Nothing in
that picture points at VICE. The same command under a pty (`script -qec …`)
runs perfectly, which is the fastest way to confirm the diagnosis.

**Therefore the vic20 kiosk profile leaves stdout on tty1** — the stock bridge
seed profile and the `c64` station do the same, which is precisely why they work.
X's own log still goes to `/var/log/Xorg.0.log`, and once X owns the display no
VT text reaches the captured framebuffer.

### The second trap: an incomplete ROM set

`bridge-base.sh` already records that VICE's `make install` **skips** some ROM
data files and that the emulator then segfaults on startup with no output; the
`c64` station hit it on the C64 BASIC ROM. The frozen seed's
`/usr/local/share/vice/VIC20` is missing `basic-901486-01.bin` the same way, so
`vic20.sh` repairs the set from the source tree the seed retains
(`/usr/local/src/vice-3.9/data/VIC20`) and then asserts that BASIC, KERNAL and
the character generator are all present rather than trusting the copy.

Two different faults with the same signature — silent segfault, dead X, looping
getty — is why the builder asserts both conditions explicitly.

## Keyboard

The station is host-native since 2026-08-16: browser key edges go
transport -> `InputRouter` -> `vice_sock.rs` -> the `vicectl` socket of the
headless VICE (`docs/lab/research/vice-daemon-plane.md`).

- **Pacing lives in the module: `VICE_CTL_KEY_HOLD/_GAP` 60/60 with
  `VICE_CTL_KEY_EXCL=1`** (the launcher hands `SH_KEY_MIN_HOLD_MS/_GAP_MS` to
  the module; the daemon's own gate only runs on the QEMU/dbus path). Re-bisected
  against this engine with realistic overlapping bursts; the curve and why it is
  60/60 and not the bridge's 80/80 are in
  `streamhost/stations/vic20/station.env.fixture`. Ceiling ~8 keys/s.
- **`demoProgram.perCharMs: 170`.** The UI typist waits `line.length *
  perCharMs` before submitting the next line, so the demo reads as typing at
  this station's pace (hold+gap = 120 ms/char) and its ENTER settle lands after
  the line. `validate_demo_pacing` in `scripts/stations-registry.py` fails the
  build if the budget that applies is below a station's drain rate.
- **No per-station keymap.** VICE resolves the keysym through the machine's own
  symbolic keymap (`VIC20/gtk3_sym.vkm`), and the daemon applies the host's US
  layout before the wire from the one shared table
  (`streamhost/stations/vice-native/us-layout.keysyms`).
- **`keyboard.letterCase: upper-only`.** A *shifted* letter on a VIC-20 is a
  graphics glyph, not a capital, so the UI typist sends letters unshifted.
  The same holds for a visitor's own keyboard: a capital arriving without a
  physical Shift (Caps Lock, `SendText`, paste tools) is sent as the plain
  letter key; physical Shift+letter still gives the graphics glyph
  ([`../TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#the-case-rule)).
- **Shift is staged: `SH_KEY_MOD_LEAD_MS=40`, two frames.** `:` `*` `+` `@`
  are Shift+key on a US keyboard but plain keys on a VIC-20, and `'` `[` `]`
  are the reverse. VICE used to change SHIFT and set the key in one matrix
  latch, and a KERNAL scan that straddled the latch read `:` as `[`, about once
  in 50 shift-changing keys. The `vicectl` module now puts the Shift level a
  key needs in front of it and holds the press for two frames, so a `:` typed
  with Shift held never touches the emulated SHIFT at all. It needs the
  `kernel-hive/integrated` fork at or after `vicectl: stage the shift level`;
  an older binary ignores the knob. The measurement is in
  [`../TYPE-IN-EDITOR.md`](../TYPE-IN-EDITOR.md#shifted-characters-the-modifier-lead).
- **On-screen keyboard:** the `c64` profile, because it is literally the same
  keyboard — Commodore reused the VIC-20's case, keyboard and ports for the C64
  — and the same VICE bindings drive it (RUN/STOP = Esc, RESTORE = PageUp,
  C= = Tab).

### Long input — pastes, the type-in demo, a code editor

**A burst of any length is delivered whole and in order.** The daemon forwards
every edge to the module as it arrives and the module queues it without bound,
so a pasted listing is the module's backlog, drained at ~8 keys/s; nothing in
between drops an edge for being early. This was not true before 2026-10-04,
when a visitor pasted a listing as keystrokes (AutoHotkey `SendText`, i.e.
browser key events as fast as Windows fires them) and lost most of it:
`[input-router] vicesock accepted=3500 dropped=137 overflow=137` and eight
`[vicesock] ack timeout (7..28 outstanding); reconnecting`. Two defects, both
in the daemon and both shared by every socket sink (`sink_feed.rs` has the
mechanism):

- the 64-edge hand-off queue overflowed, because a paste reaches the sink as one
  synchronous batch (~128 edges per poll) before the writer task runs. The queue
  is now 1024, and a key that finds it full waits for room instead of dropping;
- the ack deadline was counted from the oldest edge's SEND, so a module working
  through a deep backlog looked dead — and each reconnect sent `KEYCLEAR`, which
  flushes the module's whole paced queue. Liveness is now progress: the head
  edge gets 5 s from the moment it became the head.

Evidence (sandbox clone, real daemon receive path via
`scripts/e2e/key-burst-proof.mjs`, 12 BASIC lines / 558 characters / 1398 edges
written in one 48 ms burst), in
`/data/vms/streamhost/stations/vic20/evidence/keyburst-2026-10-04/`:
`old-01-typed.png` and `old-list{1,2,3}.png` are the shipped binary — line 40
gone, line 30 fused with line 40's tail, a `:` turned `[` in line 80, lines
100-120 never arrived; `new-01-typed.png` and `new-list{1,2,3}.png` are the
fixed one — all twelve lines exact, `accepted=1398 dropped=0 overflow=0`, no
reconnect. The listing typed is `listing.txt` beside them.

## Why four frames, not two — the bridge-era pacing bisect (2026-08-08)

This measured the BRIDGED station (QEMU send-key into an SDL kiosk). The
host-native engine was re-bisected on 2026-08-16/17 and runs 60/60 with EXCL —
see "Keyboard" above; the mechanism below (a host stall, not frame
quantisation) is why that margin is still a step above the last failing rung.

The station shipped at 40/40 (the playbook's two frames) and a visitor's type-in
came back corrupted: `PRINT CHR(147)` for `CHR$(147)`, `GOTO 0` for `GOTO 20`,
and therefore `?BAD SUBSCRIPT ERROR IN 10`. Two characters lost out of ~85.

Bisected on a `/data/vms/sandbox` clone with
`scripts/dev/emu-key-pacing-bisect.py`: restore checkpoint, type one fixed 40-character
line (`print chr$(147)+int(rnd(1)*8)-abcdefghij`, which exercises the same
shifted set the listing uses) with explicit press → hold → release → gap
events, screendump, compare against a slow-paced reference.

| hold / gap | corrupted lines (40 chars each) |
|---|---|
| 40 / 40 | **1 of 22** — intermittent, and it tracks host load |
| 60 / 60 | 0 of 14 |
| 80 / 80 | 0 of 22 |

**The mechanism is not frame quantisation.** Two frames covers that, which is
why 40/40 works most of the time. This labhost runs 30+ emulators; when VICE's
thread is starved for longer than the hold, the press *and* the release both
land between two of its input pumps and the key is never observed at all. The
margin has to cover a worst-case host stall, so it does not scale with the
machine's frame period the way playbook §5.1's rule of thumb assumes.

Two measurement traps cost most of the time here, and both made the instrument
lossier than the thing being measured:

- **`send-key` with `hold-time` releases asynchronously.** QEMU returns as soon
  as the press is queued and releases on its own timer, so back-to-back calls
  overlap on that timer — at 250 ms hold with a 250 ms sleep this harness still
  lost 6 of 40 characters. Use explicit `input-send-event` press/release pairs
  with real sleeps, which is what the daemon does.
- **The cursor blinks**, so a raw frame compare calls every trial corrupt.
  Capture the reference several times and mask the pixels that differ between
  those captures.

**`labctl type` has the first bug too, and one of its own.**
`send_chords_paced` issues `send-key` with `hold-time=hold_ms` and then sleeps
only `gap_ms`, so the true release→press gap it leaves is `gap - hold` = **0 ms**
at any station that declares hold == gap (vic20, amstradcpc, mpf2). That is a
second, independent reason the playbook is right that `labctl type` is not a
fair test of a guest's keyboard — it is not merely unpaced, it actively
overlaps keys. Not fixed here; recorded so the next person does not measure
with it.

## Verification (2026-08-08)

All evidence is real QEMU framebuffer dumps in
`/data/vms/streamhost/stations/vic20/evidence/`:

| Artifact | Shows |
|---|---|
| `ready-before-golden.png` | the untouched cold-boot power-on screen that was captured |
| `keyboard-print3.png` | `PRINT 3` typed through QMP at the station's production pacing, with `3` printed back by BASIC |
| `golden-restored-after-keyboard.png` | `loadvm golden` returning to the exact captured scene after the keyboard test dirtied it |

The checkpoint is captured from an **untouched** cold boot and the keyboard proof runs
**after** the capture, against the restored scene, so nothing the proof types can
ever reach the checkpoint — the mpf2 add shipped a checkpoint carrying its own
verification output and had to be recaptured.

## Cold boot

Zero input is genuine: the ROM prints its banner and stops, and the Debian
kiosk underneath auto-logs in and execs `startx`. See
`scripts/coldboot/vic20-zero-input-prep.md` and the `vic20)` arm in
`scripts/coldboot/bootrec-tiles.conf`. No boot clip is published, so
`spa.bootVideo` is unset.

## Rollback

The station is a thin overlay on a read-only seed and touches nothing else. To
withdraw it: `systemctl stop streamhost@vic20`, set `enabled: false` in
`registry/stations/vic20.json`, regenerate, and republish the two runtime JSON
documents. To rebuild it: `scripts/build-guests/tiles/vic20.sh --force`, which
replaces `overlay.qcow2` — and therefore **destroys the checkpoint inside
it** — then captures and proves a new one. Never delete `overlay.qcow2` by hand.

**RUN/STOP + RESTORE** (hold Esc, press Page Up; STOP+RESTORE on the on-screen
keyboard) works since 2026-12-24. The cause and the fix are in
[`c64basic.md`](c64basic.md).
