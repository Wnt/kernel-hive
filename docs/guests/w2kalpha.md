# w2kalpha — Windows 2000 RC2 (build 2128) for Alpha AXP on es40

**Status: live streamhost station** (registered 2026-08-11). The second non-QEMU
x11 station after [`irix`](irix.md): the es40 AlphaServer ES40 emulator
runs Windows 2000 RC2 for Alpha **headless** (no window, no X server),
publishes its framebuffer to shared memory (`SH_CAPTURE=shm`) and takes input
on a mamectl/1 unix socket (`SH_INPUT_BACKEND=mamesock`).

Working-session history and the optimization record live in
[`docs/lab/research/w2kalpha-HANDOFF.md`](../lab/research/w2kalpha-HANDOFF.md)
(entry point), `alpha-nt-add.md` §10 (A/B results log, the 24h-mission 2×
record), and `es40-tuning-research.md`.

## Media and acceptance

- **OS**: Microsoft Windows 2000 Professional, **build 2128 (RC2), Alpha AXP**
  — September 1999, the last Windows ever built for Alpha (the port was
  cancelled with Compaq's August 1999 exit from NT-on-Alpha; RC2 never
  shipped). Preserved beta media, operator-supplied ISO staged as
  `/data/vms/streamhost/assets/w2kalpha/w2k.iso`. Not in Git, never commit it.
- **Emulator**: es40 (AlphaServer ES40 emulator), **fork `Wnt/es40`**, local
  labhost checkout `/data/vms/sandbox/ALPHA-nt/es40src`. The production binary is
  the fork build staged as `assets/w2kalpha/es40` with its shared-lib tree
  under `assets/w2kalpha/root/` (the station does not depend on any scratch area).
- **Acceptance state**: autologged-on 1280×1024 desktop; the framebuffer is
  the only proof (shm frame, never the serial log).

## Fork features the station depends on (all in `Wnt/es40` main)

| commit | what |
|---|---|
| `66c5b2f` | shm framebuffer export (`src/gui/shmfb.h`, `ES40_SHM_PATH`) — headless capture, pixel-exact |
| `849039a`+`6986997` | mamectl/1 input socket (`src/gui/ctlsock.h`, `ES40_CTL_SOCK`) — keys + open-loop abs pointer |
| `0e22e9f` | JIT deliverability-gated int kicks + chain-granular IRQ drain + compile-on-2nd-encounter — **2.37×** interactive throughput (Computer Management launch 24.4 s → 10.3 s, n=8) |
| `6a525d1` | media-mailbox lock-free poll (−24.7% boot) |
| `ab75e70`,`d73e4dc` | savestate fix + `ES40_RESTORE` — the instant-resume path the station now resets through |
| `fc82f05` | host-freeze re-anchor — makes idle-pause SIGSTOP safe (composes with restore) |
| `a09816d` | savestate: 8514/A accelerator state + NIC host pointers + skip the SRM decompress on restore — **the commit that made restore usable** |

Build: `cd es40src/src && make -j6` (ccache). One fork commit added a virtual
to `CDisk` — always clean-rebuild across it (stale objects are vtable-broken).

## Device set (`assets/w2kalpha/es40.cfg`)

tsunami system, `ev68cb` CPU at 800M, `memory.bits = 29` (512 MB), pinned
`time = "1999-11-01"` + `arc_year_compat` (W2K RC2 expects a 1999-plausible
ARC clock), `ali` southbridge with `vga_console`, `ali_pmu`, `sym53c810` SCSI
(disk0.0 = writable `img/nt.img`, disk0.4 = `w2k.iso` cdrom), `s3` VGA
(Trio64 ROM `rom/86c764x1.bin`), two TCP serial ports **21964/21965** (es40
listens; the tile's `pumps.py` connects and drains — es40 blocks on startup
until BOTH have a client). SRM/flash/dpr ROMs under `rom/`. `mouse.absolute =
true`. No `ali_usb` (W2K polls it hot — upstream es40 issues #114/#169).
**`dec21143` NIC at `pci0.4`** (pcap backend on the veth `w2kalpha-g`) — added
2026-08-11 for the guest telnet exec channel (see
[Telnet exec channel](#telnet-exec-channel)); since 2026-08-23 its host end
`w2kalpha-h` is enslaved to the **OFFLINE retronet bridge `vmbr-rn`**
(`rn-tapnet.sh`, called from `x11-runtime.sh`), so the guest is a retronet host on
DHCP (reserved `10.99.0.17`) browsing the period corpus web — contained behind the
fail-closed `W2KALPHARN-IN` guard chain, **never on the LAN's L2** and with no route
off `10.99.0.0/24`. The unique `mac=` it now carries lives in the es40 savestate, so
a `mac=` change needs a **cold-boot re-bake**. See
[`docs/lab/retronet/w2kalpha-retronet.md`](../lab/retronet/w2kalpha-retronet.md).

Since 2026-08-24 the golden also carries the fleet's **x86 ICQ 2001b**, run on
Alpha by FX!32/Wx86 and signed in as UIN `50010` — transplanted rather than
installed (the installer will not finish here), with the account configured on
an x86 config bed and its files carried across. See
[`docs/lab/retronet/ICQ-STATION-w2kalpha.md`](../lab/retronet/ICQ-STATION-w2kalpha.md).

Changing the DEVICE SET does not invalidate the seed (it is a plain disk
image, not a savestate) but DOES orphan `golden.axp` — **re-bake the
checkpoint after any device-set change**. (Rebuilding the *emulator* is a
different thing and does not orphan it; see the es40 note below.) ([Checkpoint restore](#checkpoint-restore)).
Host-side config that is NOT part of the device set — the serial port numbers,
the pcap adapter name, file paths — does not orphan it (proven 2026-08-16 by
restoring the same checkpoint under different ports and a different veth).

## Seed

`assets/w2kalpha/nt.img` (4 GiB, sym53c810 disk image), lineage
`/data/vms/sandbox/ALPHA-nt/milestones/m5-1280/` — clean 1280×1024 autologon
snapshot, taken before the dev rig's working disk was corrupted (the seed is
a separate clean copy; the rig is retired). The launcher never opens it for
write: every launch reflink-copies it.

**Active Desktop Recovery wart — FIXED 2026-08-11.** The seed used to
intermittently cold-boot into "Active Desktop Recovery" (an IE error page over
the desktop). The current seed (recaptured 2026-08-11) has "Show Web Content"
unchecked in `desk.cpl` and a plain wallpaper, so the recovery page no longer
appears — verified clean on 4/4 cold boots. The pre-x86prog seed is preserved
on labhost as `assets/w2kalpha/nt.img.bak-prex86prog-20260811` for rollback (and
`es40.cfg.bak-nonic` is the device set before the NIC was added).

### What else the 2026-08-11 recapture captured in

- **FX!32 / x86 translation populated.** Several x86 Win32 apps were run once so
  FX!32 profiled and cached them to native Alpha code; **`x86prog`** (System
  Properties → Advanced → Performance → "x86 Program Optimization", or run
  `x86prog`) now lists them at 100%: **Winamp 2.5e** (`Winamp.exe`, installed to
  `C:\Program Files\Winamp` with the MP3 + Disk Writer plugins), the Winamp
  installer, and Solitaire / FreeCell / Minesweeper / Calculator / Notepad
  (x86 copies under `C:\Apps`). Winamp 2.5e was installed on a throwaway x86
  win2000 clone and the program folder copied in offline — its own installer
  will not complete on the Alpha (see the interactive-x86 note below).
- **Guest static IP + Telnet Server auto-start** for the exec channel below.

**dxdiag is the clearest architecture view.** `dxdiag` (DirectX Diagnostic Tool)
System page reports the processor outright as **"Alpha 21264 Model A - Pass 2"**
— far more legible than System Properties' `DEC-221264` string. It is the new
gallery hero (`spa/public/posters/w2kalpha/dxdiag.webp`), with `x86prog.webp`
alongside it.

## Runtime (station dir `/data/vms/streamhost/stations/w2kalpha/`)

`x11-runtime.sh` (tracked: `streamhost/stations/w2kalpha/x11-runtime.sh`) —
kill-by-pidfile, fresh `work/` + reflink seed copy, then headless es40
(`SDL_VIDEODRIVER=dummy`, `ES40_SHM_PATH`, `ES40_CTL_SOCK`) + `pumps.py` on
the serial pair. **The es40 pid lives in `mame.pid`** — that is the shared
x11-runtime contract name (`ensure-station-x11.sh` liveness = pid alive AND shm
non-empty; `stop-station-x11.sh` tears down the same pidfiles), not a claim that
es40 is MAME. `pumps.py` self-exits on any serial-socket EOF/error so a stale
pump can never hold the ports.

- **Reset = `relaunch`, restored from the checkpoint** (2026-08-16): a
  service restart reflink-copies the golden `nt.img` AND hands es40 the
  `golden.axp` savestate baked from that same image (`ES40_RESTORE`), so a
  reset lands on the pristine desktop **~3 s after exec** (~15 s end to end
  through the systemd unit) instead of the old ~80 s cold boot. The pair is
  atomic by construction — serial-menu option 5 is save-and-exit, so no guest
  write can land between the state file and the image — and the guest writes
  only to the per-launch copy, so it stays coherent forever. **Rollback is
  removing `assets/w2kalpha/golden.axp`**: the launcher cold-boots on its own,
  no edit needed. See [Checkpoint restore](#checkpoint-restore).

- **Idle auto-pause is ON** (2026-08-11): the daemon SIGSTOPs es40 (pid from
  `mame.pid`, cmdline guard `assets/w2kalpha/es40`) after 60 s with no
  session, SIGCONTs on the next visit; warmup 30 s (was 120 s, sized for the
  cold boot the checkpoint restore replaced). Safe since fork commit `fc82f05` (`host_freeze_reanchor`): a
  wall-clock gap ≥ 5 s at a cc sync point is recognized as a host-side pause
  and every guest-visible clock (RPCC, Cchip interval timer, TOY/RTC, ACPI PM
  timer) re-anchors, so the guest resumes exactly where it stopped — the QMP
  stop/cont semantics the QEMU stations get. Before that commit a pause handed
  the guest the whole gap as a clock jump (the reason this stanza was held
  back at registration). The staged `assets/w2kalpha/es40` binary must be at
  or after `fc82f05`.
- Scratch clones: namespace EVERYTHING (dir, shm, socket, and the two serial
  ports — the production station owns 21964/21965 via es40's listen bind).

## Input

- **Keyboard: PASS** (framebuffer-proven: Start menu, Run dialog, full
  `desk.cpl` control-panel drive over the socket, 2026-08-11). Key fields are
  Bochs-style names (`ctlsock.h` `field_to_bxkey`): `Left Win`, `Left Ctrl`,
  `Tab`, `Enter`, `Space`, `Cursor *`, `F1`..`F12`, …
- **Pointer: open-loop absolute, and pixel-exact — but ONLY from a client that
  holds its ctlsock connection open.** Two earlier notes here were wrong. The
  first blamed Windows pointer acceleration; it is not that (the guest is already
  1:1 — `HKCU\Control Panel\Mouse` reads `MouseSpeed=0`, `MouseThreshold1=0`,
  `MouseThreshold2=0`, `MouseSensitivity=10`). The second concluded "the believed
  position does not track the real one"; that is not it either. **The cause is a
  race in `ctlsock.h`**: every new connection schedules a paced corner-home
  (`m_home_polls = max(w,h)/96 + 4` = 17 gui-thread polls, ~⅓ s at 50 Hz), and
  `move_abs` **returns early — silently dropping the request — while that home is
  pacing, while `handle_line` still acks `OK`**. A tool that connects, sends one
  `MOVEA` and disconnects loses the move and leaves the cursor where the home slam
  put it, so results look random. Measured 2026-08-24 on the live station at
  1280×1024, using a left-button drag as readback (Explorer's rubber band shows
  both true endpoints, since the shm framebuffer does not capture the software
  cursor):

  | Client style | `MOVEA 200 150` → drag → `MOVEA 400 300` |
  |---|---|
  | one connection held open, 8 s settle first | band drawn **(200,150)→(400,300)** — exact |
  | one-shot per verb (`labctl mctl` ×3) | **no band**; cursor parked at `(0,0)` |

  So **`labctl mctl` cannot do pointer work on this station** (one process = one
  connection = one dropped move); use a held-open client. **Visitors are
  unaffected** — the streamhost daemon keeps one long-lived mamesock connection
  and resends the current target continuously, so the first post-home move lands.
- **This station's es40 predates the pointer-gain fix its sibling has.**
  `assets/w2kalpha/es40` (built 2026-08-16 20:48) is older than fork commit
  `936760c` ("ctlsock: per-guest pointer gain", which also fixed PS/2 `0xe6` Set
  Scaling 1:1 being recorded as 2:1): `strings … | grep -c ES40_POINTER_GAIN` is
  **0** here and **2** for `assets/tru64/es40`, and the pointer lands 1:1 on this
  guest either way. The two stations no longer run different builds: since
  2026-08-24 both run one binary from the pin, built by
  `scripts/build-guests/emulators/build-es40.sh`.

  **Rebuilding does NOT orphan `golden.axp`** — an earlier note here said it did,
  and that was wrong. An es40 savestate is a per-component struct dump tied to
  struct LAYOUT, not to the binary, and every commit crossed so far touches only
  the GUI-layer `ctlsock`, which registers no saved component. Proven in
  production 2026-08-24: this station was swapped onto `19678ad`, the golden pair
  re-hashed byte-identical after the swap, and it restored to the full desktop
  with ICQ signed in as `50010`. The pointer was re-verified afterwards — eight
  one-shot targets, 8/8 exact — because the jump also brought `936760c`'s change
  to PS/2 `0xe6` (Set Scaling 1:1) handling. A future commit that touches a saved
  component's struct WILL orphan it, silently: es40 has no binary↔savestate
  guard. See [`ES40-FORK-BRIEF.md`](../lab/ES40-FORK-BRIEF.md).
- Client for hand-driving: `/data/vms/sandbox/ALPHA-nt/uibench/ctltest.py
  <ctl.sock> <script>` (`K`/`TYPE`/`MOVEA`/`DOWN1`/`SLEEP` verbs);
  screenshots via `uibench/shmread.py <fb.shm> <out.png>`. **ctltest only types
  letters, digits and a few punctuation chars** — for `=`, `%`, `"` etc. drive
  the guest over the telnet channel instead.

## Telnet exec channel

`labctl exec w2kalpha "<cmd>"` runs a command in the guest and returns its
**captured stdout + exit code** — the same contract as the ssh/warpd/serial
stations. Wiring:

- **Transport:** the `dec21143` NIC (`pci0.4`, pcap backend) on the veth
  `w2kalpha-h`/`w2kalpha-g`. Since 2026-08-23 `w2kalpha-h` is enslaved to the
  retronet bridge `vmbr-rn` (`rn-tapnet.sh`) and the guest is on **DHCP, reserved
  `10.99.0.17`** (DNS `10.99.0.2`, no default route); labhost dials the telnet
  server at **`10.99.0.17:23` over the bridge**, and the guest only ever replies
  toward labhost (ESTABLISHED), so the `W2KALPHARN-IN` guard chain leaves the
  channel working. (Before 2026-08-23 this was a host-only `172.31.64.0/30` veth,
  guest static `172.31.64.2`; see
  [`w2kalpha-retronet.md`](../lab/retronet/w2kalpha-retronet.md).)
- **Guest side (captured):** the W2K **Telnet Server** is set to auto-start, with
  **NTLM off** so a plain login works, and the Administrator password is blank.
- **Helper:** `streamhost/guest-agents/w2kalpha/w2ktelnetexec.py` → labhost
  `/root/w2ktelnetexec.py`. It refuses telnet option negotiation, logs in
  (prompt-driven), wraps the command in `errorlevel`-bearing sentinels, and
  renders the W2K VT100 *console* stream (absolute cursor moves) back to plain
  text. `labctl`'s `exec_kind: telnet_e` routes to it.
- **Known limitation:** `dir /b "<quoted path with spaces>"` returns empty (a
  W2K console quirk for that exact form); every other command form — quoted
  paths, spaces, `%VARS%`, `if exist`, 8.3 short paths — works. Also the server
  is single-threaded, so keep exec calls sequential.

**Interactive-session x86 DOES work — from Start ▸ Run.** An earlier note here
claimed the opposite (that x86 apps launch only from the *telnet* network-logon
session and fail with "The system cannot find the path specified" from the
interactive auto-logon console, so x86 GUI apps could never be shown on the
framebuffer). That was disproved on 2026-08-23: the x86 `C:\Apps\sol.exe`
launched from **Start ▸ Run** in the interactive session opens Solitaire *on the
framebuffer*, and the x86 ICQ 2001b installer launched the same way runs its
full GUI wizard there. Whatever produced the original failure was a property of
that particular launch path, not of FX!32 in the interactive session. x86 GUI
apps therefore CAN be exhibited. (`x86prog`, a native Alpha app, still lists what
FX!32 has translated.) Evidence and the FX!32 inventory:
[`docs/lab/retronet/ICQ-STATION-w2kalpha.md`](../lab/retronet/ICQ-STATION-w2kalpha.md).

## Verification (the release gate that was run)

1. Framebuffer: `shmread.py` frame is a 1280×1024 desktop (not black, not the
   ARC/AlphaBIOS screen) ~3 s after exec (restore) — and a **new** window must
   paint in FULL: open Notepad over the ctlsock and check the frame, menu bar
   and client area are all there, not just the title bar (that fragment
   pattern is the accelerator-state bug, fixed in `a09816d`).
2. Input: keyboard verbs over `ctl.sock` visibly drive the guest (dialogs
   open/close in the framebuffer).
3. Reset: `systemctl restart streamhost@w2kalpha` (or `reset-tile.sh
   w2kalpha`) lands the pristine desktop from a fresh reflink copy + the
   restored checkpoint, ~15 s end to end.
4. NIC: `labctl exec w2kalpha "ver"` returns the version banner — the restored
   guest transmitting is what used to SIGSEGV es40 (`a09816d`).

## Rollback

- Station off: `systemctl stop streamhost@w2kalpha` (ExecStop kills by pidfile).
- ICQ-window golden (2026-12-24, the current one): the set before it is kept as
  `assets/w2kalpha/{nt.img,golden.axp,rom}.bak-icqwin-20261224`, hashes in
  `SHA256SUMS.bak-icqwin-20261224`. Stop the station, move the three back, start it.
- ICQ Start-menu golden (2026-12-23): the set before it is kept as
  `assets/w2kalpha/{nt.img,golden.axp,rom}.bak-icqmenu-20261223`, hashes in
  `SHA256SUMS.bak-icqmenu-20261223`. Stop the station, move the three back, start it.
- ICQ-shortcut golden (2026-12-23): the set before it is kept as
  `assets/w2kalpha/{nt.img,golden.axp,rom}.bak-icqlnk-20261223`, hashes in
  `SHA256SUMS.bak-icqlnk-20261223`. Stop the station, move the three back, start it.
- Printer golden (2026-12-20): the pre-printer set is kept as
  `assets/w2kalpha/{nt.img,golden.axp,rom}.bak-preprint-20261220`. Restoring it
  is three `mv`s over the live set and a station restart.
- Checkpoint: `rm assets/w2kalpha/golden.axp` → the launcher cold-boots (put
  `SH_IDLE_PAUSE_WARMUP_SECS` back to 120 if that becomes permanent). No
  pre-instant-restore copies of the binary, disk, ROM or station files are
  kept any more — a cold boot runs the current `nt.img` + `rom/`.
- Binary: control builds `es40.O3`, `es40.pgo` and `es40.lto` are on labhost in
  `/data/vms/sandbox/ALPHA-nt/es40src/src/`; the fork's commits are
  individually revertable (each was A/B-verified in isolation).
- Registry: set `enabled: false`, regenerate, republish the runtime manifests
  (three documents: `serve/tiles.json`, `webroot/gallery-manifest.json`,
  `serve/golden-manifest.json`).

## Printing to hpm477

The golden carries a network printer, **"HP Color LaserJet MFP M477
(retronet)"**, set as the default: a visitor prints from any app's File ▸ Print
(Notepad's Ctrl+P is the quickest) and the sheet lands in the output bin of the
emulated [`hpm477`](hpm477.md) at `10.99.0.50`.

| | |
|---|---|
| Port | Standard TCP/IP Port `IP_10.99.0.50`, **RAW 9100**, SNMP off |
| Driver | in-box **"HP Color LaserJet PS"** from `ntprint.inf` (Alpha `PSCRIPT5.DLL` + `HP__CLJ1.PPD` out of `Driver Cache\alpha\driver.cab`, no media needed) |
| Job | PJL `ENTER LANGUAGE=POSTSCRIPT` + PostScript 3 from Pscript 5.0 |
| Proven | 2026-12-20: a Notepad page printed live, then again after a restore of the new golden, both in the bin |

RC2 has no `prnport.vbs` (`reg.exe` neither), so the recipe makes the port in
the registry and lets `printui.dll` do the rest. It was typed into an
interactive `cmd` window through the visitor input path
(`scripts/dev/station-drive.py`), with the `.reg` file shown on screen and
checked before the import:

```
>C:\p.reg echo REGEDIT4
>>C:\p.reg echo.
>>C:\p.reg echo [HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Print\Monitors\Standard TCP/IP Port\Ports\IP_10.99.0.50]
>>C:\p.reg echo "Protocol"=dword:00000001
>>C:\p.reg echo "Version"=dword:00000001
>>C:\p.reg echo "HostName"=""
>>C:\p.reg echo "IPAddress"="10.99.0.50"
>>C:\p.reg echo "HWAddress"=""
>>C:\p.reg echo "PortNumber"=dword:0000238c
>>C:\p.reg echo "SNMP Community"="public"
>>C:\p.reg echo "SNMP Enabled"=dword:00000000
>>C:\p.reg echo "SNMP Index"=dword:00000001
regedit /s C:\p.reg & net stop spooler & net start spooler
start /wait rundll32 printui.dll,PrintUIEntry /if /b "HP Color LaserJet MFP M477 (retronet)" /f %windir%\inf\ntprint.inf /r "IP_10.99.0.50" /m "HP Color LaserJet PS"
start /wait rundll32 printui.dll,PrintUIEntry /y /n "HP Color LaserJet MFP M477 (retronet)"
del C:\p.reg & exit
```

The `printui /if` step takes about five minutes on the emulated Alpha. Then
the live station was baked with the serial bake (below).

Traps found on the way:

- **Do not script this over the telnet channel.** The W2K telnet server's
  console drops an immediately repeated keystroke (`WINNT` arrived as `WINT`,
  `>>` as `>`), which silently corrupts the `.reg` file. It also runs commands
  in a non-interactive session, where `printui /if` hangs.
- **The `/y` default lands in the interactive user's hive.** The telnet login
  is a different profile, so `HKCU\...\Windows\Device` read over `labctl exec`
  is empty even when the default is set. Check the print dialog instead.
- A clone on its own veth needs `ethtool -K <veth> tx off rx off` on both ends,
  as `rn-tapnet.sh` does. Without it the pcap NIC passes ICMP but drops every
  TCP SYN, because checksums are left to an offload that never happens.
- Each restore makes ICQ reconnect, and HiveBot then opens a message window.
  That comes from the bot, not from the golden.

## Checkpoint restore

The station resets by restoring a **checkpoint**: `assets/w2kalpha/golden.axp`,
an es40 savestate baked from `assets/w2kalpha/nt.img`. The two are a PAIR —
restoring a state onto a disk the guest kept writing to bugchecks NT (STOP
0x7B), which is why the bake exits the emulator in the same breath as the save.

**Re-bake** (after any guest change you want visitors to see, or any device-set
change) — in a namespaced clone under `/data/vms/sandbox/`, never on the live
station:

1. Cold-boot the clone from the current `nt.img` (`ES40_RESTORE` unset) and
   drive it to the state you want, framebuffer-verified — **a bake is only as
   good as the frame you baked it at** (an early bake once captured the logon
   dialog, and every restore then came back to the logon dialog).
2. Send a telnet `IAC BREAK` (`\xff\xf3`) on serial0 — the clone must have been
   launched with a `serial-menu` file in its directory, which sets
   `ES40_SERIAL_BREAK_MENU=1` — and answer **5** —
   "save state to autosave.axp and exit". All device threads are stopped for
   the menu, so no guest write can land after the save.
3. The clone's `work/img/nt.img` + `work/autosave.axp` (+ `work/rom/`, whose
   `dpr.rom`/`flash.rom` are rewritten on exit) are the new coherent set.
   Stage them as `nt.img`, `golden.axp` and `rom/` — write to a temp name and
   `mv` into place so a running es40 never has its mapped binary/image
   truncated — keeping `.bak-<reason>-<date>` copies of what you replace.
4. Restart the station and re-run the verification list above.

**Baking the RUNNING live station** (a scene that needs the real retronet, such
as ICQ signed in or a print queue proven against `hpm477`): use
[`scripts/dev/es40-serial-bake.py`](../../scripts/dev/es40-serial-bake.py)
`w2kalpha` on the box. Create `stations/w2kalpha/serial-menu` and restart the
station before you drive it, and remove the file after the bake. It is the same option 5, reached by borrowing pumps.py's
serial0 socket with `pidfd_getfd(2)`, and it hard-links every file es40 writes
into `stations/w2kalpha/bakehold/` before the save so the relaunch's
`rm -rf work` cannot take them. Copy that set out, **prove the restore on a
namespaced clone**, then stage it as in step 3.

**Never bake with the ctlsock `SAVEST` verb.** It runs `SaveState` from the gui
thread while the CPU thread keeps executing, so the ~5 s save tears guest
memory. Measured 2026-12-20 on the live station: of five `SAVEST` bakes (each
with the disk copied under `SIGSTOP` the instant the verb acked), four restored
to **STOP 0x19 BAD_POOL_HEADER** and the fifth restored to a desktop that hung
within seconds (no ping, keyboard buffer full). The serial bake of the same
scene restored cleanly and printed. The 2026-08-24 ICQ golden was baked with
`SAVEST` and happened to survive.

**The ICQ shortcuts (2026-12-23).** The two desktop links came from the x86 config bed
and carried a `%ProgramFiles%\ICQ` environment block; here that variable is
`C:\Program Files`, not `C:\Program Files (x86)`, so both opened "not accessible". They
were made anew in the guest by a script over `labctl exec`, which writes no such block
(`"She"+"l"+"l"` and `"Set"+"tings"` avoid the doubled letters the telnet console drops):

```
echo Set s=CreateObject("WScript.She"+"l"+"l"):d="C:\Documents and Set"+"tings\Kernel Hive\Desktop\":p="C:\Program Files (x86)\ICQ":Set k=s.CreateShortcut(d+"ICQ.lnk"):k.TargetPath=p+"\Icq.exe":k.WorkingDirectory=p:k.Save:Set j=s.CreateShortcut(d+"ICQ Shared Files.lnk"):j.TargetPath=p+"\shared files":j.WorkingDirectory=p:j.IconLocation=p+"\ICQSharedFiles.ico":j.Save >C:\f.vbs
cscript C:\f.vbs & del C:\f.vbs
```

Baked with the serial bake, restored on a clone in its own network namespace (no contact
with the live ICQ account), then staged; on the live station both icons open.

The five links under Start, Programs, ICQ named `C:\Program Files\ICQ` outright, a folder
that does not exist here. A second bake the same day made them anew the same way, with
target and working folder under `C:\Program Files (x86)\ICQ`. ICQ, License Agreement,
NetDetect Agent and Database Converter were opened from the menu (the converter asks to
close ICQ first, which is its own message). Uninstall ICQ was not run, only its target
checked. Before the bake, read and close HiveBot's message: an unread one is saved too.

**The ICQ window (2026-12-24).** It used to open half drawn: no contact list, buttons in
the wrong place. Neither the emulated graphics card nor FX!32 was at fault. ICQ places its
parts in one `BeginDeferWindowPos` batch that starts with the banner, an ActiveX control
(`{9F9012BA-E55B-11D3-ADE7-0090270D8F00}`). That control was registered under its short name
from the x86 config bed, `ICQHTT~1.OCX`; the ntfs-3g copy of the folder has no short names,
so the control never loaded, its window was NULL and the whole batch was dropped. The fix
is the long path in both values, written over `labctl exec`, then a Windows restart:

```
echo Set s=CreateObject("WScript.She"+"l"+"l"):k="HKCR\CLSID\{9F9012BA-E5"+"5B-1"+"1D3-ADE7-0"+"090270D8F0"+"0}\":p="C:\Program Files (x86)\ICQ\icqht"+"tpcontrol.ocx":s.RegWrite k+"InprocServer32\",p,"REG_SZ":s.RegWrite k+"To"+"olboxBitmap32\",p+", 1","REG_SZ" >C:\f.vbs
cscript C:\f.vbs & del C:\f.vbs
```

The golden carries ICQ signed in with its window open. It was baked on a clone in its own
network namespace that held a private copy of the ICQ server, with the gateway's MAC address.

Restore is ~1.5 s of actual work; the launcher's `ES40_RESTORE` also makes es40
skip the ~30 s SRM decompress (the console it inflates is overwritten by the
restored memory image anyway).

## Remaining work (tracked in w2kalpha-HANDOFF.md)

- **ICQ can hang while it starts or shuts down.** One of three cold boots left ICQ's main
  thread waiting, using no CPU, where the banner control is created; a second ICQ started
  from the desktop icon then only spins. Main, Shut Down hung twice, both times on an
  ICQ started before the window fix; it is untried since. The cause is not known. A reset cures it, and visitors get a running ICQ
  from the checkpoint. A cold start of ICQ takes about nine minutes until it is online.
- A single far pointer move can stop short while the guest is busy; the next moves
  correct it. A script on `ctl.sock` must go in steps of about 250 px, and in one
  connection: every new connection homes the pointer to the top left corner. The right
  button is `DOWN2`/`UP2`.

seed polish + re-capture (1:1 mouse) → then flip `reset.mouse` after a
MOVEA/DOWN1 proof; guest de-bloat. PGO is measured and declined: ~1–2% on
the post-JIT build, not worth the profile upkeep
([es40-pgo-measurement.md](../lab/research/es40-pgo-measurement.md)).
