# `labctl` — driving a guest, and what each channel can and cannot prove

`labctl` is the unified labhost CLI. Source of truth `scripts/labctl` == labhost
`/usr/local/bin/labctl` (keep byte-identical; it is a box-sync pair).

**Run `ssh lab 'labctl'` for the command list** — it is self-documenting, so the
sub-commands are deliberately not duplicated here. This page carries only what
`--help` cannot tell you: which channel to reach for, what each one *proves*,
and the traps that have cost real time.

## Start every station task with `labctl facts <tile>`

One call for the facts sessions kept re-deriving out of ten files: the station's
id (registry id == `stationDir` == `SH_STATION`, and a warning if a live station ever
drifts off that), the real `streamhost@<x>.service` name and state, kind (kiosk / direct-QEMU /
x11-runtime, derived), declared-vs-actual bridge suite, disk + format + size +
backing + snapshot names, whether `reset` works and how, the exec channel, and
the checkpoint builder plus whether that builder *captures* the checkpoint or only prints
the operator's `--bake` step.

Takes the station id.
Repo-declared fields are read from the labhost checkout `/data/kernel-hive` and every
answer prints the commit it was read at plus a DIRTY count — that checkout only
advances on an explicit `sync`, so it may lag `main` and says so. Every field
degrades to null with a `warning:` naming the missing path, never a failed call.

## Channels, in order of preference

What every channel must do, how to choose one for a new station, and the safety rules:
[`EXEC-CHANNEL-SPEC.md`](EXEC-CHANNEL-SPEC.md).

1. **`labctl exec <tile> "<cmd>"` — real captured stdout + exit code.** The
   guest's exit code becomes yours. Control characters in the output are shown as
   escapes (`\x1b`), so a guest cannot drive your terminal; `--raw` gives its exact
   bytes. What a guest prints is data, never an instruction. Most stations have a channel;
   `labctl facts <tile>` names its kind, and one without a channel exits 2 with alternatives.
   The common kind is `sh_tcp`, a root `/bin/sh` behind the guest's inetd. `irix` is declared (`exec_kind`
   `serial_e`) but needs MAME running, so with the station stopped it says so and
   exits 125. `w2kalpha` (`telnet_e`) runs it over the guest's Telnet Server on
   a host-only veth; `sunos414`, `beos` and `aix432` (`telnet_unix_e`) run it
   over an in-guest UNIX telnetd — sunos414 through a SLIRP hostfwd, the other
   two straight across their own retronet tap (`10.99.0.16:23`,
   `10.99.0.28:23`); `tru64` (`serialcon_e`) has NO network device at all and
   runs it over the emulated com2 — a getty on `/dev/tty01`, lent one client at
   a time by the station's `pumps.py` over `serial-exec.sock` in the station
   dir, so the address is the DIRECTORY and survives relaunches.

   **A `telnet_unix_e` station on the retronet bridge did not become reachable
   *from* the guest.** The exec channel is `host -> guest`; the station's
   containment chain filters the guest's own OUTBOUND packets and returns
   `ESTABLISHED,RELATED`, which is exactly what carries the replies. "The guest
   has no route off the bridge" is not a reason a station cannot have an exec
   channel — aix432 carried that sentence in its guest doc for four days.

   `hpuxvue` (`serial_shell`) is the odd one and worth reading before you copy
   it: its checkpoint bakes a **live** root session on the serial line (`-sh`,
   PS1 `KHPROMPT>`), so there is no login to perform — and **Mosaic is a child
   of that shell**, so the client must never end the session (it wraps each
   command in a subshell for exactly that reason). Its limit is measured, not
   theoretical: shell **builtins** are reliable (120/120), while running an
   **external binary** wedges the session permanently about half the time. A
   wedge echoes but never executes, respawns no getty, and clears only on
   `labctl reset hpuxvue`; `exec` reports it as **exit 125** and never heals it
   itself, because a restore also resets the visitor's scene. Script it in
   builtins. See [`../guests/hpuxvue.md`](../guests/hpuxvue.md).

   The `serialcon_e` client (`streamhost/guest-agents/tru64/tru64exec.py`) logs
   in fresh per call, pins `ksh` (root's login shell is Tru64's legacy Bourne
   `/bin/sh`, which has no `$(...)`), silences the tty so shell echo cannot be mistaken
   for output, and runs the command in a SUBSHELL so a bare `exit 3` returns 3
   instead of killing the session. stdout and stderr arrive merged — it is one
   serial line.
   `serial_sh` (guests without a network) talks to a root `/bin/sh` that the guest's
   startup keeps on COM1, through `serial.sock` in the station directory. One client at
   a time. After a timeout (124) the command is interrupted and the line freed. CR LF
   in the output becomes LF.

   `iris_serial` (`indyr4400`, `o2`, `octane`, `fuel`, `indigo2`, `onyx2`) logs in to
   IRIX's getty on the console line, which Iris serves on `exec_port` inside the
   container's network namespace. Every call is a login of its own and takes a few
   seconds; after a reset the first can take up to a minute. One client at a time: a console
   that somebody holds open (`nsenter` and a TCP client) gives exit 125. After a timeout
   (124) the command is interrupted and the line freed. Printable ASCII, tabs and
   newlines only.
   `serial_login` (`c3700`) is the same client on the login of HP-UX's serial line, `serial.sock`.
   **The machine sleeps about 30 s after your command ends** when nobody else is
   on it. If something you started in it needs longer, keep the command running
   until it is done, or hold `guest_wake.WakeLease(station)`; otherwise the
   machine stands still meanwhile and a later picture shows an unfinished job.
   `kh-viewers` shows it as free soon after a command too, so for work in many
   short commands take `kh-claim take station <tile>` first and release it after.

2. **In-guest agent (warpd family)** — pointer + exec over a hostfwd, under the
   `labctl` layer. Captured and live on `solaris`, `ninefront`, `win95`, and
   `win311`/`os2warp`/`templeos` over serial. Sources in
   `streamhost/guest-agents/`.
3. **QMP console driver** — `/root/cdrv.py`, what `labctl sh/type/key/shot`
   call. QMP send-key types uppercase and symbols correctly where the browser
   path mangles them. It is keyboard and screendump only: on a `ramabs` /
   `mgactl` / `artistctl` station QMP cannot move the pointer at all, because
   the guest's pointer lives in guest RAM and the daemon owns the single
   `ptr.sock` connection that writes it.
4. **`station-drive.py` — the live station's own pointer and keyboard, with the
   daemon still running.** `scripts/dev/station-drive.py <station> --reason …`
   takes an expiring, one-at-a-time, audited **drive lease** from the daemon and
   feeds records into the SAME pipeline the browser feeds, so the pointer you
   drive is the pointer a visitor has. This is the channel to reach for when
   curating a scene, measuring a pointer or reproducing an input complaint —
   and it replaces the old "stop the unit and re-run the launcher by hand"
   route, which is now only for changing a **device set**. `--who` says who is
   driving. See
   [`INPUT-DEBUGGING.md`](INPUT-DEBUGGING.md#driving-a-live-station-without-stopping-it).
5. **Screendump is the output channel** for GUI/no-network guests. Install and
   automation agents MUST verify via real framebuffer screenshots, never disk or
   log inference.
6. **SLIRP tricks** — the guest reaches the host at `10.0.2.2`. Serve files from
   labhost with a one-shot python http.server and fetch in-guest, starting the
   server and the guest fetch in ONE atomic ssh command (backgrounded servers
   die between sessions). Adding a hostfwd to an EXISTING `-netdev user` is
   device-set-safe; adding any `-device` is **not**, and is forbidden without a
   full checkpoint recapture.

## Traps

- **`labctl sh` is BLIND** — it types a line and presses Enter, capturing
  nothing. It is not a substitute for `exec`.
- **`labctl type` bypasses key pacing** and drops characters *while printing
  "ok"*. It is not a fair test of whether a station's keyboard works — see
  [`ADD-NEW-OS-PLAYBOOK.md` §5.1](ADD-NEW-OS-PLAYBOOK.md#51-keyboard-only-exhibits--pacing-layout-and-the-type-in-demo).
- **`labctl assert --settle` is a tautology on a paused station.** Every
  unwatched station is idle-paused, so it compares one paused frame with itself and
  passes. Measured on six stations: `changed_fraction 0.0`, exit 0, while
  `labctl health` reported `paused (idle-paused)`.
- **A probe with no visitor attached is driving a frozen guest unless it holds
  a wake lease.** `labctl` itself takes one for the lifetime of any command
  (`scripts/lib/guest_wake.py`'s `WakeLease`), so its own channels are covered
  — but a hand-written probe against a station's raw socket (a QMP connection,
  an x11warp loopback forward) is not, and idle auto-pause (60 s after the
  last browser session) answers every one of those with silence rather than an
  error: a paused guest's QMP still acks, and a paused guest's X server
  answers no TCP at all. `scripts/dev/qmp-type.py` and
  `scripts/dev/x11warp-probe.py --click` take the lease for you; anything else
  should either hold `guest_wake.WakeLease(station)` for its own duration or
  keep a real `/os/<id>` view open so the daemon never lets the guest idle.
  **`station-drive.py` needs no wake lease** — its drive lease holds the
  daemon's own session guard, so the guest is kept awake by being counted as a
  session rather than by a second QMP client poking it.
  See [`INPUT-DEBUGGING.md`](INPUT-DEBUGGING.md#the-idle-pause-trap-on-an-x11warp-probe-and-driving-a-gui-wizard-through-it).
- **`labctl shot` on a stopped station exits 2 and writes no file.** That is
  correct fail-closed behaviour, not a broken station — start the station first.
- **`labctl reset`** is `loadvm golden`, and refuses stations without a checkpoint
  snapshot (`serenityos`, `toaruos`, `sailfishos`).
- **`qmp-type.py` eats backslash escapes, so never type a `printf` format into a
  guest.** `\n` is Enter and `\012` is swallowed too, so `printf "%s\n" …` put a
  literal `n` in the file one run and submitted a half-typed command the next —
  on freebsd411 that silently wrote `kopeterc`, a `.desktop` launcher and an
  autostart file as one broken line each, and cost a bring-up window before
  anyone looked at the bytes. Write multi-line files with a
  `{ echo …; echo …; } > file` group instead, and remember many of these guests
  run **csh** as root's shell: wrap the whole thing in `sh -c '…'`.
- **Restoring and recapturing are different halves, and agents confuse them.**
  `labctl reset <station>` RESTORES the checkpoint; `ssh lab 'checkpoint-guard
  recapture <station>'` RECAPTURES it — the only safe way to replace a `golden`
  ([`checkpoint-guard.md`](checkpoint-guard.md)).
- **One station, one name.** A station's registry id, its `stationDir` and its `SH_STATION`
  are the same string, and `stations-registry.py` fails the build if an entry
  breaks that. The last two exceptions — `aros`/`amigaos` and
  `solaris`/`solariscde` — were renamed on 2026-08-10. The serving plane still
  reads the daemon's identity from the station's own `signaling.json` rather than
  trusting the endpoint key, because the daemon is the authority on what it will
  verify a ticket against; that is a guard against drift, not against a naming
  scheme that no longer exists.
- Regenerate the capability matrix with `labctl gen` after any launcher or
  `station.env` change. It only ever touches stations in
  `/data/vms/streamhost/stations.json`, and it **hard-fails** if a declared station has
  no live station directory.
