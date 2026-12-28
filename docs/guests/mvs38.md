# mvs38 guest — IBM MVS 3.8j under Hercules, on one 3270

LIVE 2026-09-20. Tier 3, **emulated but contained**, no checkpoint: the exhibit
is a mainframe emulator plus one terminal inside a `systemd-nspawn` container.
A reset swaps in a second one that has already booted.

## Identity and source

- Public ID / station directory: `mvs38`
- Slot / UDP port / display: `214` / `54214` / `:114`
- Archetype `mono-terminal`, `ui: text-console`, keyboard family `tn3270`
- Guest: IBM OS/VS2 MVS 3.8j, the 1981 service level — the last release IBM put
  into the public domain, which is why it can be exhibited at all
- Distribution: **TK5** by Rob Prins (successor to Volker Bandke's TK3 and
  Jürgen Winkelmann's TK4-), `mvs-tk5.zip`, **498312872 bytes**, sha256
  `710d002843631322810a276dd42c793fda458548dc64d86e2914a62db7425f84`, pinned in
  `assets/mvs38/MANIFEST.sha256`. `mvstk5-update5.zip` is **not** needed: the
  base archive's own banner already reads `TK5 ... Update 5`.
- Emulator: the SDL Hyperion **Hercules 4.9.1.0-SDL that TK5 bundles** for
  `linux/64`. Debian's `hercules` 3.13 will not run this configuration.
- Builder: `scripts/build-guests/tiles/mvs38.sh` — nothing is compiled; the
  builder fetches and hashes the zip, unpacks it, restores the exec bits and
  debootstraps the container rootfs.

## Runtime and device set

`conf/tk5.cnf` as TK5 ships it: `CPUMODEL 3033`, `ARCHLVL S/370`, `MAINSIZE 16`
(MiB), `NUMCPU 1`; 3390/3380/3350 DASD under `dasd/`, a 3211 printer (and two 1403s), a 3505
reader, a 3525 punch, a 3420 tape, and local 3270s at `00C0`–`00C6`.

Three environment values are set by the station and must not drift:

| Variable | Value | Why |
|---|---|---|
| `TK5CONS` | `intcons` | Puts the MVS operator console on `0009 3215-C`, an *integrated* console that writes to the Hercules log. `extcons` — what TK5's own `start_herc` sets — would put it on 3270 device `0010`, where it would compete for the visitor's terminal and appear on screen. |
| `CNSLPORT` | `3270` | Stock. Bound on the **container's** loopback behind `--private-network`, so it claims no host port and is unreachable from labhost. |
| `HERCULES_RC` | `scripts/ipl.rc` | TK5's unattended IPL script. `-d` (daemon) means no curses console and the whole operator log on stdout, which is the stream the readiness gate reads. |

**The readiness gate is a log line, not a port.** MEASURED 2026-09-20:

| t from Hercules exec | event |
|---|---|
| +8 s | `CNSLPORT` listening — means nothing, MVS has not IPLed |
| +55 s | `IST020I VTAM INITIALIZATION COMPLETE` / `IKT005I TCAS IS INITIALIZED` |
| +72 s | the scripted logon has the ISPF menu on screen |

`KH_TERM_READY_LOG_RE='IKT005I TCAS IS INITIALIZED'`. A client started on the
open port alone attaches 47 seconds before TSO will accept a logon. This is
finding 1 of `docs/lab/record-wave/shared-terminal-runtime.sh`, and mvs38 is
where it was measured.

## The rest scene, and why it needs driving

The exhibit rests on the **ISPF primary option menu**. Nothing gets there by
itself, and each step was a wall:

1. **Hercules paints its own device logo** on a 3270 the moment it connects,
   before the guest writes anything. Its fields are **protected**, so typing
   into them only locks the keyboard with `X SYSTEM`. `Clear` blanks the screen
   locally and unlocks it — that is the move, and it is not discoverable.
2. **VTAM says nothing until it is spoken to.** `Clear`, then `TSO`, then Enter.
3. TSO then asks for a userid, then a password, then shows the site welcome and
   a TK5 fortune, each ending in a `***` "press Enter" page. The number of those
   pages is a TK5 customisation, not a constant.

`streamhost/stations/mvs38/x3270-session.sh` drives this through **x3270's own
scripting interface** (`-scriptport`, `x3270if`), gating every step on the
screen's actual text via `Ascii()`. That matters: four consecutive screens here
differ by one line, and a lit-pixel or "did it change" wait cannot tell
`ENTER USERID` from `ENTER CURRENT PASSWORD`. Nothing waits on a sleep.

**One loop answers whatever step is on the screen, and repeats an answer that had
no effect** (2026-12-23). The first version sent `TSO` once; under load that left
visitors on `INPUT NOT RECOGNIZED`. What a clone showed about sending early:

| What reaches VTAM | Screen | Cure |
|---|---|---|
| Enter without the text (keyboard still locked) | `INPUT NOT RECOGNIZED` | `Clear`, `TSO` again |
| anything before VTAM owns the terminal | blank, for good: VTAM ignores that connection also after it is up | a new connection (`Disconnect`, `Connect`) |
| a second, late `TSO` | `USERID TSO NOT AUTHORIZED ... REENTER -` | answer with the userid |

`TSO` is asked for until `ENTER USERID` shows, waiting 15 s, then 30 s, and so
on. Every later step is answered again after 15 s, but only while x3270 reports
an unlocked keyboard (`x3270if -s 1` is `U`): x3270 queues input typed under the
X clock and plays it into the next screen. The whole logon ends after 270 s
(`MVS38_LOGON_TIMEOUT_S`), inside the launcher's 300 s wait for `logon.ok`.

### The Hercules logo is replaced, on purpose

Stock `herclogo.txt` prints `$(VERSION)`, `$(HOSTNAME)`, `$(HOSTOS)`,
`$(HOSTARCH)`, `$(HOSTNUMCPUS)` and `$(LPARNAME)` across the top of the first
screen any 3270 sees — the emulator's version and **labhost's** name, kernel
and core count, on the museum's own framebuffer. `stations/mvs38/herclogo.txt`
keeps TK5's artwork and credits and only the two facts that belong to the
emulated machine (device number, subchannel). The launcher installs it as a
real file over the symlinked tree.

### Credentials

The station logs itself on, so it needs a TSO password. It is **not in this
repository**. `MVS38_TSO_USER` (a userid, printed on the panel, not a secret)
is in the committed fixture; the password is read from `MVS38_TSO_PASS_FILE`
(default `/data/vms/streamhost/assets/mvs38/tso.pass`, mode 0600, box-local).
The value is TK5's own stock password for that userid and is documented inside
the distribution, in `doc/MVS_TK4-_v100_Users_Manual.pdf`. Install it with:

```bash
MVS38_TSO_PASS=... scripts/build-guests/tiles/mvs38.sh --secret
```

With no such file the station still comes up and simply rests on the VTAM
screen, saying so in the log — degraded, not broken.

## Printing: the 3211

A job's output comes out on the IBM 3211 line printer at device `002`, JES2's `PRINTER3`, which
Hercules writes to `work/tk5/prt/prt002.txt`. `kh-prints` makes one printout of each job
([`MACHINE-PRINTERS.md`](../lab/MACHINE-PRINTERS.md), `scripts/prints/jobs.py`).

As TK5 ships it that printer is almost idle, so the launcher adds four lines to `scripts/local.rc`,
TK5's own place for local commands, run when MVS and JES2 are up:

| Printer | Device | TK5's class | Here |
|---|---|---|---|
| `PRINTER1` | `00E`, a 1403 | A: most jobs, and what TSO prints | drained (`$PPRT1`) |
| `PRINTER2` | `00F`, a 1403 | Z: the system's own tasks | as it was |
| `PRINTER3` | `002`, the 3211 | X | A and X (`$TPRT3,Q=AX`) |

- **JES2 asks for an operator.** Its first job on a printer, and any with another form or train,
  stops at `$HASP190 ... SETUP -- PRINTER3` until somebody types `$SPRT3`. A Hercules `hao` rule does.
- **The operator's console holds one line.** A command typed before MVS has read the one before it
  replaces it, without a message (2026-12-26: both of two were lost). Each has a pause, and all are
  typed twice, about 50 s after TSO is up. The spare waits for that before it is frozen, and its
  unit's journal has a warning if JES2 did not answer.
- **Class X waits.** The jobs in `SYS2.JCLLIB` with `MSGCLASS=X` run, but their output is held until
  it is released; the A ones print at once.
- **The system's own output** in class A (MF/1's reports, `STC` on the separator page) is left out.
- **Region.** The `PRIM...` jobs ask for 9 MB of the machine's 16. The first one after a start may get
  it; later ones end with `COMPLETION CODE - SYSTEM=822`. Their tables are also wider than the
  132 columns of the paper. They are not for the paper guide.

The paper is 14 7/8 by 11 inches, 66 lines (JES2 loads FCB `6`: 6 lines an inch, 66 a page, channel 1 on
line 1). The 3211 prints 132 positions at ten to the inch and 2,000 lines a minute, on forms from 3 1/2 to
18 3/4 inches wide (IBM GA24-3543-0, *3211 Printer and 3811 Control Unit Component Description*, 1970).

### A job to print, from the ISPF menu

1. `6`, Enter: the TSO command panel.
2. `SUBMIT 'SYS2.JCLLIB(TESTRPG)'`, Enter. The screen says `JOB TESTRPG(JOB00001) SUBMITTED`.
3. After ten to fifteen seconds eleven pages come out: the job's name in large letters, the JES2 log, the
   job's cards, what each step used and cost, the RPG program with its tables, the linkage editor's map,
   and on a page of its own what all that was for: `HELLO, WORLD`.
4. For the next job, Enter until `===>` is empty: TSO says in between that the job has ended.

`TESTWATF` in place of `TESTRPG` prints 60 pages of Waterloo FORTRAN tests in as short a time.
`PRINTOFF 'SYS2.JCLLIB(CREDITS)'` prints any text without a job: here who made TK5.

## The terminal, and the keyboard

x3270 as `3279-2-E` — the colour 24x80 model TSO/ISPF was written for. A 3278
would lose ISPF's colour fields; a `-4`/`-5` model gives a screen size MVS
3.8j's VTAM does not negotiate.

**The font is bounded by the root window, not chosen for looks.** A 3270 is a
fixed 80 columns, so the cell width must be ≤ 1024/80 = 12.8 px or x3270 maps
itself wider than a 1024x768 framebuffer and the right-hand columns are simply not in
the stream. MEASURED, menu bar off and scroll bar on:

| font | window |
|---|---|
| `3270gt32` | 1461x816 — too big |
| `3270gt24` | 1141x614 — too wide |
| **`3270-20`** | **821x513 — the largest that fits** |
| `3270gt16` | 741x412 |
| `3270gt12` | 581x311 |
| `3270` | 741x361 |

With the scroll bar off as well the window is 806x513, and the root is 832x624: the
smallest 4:3 picture that holds it, so that the letters are as large as they can be.

A 3270 has no pointer and this station publishes none. Every AID key a visitor
needs is on the face of the SPA's on-screen keyboard (family `tn3270`), and the
host half of that mapping is the committed keymap in `nspawn-inner.sh` — the
two ends are one contract, not x3270's defaults.

| key | keysym sent | x3270 action |
|---|---|---|
| PF1–PF12 | F1–F12 | `PF(1..12)` |
| PF13–PF24 | Shift+F1–F12 | `PF(13..24)` |
| Enter | Return | `Enter()` |
| Clear | Alt+C | `Clear()` |
| Reset | Escape | `Reset()` |
| PA1/PA2/PA3 | Alt+1/2/3 | `PA(1..3)` |
| Attn / SysReq | Alt+A / Alt+S | `Attn()` / `SysReq()` |
| Erase EOF / Erase Input | End / Alt+E | `EraseEOF()` / `EraseInput()` |
| Dup / Field Mark | Alt+D / Alt+M | `Dup()` / `FieldMark()` |
| Tab / BackTab | Tab / Shift+Tab | `Tab()` / `BackTab()` |

### Trap 1 — `-name` silently disables every `x3270.*` resource

`-name 'MVS 3.8j'` with `x3270.menuBar: false` did nothing, and the station came
up with x3270's File/Options menu bar over a blank 3270. `-name` **replaces the
resource instance name**. The station uses loose binding (`*menuBar`) and leaves
the instance name alone.

### Trap 2 — x3270 finds a keymap only as a resource

`-keymap /work/kh.keymap` and `-keymap kh` with the file at `$HOME/.x3270/kh`
both answer `Cannot find keymap`. What works is `-keymap kh` together with a
`*keymap.kh:` resource whose value is the table with literal `\n` separators.

### Trap 3 — XK_Pause is not on the wire

The key a desktop tn3270 client gives `Clear` is `XK_Pause`, which is not in
`guestQuirks.keysymToScancode` and would have shipped as a silently dead
button. Clear rides Alt+C.

### Trap 4 — `exec VAR=val cmd` is not a thing

The shared runtime runs the emulator through `bash -lc "exec $EMU_CMD"`, and
`exec` takes the first word as the program, so an assignment prefix becomes the
command name: `PATH=...: No such file or directory`. Use `env`.

### Trap 5 — a stale nspawn export mount wedges every restart

A container that dies without its supervisor leaves
`/run/systemd/nspawn/unix-export/kh-mvs38` mounted, and the next start refuses
with `Mount point ... exists already`. From outside that is a permanently dead
exhibit. The launcher calls the shared helper `scripts/lib/nspawn-unix-export.sh`
(`nspawn_export_clear`) before `systemd-nspawn`: it waits out nspawn's
asynchronous teardown, force-clears a stale mount, and refuses if a live
container holds the name. See [VISION-WAVE.md §2](../lab/VISION-WAVE.md).

## Reset and standby

`SH_RESET_MODE=relaunch`, no statefile: Hercules has no checkpoint. An IPL and the logon take
**70 to 75 s**, and every reset was one until 2026-12-28.

**The spare.** While the visitor uses the station a second machine boots in a unit of its own,
`kh-spare-mvs38-<time>.service`, at a fifth of the usual CPU share. About two minutes after a
reset it is at the ISPF menu, its 3211 has its classes, and it is frozen. It holds about 80 to 140 MB and
no CPU. A reset stops the used machine, thaws the spare, checks that x3270 still shows the ISPF
menu, moves its processes into the station's scope and its files from `spare/` to the station
directory, points `/tmp/.X11-unix/X114` at its X socket, and starts the next spare. The mechanism
is `scripts/lib/station-spare.sh`; a launcher for another emulator without a checkpoint can use it.

| When the reset comes | What the visitor waits for |
|---|---|
| the spare is ready | under 5 s: 4.6 s through `POST /restore/mvs38` at load 20, of which 1.7 s is the swap (2026-12-28) |
| the spare is still booting | the rest of its boot |
| no spare, it failed the check, or the station's scripts, settings or disks have changed since it was made | an IPL |

A frozen Hercules does not answer TERM, and the DPS8M simulator of `multics` ignores it. The disks
are thrown away anyway, so for a station with a spare `stop-station-x11.sh` sends KILL after 1 s.

**Hours in the freezer.** MVS counts the time Hercules was stopped as waiting, and SMFPRM00 has
`JWT=60`: a session that waits for an hour is cancelled (`ABEND S522`), about a second after the
thaw, and the terminal is back at the TK5 logon screen. That met visitors on 2026-12-28 after a
spare had rested for two hours. Two things prevent it:

- `scripts/build-guests/mvs38/no-wait-limit.py` puts `TIME=1440` on the EXEC cards of the logon
  procedures on `tk5res.390`, which takes the session out of the limit. The builder runs it; the
  volume is the only one that differs from the pinned archive.
- A spare that was frozen for more than ten minutes is checked 3 s after its thaw, and not at once.
  Without its rest scene it is thrown away and the visitor waits for a boot.

Proven on a clone with `JWT=1`: a spare frozen for longer than that lost its session with the old
procedure and kept the menu with the new one.

The two machines take turns with the names `kh-mvs38` and `kh-mvs38-b`, and with the socket
directories. Stopping the station for a minute ends the spare too.

```bash
ssh lab 'cat /data/vms/streamhost/stations/mvs38/spare/state; journalctl -u "kh-spare-mvs38-*" -n 5 --no-pager'
```

`work/tk5` is a hybrid tree — the inert 254 MB (the Hercules build, the docs,
the optional packages) are symlinks into the read-only bind, and only what MVS
writes is copied. That copy is the 270 MB of DASD, and on this ZFS it is a
block clone: **~1.2 s and no space** (`zpool feature@block_cloning` is active).

PROVEN 2026-09-20:

- `ALLOC DA(VISITOR.TEST) NEW CATALOG` in the guest; `LISTDS` showed
  `HERC01.VISITOR.TEST` on volume `TSO003`. After a relaunch the same `LISTDS`
  answered `DATA SET HERC01.VISITOR.TEST NOT IN CATALOG`.
- The seed's DASD volumes hashed **identical to a fresh unzip** of the pinned
  archive, either side of a session with writes — the read-only bind holds.
- Idle standby: Hercules `SIGSTOP`ped for 180 s (state `T`) and `SIGCONT`ed,
  after which TSO answered `TIME` normally.
- The daemon only signals a pid whose cmdline holds
  `SH_IDLE_PAUSE_PROC_MATCH`. Hercules runs as `hercules -d -f conf/tk5.cnf`, so
  the marker is `conf/tk5.cnf`; the asset path never matched (2026-12-23: every
  pause and resume had been refused since the station went live).

## Driving it by hand

There is no QMP and no exec channel; `labctl shot` reads the X root. The 3270
port and x3270's script port are both container-private:

```bash
H=$(ssh lab 'cat /data/vms/streamhost/stations/mvs38/mame.pid')
# read the screen exactly as the guest painted it
ssh lab "nsenter -t $H -m -p -u -i -n -- x3270if -t 4001 'Ascii()'"
# and drive it
ssh lab "nsenter -t $H -m -p -u -i -n -- x3270if -t 4001 'PF(3)'"
```

Only while no visitor is attached.

## Security — CONTAINED (systemd-nspawn, 2026-09-20)

Own PID/mount/net/IPC/UTS/user namespaces; `--private-users=2097152:65536`
(clear of medley 1966080, indyr4400 2031616, its 2424832, vax43bsd 2490368 —
the rootfs was shifted off 2031616 during bring-up precisely because it
collided with indyr4400); `--volatile=overlay`; the TK5 tree bound read-only at
its host path; `work/` the only writable bind; the shared privilege
set (`NSPAWN_HARDEN_ARGS` and `nspawn_limit_userns`,
`scripts/lib/nspawn-unix-export.sh`). Hercules' `DIAG8CMD` is disabled in the
per-launch configuration copy, so guest programs cannot issue host commands. MVS 3.8j has
no security model worth the name — the container, not the guest, is the
boundary.

## OPEN

- **ISPF help panels are missing.** PF1 on the primary option menu answers
  `PANEL NOT FOUND`. That is TK5's install, not the station, but a visitor who
  presses the help key gets an error; worth either installing the panels or
  teaching the poster not to promise them.
- **A benign startup warning in the station log.** The Athena widgets ask for a
  100dpi helvetica the minbase tree does not carry, so every launch logs
  `Cannot convert string "-*-helvetica-bold-r-normal--14-*..."`. Harmless —
  `*font: fixed` does not silence it because it comes from the popup shells —
  but it is noise that looks like a fault. Adding `xfonts-100dpi` to the rootfs
  would clear it.
- **No audio, no network, no pointer**, all deliberate.
- **PF3 from the rest scene leaves ISPF** for TSO's bare `READY`. That is
  authentic and recoverable (`ISPF` brings it back) but it means the exhibit
  does not always look like its own hero image.

## Rollback

Delete `registry/stations/mvs38.json` and `streamhost/stations/mvs38/`, rerun
`make station-registry-generate`, deploy. Nothing else in the fleet depends on
this station; the shared terminal runtime it uses is `vax43bsd`'s and is
untouched by it.
