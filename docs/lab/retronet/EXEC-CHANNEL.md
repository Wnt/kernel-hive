# win98se exec channel — `labctl exec` into Windows 98 SE

**Status: LIVE.** `ssh lab 'labctl exec win98se "<cmd>"'` runs a command inside the
live Windows 98 SE station and returns its stdout and exit code. The agent is
baked into the station's checkpoint, so every wake has exec available with no
warm-up. Retronet PoC [stream A](POC-PLAN.md); wave 2 installs ICQ over this.

```
$ ssh lab 'labctl exec win98se "ver"'
Windows 98 [Version 4.10.2222]
$ ssh lab 'labctl exec win98se "sol"'      # launches Solitaire, visible on the exhibit
```

## The design in one paragraph

win98se already had everything needed except a listener: a working SLIRP netdev
(`n0`, guest `10.0.2.15`) with the MSTCP stack bound to its PCnet adapter. So the
channel is **the win95 warpd agent, rebuilt on a second port**. `warpnet.c` grew
an `E` verb framed byte-for-byte like `solaris/warpd.py`, which means the host
side is entirely off-the-shelf: `exec_kind: "warpd_e"` in the registry and the
existing `/root/gexec.py` client that `labctl exec` already dispatches to. No new
exec kind, no new host client, no new protocol. win98se points with a usb-tablet
and needs no pointer agent, so this binary exists **only** for `E`; it is built
`-DWARP_PORT=7788` so it can never collide with win95's live pointer listener on
`:7777`. Transport is a `hostfwd` appended to the station's EXISTING
`-netdev user,id=n0` — a netdev *backend* property, not a `-device`, so the
emulated device set is unchanged and `loadvm golden` stays valid.

| thing | value |
|---|---|
| guest agent | `C:\WARPNET.EXE` (19,968 bytes, `warpnet.c` built `-DWARP_PORT=7788`) |
| guest listener | TCP `:7788` on `10.0.2.15` |
| host endpoint | `127.0.0.1:57792` (hostfwd on `n0`, in `qemu-streamhost.sh`) |
| `exec_kind` / `exec_port` | `warpd_e` / `57792` (`registry/stations/win98se.json`) |
| host client | `/root/gexec.py` (from `streamhost/guest-agents/solaris/gexec.py`) |
| autostart | `C:\WINDOWS\Start Menu\Programs\StartUp\WARPNET.EXE` |
| agent log / scratch | `C:\WARPNET.LOG`, `C:\WNEXEC.OUT` (win95, fixed build: `C:\WNEXEC.000`…`.063`) |

Wire protocol (`E` only; `M/P/R/B` are the pointer verbs win98se never uses):

```
E <cmd>   ->  O <base64 of stdout, first 16 KB>\n X <exit code>\n .\n
V         ->  (no reply) force a display-mode reset — see "the DOS-box wedge"
```

### On Windows NT and later, and with a key

The same agent on NT runs `cmd /d /s /c "<cmd>"` with no console window and empty stdin,
and returns stdout and stderr together; the display reset is a Win9x matter and is left
out. If the guest has `C:\WARPNET.KEY`, every connection must begin with `K <token>`, the
file's first line. `labctl` sends it when `registry/local.env` has `EXEC_TOKEN_<ID>`.
winxp has a key and this build; the older stations keep the build they were given.

## The golden backup — how to undo all of this

The checkpoint was recaptured on **2026-08-20 20:03:55** with the agent running
inside it. The previous checkpoint (`golden`, 86.3 MiB, 2026-07-27 01:31:36)
lives in a byte-copy of both station disks, taken with QEMU stopped and no
process holding either image:

```
/data/gallery-guests/Win98SE/golden-backup-retronet-20260820/
    win98se-kvm.qcow2     b3fcd63a1b75934e0ed8ddbb9d51a12e4559a18c7359bcd931dc8121379677f9
    win98se-games.qcow2   9bfc838ee3b055665c68cddf8f7e7af97af03dec88878b189d59993f523db138
    SHA256SUMS
```

To roll the station all the way back: `systemctl stop streamhost@win98se`, copy
both files back over `/data/gallery-guests/Win98SE/`, revert the launcher's
hostfwd and the registry's `exec_kind`/`exec_port`, `labctl gen`, start the unit.
Nothing else was touched — no other station, no host service.

## How a command actually runs

1. `labctl exec win98se "<cmd>"` reads `exec_kind: warpd_e` + `exec_port: 57792`
   from the labctl matrix and runs `python3 /root/gexec.py 57792 "<cmd>"`
   (`scripts/labctl.d/execchan.py`, the `warpd_e` arm).
2. `gexec.py` connects to `127.0.0.1:57792`, which SLIRP forwards to the guest's
   `:7788`, and sends `E <cmd>\n`.
3. The agent takes a free output slot `C:\WNEXEC.nnn` (64 of them), runs
   `%COMSPEC% /c <cmd> >C:\WNEXEC.nnn` with `CreateProcess`, waits up to 120 s,
   forces a display-mode reset, reads the file back, deletes it and replies
   `O <base64>\n X <rc>\n .\n`.
4. `gexec.py` prints the guest's stdout and exits with the guest's exit code.

Two Win9x limits, both structural:

- **stdout only.** `COMMAND.COM` has no `2>&1` — that is an NT `cmd.exe` feature.
  DOS tools write most errors to stdout anyway.
- **no `>` of your own.** The agent appends its own redirect, and `COMMAND.COM`
  gives the last redirection on the line to stdout, so a second `>` silently
  swallows your output. `echo x >> F` writes nothing to `F`. To put a file into
  the guest, push it with `w9x-push.sh` (next section); to read one, `type` it.

Launching a Windows GUI program works and returns immediately — Win9x's command
interpreter hands a Win32 executable to the shell and does not wait. That is how
the acceptance shot was taken (`labctl exec win98se "sol"`).

### A child that outlives the call held the output file

**Root cause, proven on win95 clones 2026-12-21.** The redirect handle is
inheritable, so a program started through the channel (`start notepad`, or
anything that program starts) keeps `C:\WNEXEC.OUT` open for as long as it
lives. The next exec cannot recreate the file: it returned empty output with
rc 0, or sat on a hidden *Abort, Retry, Fail?* until the 120 s timeout. This is
the whole of "never launch a long-lived program through exec", and of the
exec channel that "stops working" some time into a session.

**Fix (`warpnet.c`, in the goldens of win95, win98se, nt4 and win2000 since
2026-12-21).** Every call
takes the first slot it can create with `CREATE_NEW` out of `C:\WNEXEC.000` to
`.063`, after sweeping the slots nothing holds any more; a slot a child still
holds is simply skipped. Failures now say what they are instead of looking like
an empty success:

| rc | text | meaning |
|---|---|---|
| 124 | `warpnet: no exit after 120 s, command terminated` | the command never returned |
| 126 | `warpnet: no free output slot` | 64 children still hold one each |
| 127 | `warpnet: CreateProcess failed` | `%COMSPEC%` did not start |

Verified: after `exec 'start notepad'` later calls return their output (slot
`.001`); with Notepad closed only `.000` is left; `exec pause` comes back after
about 125 s with the rc 124 text. On win98se, nt4 and win2000 the same build
answers `ver` and a second call with a Notepad it started still open, from a
freshly restored golden.

A stale `C:\WNEXEC.OUT` in a guest is the old build's file, held by a program
that build once started. Nothing reads it any more.

## Pushing files in: `w9x-push.sh` (KFETCH)

`streamhost/guest-agents/win9x/w9x-push.sh` copies host files into a running
Win95/98 guest over this channel, with no dialog, no reboot and no disk change:

```
w9x-push.sh <exec-host> <exec-port> <serve> <guest-dir> <file>...
  live retronet station:  w9x-push.sh 10.99.0.10 7788 ct:951:10.99.0.2:8099 'C:\DIR' f1 f2
  sandbox clone (slirp):  w9x-push.sh 127.0.0.1 <hostfwd> local:127.0.0.1:<port>:<guestfwd-ip>:<guestfwd-port> 'C:\DIR' f1
```

`ct:` serves the files from the retronet gateway CT (pct push plus a
`python3 -m http.server`, both removed when the push ends); `local:` serves on
labhost for a clone whose launcher carries
`guestfwd=tcp:<ip>:<port>-cmd:nc 127.0.0.1 <port>`. A guestfwd cannot use the
slirp host address itself; pick a free one such as `.60`.

How it gets a downloader into a guest that has none: the first push serves an
HTA and runs `C:\WINDOWS\SYSTEM\MSHTA.EXE http://<ip>:<port>/KF.HTA` (full path:
`SYSTEM` is not on the exec PATH). IE5's HTA host runs it with full trust and no
prompt, and its `FileSystemObject` writes a DEBUG script; `debug < script` then
writes `KFETCH.EXE` (`kfetch.c`, 5 KB, no C runtime, Winsock 1.1 HTTP/1.0 GET).
Every file after that is one `KFETCH <ip> <port> /<NAME> <dest>`, about 1 s each.
`KFETCH.EXE` stays in `C:\WINDOWS` so the next push skips the bootstrap; delete
it before a recapture. Names go 8.3 and upper case; a file called `PRN.*` (or
`CON`, `AUX`, `NUL`, `LPTn`, `COMn`) never lands, because DOS sends it to the
device.

### A program that talks to a Win9x system service must drop its std handles

A console program launched through this channel inherits `C:\WNEXEC.OUT` as its
stdout. If it starts a service process on first use, as the first spooler call
in a session starts `SPOOL32.EXE`, that process inherits the handle and keeps
the capture file open. Every later exec then returns empty output until the
guest is reset. `w9xprn.c` (the printer installer, used by
`scripts/build-guests/tiles/win98se-print/`) is therefore a GUI-subsystem
program that closes its std handles first and logs to `C:\W9XPRN.LOG`. Two
smaller traps: mingw-w64's C runtime startup printed nothing at all on Win98 SE,
so both tools are built `-nostdlib` with their own entry point; and
`AddMonitor` with a NULL environment fails with 1805 on Win98 SE, so pass
`"Windows 4.0"`.

## The DOS-box wedge — the one hazard, and why the agent resets the display

**Measured on the live station, 2026-08-20.** Any *transient* DOS box on this
guest — `COMMAND.COM /c …` — leaves the guest's VBE-miniport display driver with
a misprogrammed CRTC. QEMU then reports a garbled **1600x176** framebuffer
instead of the 1600x1200 desktop, and it never recovers on its own. The exhibit
is dead until something re-programs the video mode.

What it is **not** (each ruled out by experiment on the live station):

| tried | result |
|---|---|
| `SW_HIDE` on the child | wedges |
| `SW_SHOWMINNOACTIVE` on the child | wedges |
| launched by `CreateProcess` from the agent | wedges |
| launched from Start > Run | wedges |
| launched through `C:\WINDOWS\command.PIF` | wedges |
| a **persistent** box (`command`, no arguments) | **does not wedge** |

So it is the transient VDM's video grab, not the window style and not the
launcher. Only a real mode program fixes it, so the agent calls
`ChangeDisplaySettingsA(NULL, CDS_RESET)` the moment the child is reaped.
`CDS_RESET` is the load-bearing part: without it Windows compares the requested
mode against what it *believes* is current, finds no difference, and does
nothing — while the hardware is actually wrong. With it, five consecutive
`labctl exec` calls left the framebuffer at 1600x1200 and **byte-identical** to
the checkpoint fixture.

If a framebuffer ever wedges anyway (some other full-screen DOS program):

```
printf 'V\n' | nc 127.0.0.1 57792         # over the wire, no GUI needed
```

or, from the framebuffer: Start > Run > `command` (a persistent box is safe),
**Alt+Enter twice** — full screen, then back to a window, which makes Windows
reprogram the VGA — then `exit`. `loadvm golden` also fixes it but discards
everything done since the checkpoint.

## Rebuilding the agent

```
make -C streamhost/guest-agents win9x-exec     # -> win9x/warpnet7788.exe
```

Both win9x recipes share `W9FLAGS` so they cannot drift:
`-O2 -s -mwindows -march=pentium -mtune=pentium -Wl,--no-insert-timestamp`.
`-march=pentium` is required, not cosmetic — mingw's default i686 target emits
`CMOV`, which win95's `-cpu pentium` does not implement (`docs/guests/win9x.md`).
`-mwindows` keeps the agent out of the taskbar; the timestamp suppression makes
repeated builds byte-identical.

## Installing it into the guest (live, no cold boot)

The station's checkpoint is an internal qcow2 snapshot, so `loadvm golden`
reverts **the disk as well as RAM**: a file written offline into the image with
`qemu-nbd` is simply discarded at the next reset, and the first post-injection
boot would have to be a cold one (~70 min re-bake, `golden-bake.sh`) to be
captured at all. So the agent is delivered **live**, into the running guest,
through the guest's own network — which preserves the curated Notepad fixture
exactly. Win98 has no `smbd`, no CLI HTTP client and no `tftp`, but it has IE5
and SLIRP puts the host at `10.0.2.2`:

1. Serve the binary from labhost, loopback only:
   `cd <dir with WARPNET.EXE> && python3 -m http.server 58799 --bind 127.0.0.1`
2. In the guest (QMP `sendkey`, `sk.py`): Start > Run >
   `iexplore http://10.0.2.2:58799/WARPNET.EXE`
3. **File Download** dialog → `Alt+S` (Save).
4. **Save As** → type the full destination and Enter. Saving *straight into the
   StartUp folder* is what makes it autostart, in one step and with no registry
   edit and no DOS box:
   `C:\WINDOWS\Start Menu\Programs\StartUp\WARPNET.EXE`
5. **Download complete** → `Alt+O` (Open). That runs the agent for this session;
   the dialog closes itself and the desktop returns to the fixture untouched.
6. Prove it: `labctl exec win98se "ver"`.
7. Recapture with the agent running:
   `ssh lab 'checkpoint-guard recapture win98se'`. Compare the framebuffer against
   the pre-change checkpoint first — a caret-sized delta (2x15 px at the Notepad
   caret) is the only allowed difference. Never type `delvm golden; savevm golden`
   by hand: that order leaves the station with **no** checkpoint for the width of
   the window between them, and it has already cost one station its golden. The
   guard backs the disk up, stages under `cpg-staging`, proves the restore on the
   framebuffer and that the restored guest is running, then promotes —
   [`checkpoint-guard.md`](../checkpoint-guard.md).

`loadvm golden` is the undo button for every step before 7: it reverts RAM *and*
disk, so a failed attempt costs one reset and a re-run, not a re-bake. The whole
sequence above is a couple of minutes and was scripted end-to-end during
bring-up.

**Cold boot** (after a host reboot or a rebuild) does not use the checkpoint, and
that is what the StartUp-folder copy is for: Explorer runs the `.exe` there at
logon and the channel comes back by itself. The checkpoint path is the one that
matters day to day — the agent is already running inside it, so a visitor wake
has exec immediately.

## Upgrading an agent that is already running: `scripts/dev/w9x-agent-swap.sh`

A golden carries the agent as a running process, so a new build reaches a
station only by replacing that process and recapturing. Windows of this era
ships no kill command, and the file of a running program cannot be overwritten,
so the swap is done by a helper inside the guest, with no reboot and the scene
left as it was:

```
scripts/dev/w9x-ui.py --station <id> exec 'dir /s /b c:\warp*.exe'      # where it runs from
scripts/dev/w9x-agent-swap.sh '<that StartUp path>' --station <id>     # or --rig DIR
ssh lab 'checkpoint-guard recapture <id>'                              # with the station's CPG_ settings
```

The script builds both programs, puts them in the guest's CD drive
(`guest-cd.py`), copies them to `C:\` through the old agent and runs
`wswap.exe OLD NEW` (`streamhost/guest-agents/win9x/wswap.c`) as that agent's
last command. The helper ends every process with the old program's name, copies
the new build over the file and starts it; the script then reads
`C:\WSWAP.LOG` through the **new** agent, checks that a `C:\WNEXEC.000` slot
exists, deletes its files and ejects the CD. It does nothing when the running
agent already makes slots.

| station | agent path (StartUp of) | process list API | proven |
|---|---|---|---|
| win98se | `C:\WINDOWS\Start Menu\Programs\StartUp` | ToolHelp | clone, then live, 2026-12-21 |
| nt4 | `c:\WINNT\Profiles\All Users\Start Menu\Programs\Startup` | `NtQuerySystemInformation` (NT 4 has no ToolHelp) | clone, then live |
| win2000 | `c:\Documents and Settings\All Users\Start Menu\Programs\Startup` | ToolHelp | clone, then live |

win95 got the build by a fresh install instead and was not swapped this way.

Before the recapture, press Esc once: the ICQ bot greets each station about a
minute after a restore and its chat window must not be in the golden. The
recapture settings (`CPG_SETTLE`, `CPG_DIRTY_CMD`, the contact-list `CPG_MASK`)
are per station, in `docs/guests/win9x.md`, `nt4.md` and `win2000.md`; the mask
last used is in the station's `.checkpoint-mask.json`.

A clone to rehearse on is the station's QEMU line with the tap replaced by
slirp in its own network namespace
(`net=10.99.0.0/24,host=10.99.0.2,dhcpstart=<guest ip>,hostfwd=tcp:127.0.0.1:7788-<guest ip>:7788`,
started under `unshare -n`), `-loadvm golden` on a copy of the disk;
`w9x-ui.py --rig DIR` then reaches it.

## Pushing files without MSHTA: `scripts/dev/guest-cd.py` (a CD in the drive)

`w9x-push.sh` needs `MSHTA.EXE`, which came with IE5. win95 has IE4 and no
MSHTA. For a guest like that, or for a big payload, put the files on a CD:

```
scripts/dev/guest-cd.py insert --station win95 --label KIT <dir|file>...   # guest sees D:
labctl exec win95 "dir D:\"
scripts/dev/guest-cd.py eject  --station win95                             # before a recapture
```

QEMU gives every x86 station launched without `-nodefaults` an empty
`ide1-cd0`. Inserting a disc is therefore a **media change, not a device-set
change**, and `loadvm golden` stays valid. The tool builds a Joliet+RockRidge
ISO under `/data/vms/sandbox/guest-cd/` and inserts it over QMP with
`blockdev-change-medium`. `--qmp <sock>` targets a clone. It runs on labhost
and hops there from CT950. Eject before `checkpoint-guard recapture`, so that
the golden keeps an empty drive. Do not write into a checkpointed qcow2 with
`qemu-nbd` instead: `loadvm golden` restores the disk with RAM, and the change
is lost or corrupts the guest. Used by
[`win95-print`](../../guests/win9x.md#printing-to-hpm477--win95-2026-12-20-live).

Two more Win9x traps, measured on win95:
- **A batch file's own output is not captured.** COMMAND.COM leaves the
  commands *inside* a `.BAT` unredirected, so the exec returns nothing even when
  the batch worked. Have the batch write its result to a log file
  (`echo OK>> C:\LOG`). Inside a batch that does work, unlike on the exec line.
  Read the log back with a second exec.
- **`start /w` waits when it is the exec command, but not inside a batch.**
  Run `w9xprn` as its own exec. Its log's `w9xprn: exit` line remains the
  completion signal.

## What is deployed where

| repo path | live path | how |
|---|---|---|
| `streamhost/guest-agents/win9x/warpnet.c` | (source only) | `make win9x-exec` |
| `streamhost/guest-agents/win9x/wswap.c` | (source only) | `make win9x-swap`; `w9x-agent-swap.sh` builds and delivers it |
| `streamhost/guest-agents/win9x/w9x-push.sh`, `kfetch.c`, `w9xprn.c` | (run from the repo on labhost) | built on demand by the push and by the recipe that uses them |
| `streamhost/stations/win98se/qemu-streamhost.sh` | `/data/vms/streamhost/stations/win98se/qemu-streamhost.sh` | `box-deploy.sh --apply` |
| `registry/stations/win98se.json` | labctl matrix | `box-deploy.sh --apply` then `labctl gen` |

A launcher change needs no restart to be *correct* — the hostfwd is already live
on the running QEMU — but the next `systemctl restart streamhost@win98se` must
find it in the installed launcher, or the channel comes back up without its
forward. That is why the hostfwd is in the launcher and not added by hand.

## Scope

Wave 1 only: the exec channel. The guest→server `guestfwd` for ICQ
(`10.0.2.100:5190`) and the ICQ install are wave 2 (`POC-PLAN.md`), and both ride
this channel plus the same `n0` netdev — again options-only, so still
`loadvm`-safe.
