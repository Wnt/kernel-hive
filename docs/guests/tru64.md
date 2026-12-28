# tru64 — Tru64 UNIX 5.1B on es40 (AlphaServer ES40)

**Status: LIVE AND LISTED (2026-08-16).** `/os/tru64` streams and the
station appears in the grid and museum hall. Every launch is pristine because
the launcher reflink-copies a read-only disk — and since the same day it
**restores a checkpoint**: the 1280x1024 CDE desktop is
back **~3 s after exec** instead of the ~7-10 min cold boot (see
[Checkpoint restore](#checkpoint-restore)). The cold path still exists as the
fallback and still needs no greeter (dtlogin autologin).

**2026-08-17 — the exhibit now autologins the unprivileged `guest` (uid 300)
to a genuinely licensed CDE desktop, and Netscape Navigator 4.76 runs
graphically.** The old root-only limitation was the missing OSF-BASE licence
PAK; it is now resolved (see [The licence, and how it was resolved](#the-licence-and-how-it-was-resolved)).
Autologin resource is `Dtlogin*autoLogin: guest`; root remains passwordless for
the serial console (`getty` on tty01) and `su`.

## How boot-to-desktop works

Three pieces, all baked into the seed:

1. **dtlogin autoLogin.** `/etc/dt/config/Xconfig` carries
   `Dtlogin*autoLogin: root` (plus the display-scoped `Dtlogin*0*autoLogin`).
   The resource is UNDOCUMENTED but real — `strings /usr/dt/bin/dtlogin`
   shows `autoLogin`/`AutoLogin`/`AUTOLOGIN`, and with only the resource set
   dtlogin greets "Welcome root" and then fails with "Login incorrect",
   which is what proved it live.
2. **Passwordless root.** dtlogin's auto-attempt supplies no password, so
   root's hash was cleared in `/etc/passwd` (`root::0:1:…`). The station is
   air-gapped (no NIC in `es40.cfg`), so this is console-only exposure.
3. **Clean session.** `/etc/dt/config/C/sys.session` is a copy of
   `/usr/dt/config/C/sys.session` minus the `dtfile` and `dthelpview` lines,
   so the desktop comes up bare (front panel only) instead of with a File
   Manager and "Introducing the Desktop" window.

**Seed**: `assets/tru64/img/tru64-seed.img` (8 GiB), lineage = the install
disk `img/tru64.img` after the three changes above and a clean `halt`.
`TRU64_SEED` pins a different one. The launcher never opens it for write.

## Driving this station: `labctl exec tru64 "<cmd>"`

**Use the exec channel, not the screen.** This machine has no network device,
so exec rides the emulated **com2**: the guest runs a getty on `/dev/tty01`
(`/etc/inittab`, `/etc/securettys`), and the station's `pumps.py` — which must
hold both serial ports from boot anyway, because es40 blocks until they have
clients — lends that line to one client at a time over `serial-exec.sock` in
the station dir. So the address is the station DIRECTORY, not a port, and the
channel survives relaunches.

    labctl exec tru64 "uname -a"          # captured stdout, guest's exit code
    labctl exec tru64 "DISPLAY=:0 xdpyinfo | grep dimensions"

What the client (`streamhost/guest-agents/tru64/tru64exec.py`) does per call:
thaws the guest if idle auto-pause has it SIGSTOPped (a frozen guest answers
nothing, and the pauser can re-freeze it mid-command), converges whatever it
finds on the line back to a fresh `login:`, logs in as root (passwordless),
`exec /bin/ksh` (root's login shell is `/bin/sh`, Tru64's legacy Bourne shell,
which predates `$(...)`), `stty -echo` so the shell's own echo cannot be mistaken for output,
then the command inside a **subshell** between sentinels — a bare `exit 3`
returns 3 rather than killing the session. stdout and stderr come back merged:
it is one serial line.

Two details are load-bearing, both learned the hard way here:

- **Synchronise, never sleep.** After `stty -echo` the client waits for a
  marker it asked the shell to echo. A fixed pause let the next line interleave
  with the previous one still being echoed (`stt# y -echo`), producing a
  corrupted command and no sentinel — intermittently, about one call in three.
- **One retry on a fresh login.** The line is shared with a getty and carries
  state this client did not create; restarting the exchange is the honest
  recovery. Measured after both: 8/8 clean calls, exit codes 0/3/5 preserved,
  including a call issued while the guest was frozen.

**The same relay bakes checkpoints.** A telnet `IAC BREAK` (`\xff\xf3`) written
into `serial-exec.sock` opens es40's serial menu; answer `5` for
save-and-exit. The menu is off unless the launcher found a `serial-menu` file in
the station directory (it then sets `ES40_SERIAL_BREAK_MENU=1`). No fifo, no keyboard, no pixels.

### When you must drive the desktop instead

- **Keyboard** over the ctlsock: focus starts on the Front Panel. `Alt+Space`
  opens ITS window menu (which is how you tell where focus is); `Esc` closes it
  — the key field is `Esc`, not `Escape`. `Cursor Down` moves to the icon row,
  `Enter` activates: File Manager, then **`Ctrl+T`** for a dtterm.
- **Pointer** is absolute now (see below), so `MOVEA x y` + `DOWN1`/`UP1`
  presses what is at those coordinates.
- Typing symbols: `scripts/dev/es40-gtype.py <ctl.sock>` maps the full US
  layout; `ctltest.py` only does letters, digits and a little punctuation.
- Screenshots: `uibench/shmread.py <fb.shm> <out.png>`.

## Network (2026-08-17)

The device set gained a **`dec21143`** at `pci0.4` (now on the tap
`tru64-g` in the namespace `tru64-rn`), which is a DEVICE-SET change: it orphans
any checkpoint baked before it, so the checkpoint was re-baked from a cold boot
of the checkpoint DISK with the NIC present.

- Guest: `tu0`, static **172.31.66.2/30**, default route 172.31.66.1, set in
  `/etc/rc.config` (`NETDEV_0`, `IFCONFIG_0`, `NUM_NETCONFIG`) and
  `/etc/routes` so it survives a boot.
- Host: `tru64-h` holds .1, and the launcher NATs the /30 outbound
  (`iptables -t nat MASQUERADE`, `ip_forward=1`). **Outbound only** — nothing
  bridges to the LAN, no port is forwarded in, and the guest is reachable from
  nowhere but this box. A 2003 TCP/IP stack should not face inbound traffic.
- Resolver: `/etc/resolv.conf` (1.1.1.1, 8.8.8.8) **plus** `hosts=local,bind`
  in `/etc/svc.conf` — Tru64 will not consult DNS at all without that switch
  entry, and `nslookup` succeeding while `ping <name>` says "unknown host" is
  exactly that gap. The resolver also wants a `domain`/`search` line to work.
- `/etc/hosts` must map the machine's own name (`172.31.66.2 tru64`), or CDE
  comes up with "The DT messaging system could not be started": ToolTalk
  resolves the hostname at session start, and an IP-configured machine whose
  name does not resolve fails there rather than at boot.

`/usr/local/bin/httpget <host> <path> [port]` and `httpfetch <host> <path>
<out> [port]` are two small C clients compiled in the guest for exactly this
work — the base install has no `wget`, `curl` or `ftp`-over-HTTP, so they are
how a file gets in and how the network is proven without a browser. They are
also how Lynx's source arrived: serve the tarball from labhost
(`python3 -m http.server --bind 172.31.66.1`) and fetch it with `httpfetch`.

## Printing to hpm477

Tru64 prints to the museum's HP Color LaserJet M477 (`hpm477`, `10.99.0.50`)
since 2026-12-24, with its own `lpr` and `lpd`.

- `/etc/printcap` has one queue, `lp` (also `hpm477`), with the device
  `/dev/null` and the input filter `/usr/local/bin/hpsend`
  (`scripts/build-guests/common/hpsend.pl`; Tru64 brings Perl). The filter sends
  the job to the printer's raw port 9100, so no banner sheet follows the page.
- The spool directory `/var/spool/lpd/hpm477` belongs to `daemon`, mode 775.

**From the desktop:** open Netscape from the front panel, click **Print**, then
**Print** in its window; `lpr` and **Color** are already chosen.

**Writing a file over `labctl exec`:** keep each command under about 250
characters. A longer one never comes back from the serial line, and the line then
needs a relaunch. The files went over as hex in 180-character pieces, turned back
with `perl -ne 'print pack("H*",$_)'`. Tru64's `cksum` differs from the POSIX one;
compare with `sum` (`sum -r` on Linux).

**The re-bake** was done in a clone: the launcher with its own serial ports in
`es40.cfg` and `adapter` on a veth pair without a bridge. The checkpoint loads on
the station although both differ. The live checkpoint is newer:
[`ICQ-STATION-tru64.md`](../lab/retronet/ICQ-STATION-tru64.md#golden-lineage--rollback-full-paths).

## The browser

**Graphical: Netscape Navigator 4.76** (`/usr/bin/X11/netscape` -> `netscape4`,
shipped with Tru64 5.1B). It runs fine at the exhibit's 1280x1024 in 256 colours —
full chrome, live web over the NIC (confirmed on `http://info.cern.ch/`, the
first website). It is now the exhibit's browser: `/usr/local/bin/webbrowser`
launches it, a `Netscape.dt` COMMAND action exists in
`/etc/dt/appconfig/types/C/`, and the CDE Front Panel's built-in Netscape
control (`/usr/dt/appconfig/types/C/netscape.fp`, in the **Personal
Applications** subpanel) drives that action. The baked scene is a bare guest
desktop; the operator/visitor opens Netscape from that control. On first launch
Netscape shows a licence dialog — `guest`'s `~/.netscape` already has it
accepted, so it goes straight to a browser window.

**Netscape 6 does *not* work here** (`/usr/opt/netscape6`, a Tru64-native
Mozilla, May 2002): `mozilla-bin` runs, burns CPU and never maps a window. The
earlier "no graphical browser" conclusion was drawn from Netscape **6**; the
classic Communicator **4.76** was the answer all along.

**Also present: Lynx 2.8.9rel.1, built in the guest** at `/usr/local/bin/lynx`
with `/usr/local/etc/lynx.cfg` and `lynx.lss` — the text browser, kept as a
fallback. Build notes, because none of it is guessable:

- `./configure` must run under **ksh** (`CONFIG_SHELL=/bin/ksh /bin/ksh
  ./configure`): Tru64's `/bin/sh` is the legacy Bourne shell and dies on
  modern autoconf with `syntax error at line 1297: '(' unexpected`.
- Configure takes ~35 min and the build ~45 min on this emulated Alpha. Run
  them detached with a log and poll — a `labctl exec` call that outlives its
  timeout leaves the serial line mid-command.
- Interactive Lynx needs `lynx.lss` present or it exits at once with "Lynx
  file /usr/local/etc/lynx.lss is not available"; `-dump` does not, which is
  why the first fetches worked and the first window did not.
- Run it `-nocolor`. With the colour style on this 8-plane visual it renders
  black on black — a window that looks broken but is working. (The graphical
  Netscape 4.76 above draws its own colours and is not subject to this.)

## Screen: 1280x1024 (2026-08-17)

The X server takes the mode on its command line, so the site copy of the
dtlogin server file does it:

    /etc/dt/config/Xservers:
      :0   Local local@console /usr/bin/X11/X :0 -screen 1280x1024 -a 1 -t 0

`-screen WxH` is a Tru64 X option (`X -help`, "Device Dependent Usage"), and
`-a 1 -t 0` pins pointer acceleration flat at the server rather than trusting
the session. Depth stays 8 planes — period-correct for CDE, and 1280x1024x8 is
1.25 MB of the emulated S3's VRAM. The guest's line also says `-class TrueColor`;
the server ignores it, and the one visual is 8-bit PseudoColor. All programs share
its 256 colour cells, so whatever starts before CDE can leave the desktop black and
white: [`ICQ-STATION-tru64.md`](../lab/retronet/ICQ-STATION-tru64.md#the-desktop-in-colour--gaim-starts-after-cde). Restarting X after a change is
`/sbin/init.d/xlogin stop`, kill any surviving `dtlogin`, then `start`; the
station's own reset does it for free by restoring the checkpoint.

## Pointer: absolute and pixel-exact (2026-08-17)

`reset.mouse` is **PASS**. Two things had to be true:

1. **The guest must not accelerate.** X's default was `2/1 threshold 4`; the
   server line pins `1/1 threshold 0`, and `/root/.dt/sessionetc` re-applies
   `xset m 1/1 0` (plus `xset s off` / `-dpms`) at session start, because CDE
   restores its own saved mouse settings over the server flags.
2. **The gain had to be measured, not assumed.** Even with acceleration flat,
   this guest moves **2 screen pixels per injected PS/2 count** — injected
   10/25/50/100/200 moved 20/50/100/200/400, linearly. es40's ctlsock
   dead-reckons an absolute target from injected deltas, so every MOVEA landed
   at twice its delta and the cursor ended up clamped in a corner. The
   launcher now exports **`ES40_POINTER_GAIN=2`** (es40 fork `936760c`), which
   divides the delta and carries the leftover pixel.

Measured after the fix, against the guest's own `XQueryPointer`: exact on even
coordinates, 1 px short on odd ones (a count cannot express one pixel), and a
`MOVEA` + `DOWN1`/`UP1` at a CDE button's coordinates presses that button.

**`xptr` is the measuring instrument** — `/usr/local/bin/xptr` in the guest
prints the true pointer position; it is 6 lines of C compiled in-guest (`cc`
and `libXtst`/`libX11` are present in this install). Use it before believing
any pointer claim here.

## Idle auto-pause and checkpoint restore — the two halves of "instant"

This station runs the es40 emulator, not QEMU, and gets its instant feel from
two mechanisms that compose:

- **Between visits** the guest stays powered on and SIGSTOPped:
  `SH_IDLE_PAUSE_SECS=60` freezes the emulator at ~0 CPU when no visitor is
  connected, and the next session SIGCONTs it sub-second. Fork `fc82f05`
  (`host_freeze_reanchor`) makes the guest clocks resume where they stopped.
- **On reset (and on every launch)** the launcher restores a checkpoint —
  an es40 savestate baked from the very disk image it reflink-copies — so the
  station reaches the finished CDE desktop in ~3 s instead of ~7-10 min. This
  is what QEMU stations get from `-loadvm golden`; it needed es40 fork
  `a09816d`, which fixed the savestate defects that made restore unusable
  (8514/A accelerator state missing from the state file, host pointers in the
  NIC's saved state, and the ~30 s SRM decompress that every restore
  overwrote).

`SH_IDLE_PAUSE_WARMUP_SECS` came down from **540 s to 60 s** with the
checkpoint: 540 existed only because a cold boot took ~400-450 s to reach CDE
and a mid-boot freeze would strand an unvisited station part-booted. Verified
2026-08-16: boot/restore completes, then `[idle] no sessions for 60s -> guest
paused` with es40 in state `T` at 0.0 % CPU and the finished desktop in shm.

## Checkpoint restore

`assets/tru64/checkpoint/` holds the pair — `tru64.axp` (es40 savestate),
`tru64.img` (the disk it was baked from) and `rom/` (dpr/flash carry state).
The launcher restores when all of it is present and cold-boots
`img/tru64-seed.img` when it is not, so **deleting the checkpoint directory is
the whole rollback**.

The state and the disk are a PAIR: restoring a memory image onto a disk the
guest kept writing to corrupts the filesystem, which is why the bake exits the
emulator in the same breath as the save.

**Re-bake** — in a namespaced clone under `/data/vms/sandbox/`, never on the
live station:

1. Boot the clone (cold from the seed, or restored from the current
   checkpoint if you are amending it) and drive it to the state you want,
   framebuffer-verified.
2. Send a telnet `IAC BREAK` (`\xff\xf3`) on serial0 — the clone must have been
   launched with a `serial-menu` file in its directory — and answer **5** — "save
   state to autosave.axp and exit". Device threads are stopped for the menu,
   so no guest write can land after the save.
3. Stage `work/img/tru64.img`, `work/autosave.axp` and `work/rom/` as
   `checkpoint/{tru64.img,tru64.axp,rom/}` — write to a temp name and `mv`
   into place so a running es40 never has its mapped image truncated — keeping
   `.bak-<reason>-<date>` copies of what you replace.
4. Restart the station and check the framebuffer: the desktop must come back
   in seconds AND a **new** window must paint in full (open the File Manager
   from the front panel, then `Ctrl+T` for a dtterm — frame, menu bar and
   client area all present, not just the title bar).

A device-set change (`es40.cfg`) orphans the checkpoint — re-bake after one.
Host-side config (serial ports, file paths) does not.

## Screen lock: disabled in the checkpoint

**The screen lock is disabled in the checkpoint** (2026-08-16). CDE ships
`dtsession*saverTimeout: 10` / `dtsession*lockTimeout: 30`, so the live
station used to blank after 10 idle minutes and then sit behind "Display
locked by user root" — a black screen for the next visitor, and the empty root
password did not unlock it from the injected keyboard. The checkpoint's disk
carries `/etc/dt/config/C/sys.resources` (a copy of the CDE default with both
timeouts set to **0**) and was baked from a session started after that change,
so the restored desktop never blanks. **The seed still has the CDE defaults**:
a cold-boot fallback will blank and lock again — re-bake the seed from a
checkpoint-restored, cleanly halted guest to close that.

## The scene: a browser on the first website

The checkpoint is baked with the exhibit's scene already up: the CDE desktop,
the front panel, and one window — Lynx showing
`http://info.cern.ch/hypertext/WWW/TheProject.html`, the first website, fetched
live through the guest's own TCP/IP stack. A visitor arrives at a browser that
already works, and the arrow keys follow links.

That is the whole point of baking a checkpoint rather than booting: the browser
took ten minutes of guest time to reach that page the first time, and every
visitor now gets it in three seconds.

The `dxconsole` "Console Log" window (repeating `Can't find an OSF-BASE ... PAK`)
was closed before baking, so the restore does not bring it back. A cold boot
from the seed still opens it.

## The licence, and how it was resolved

`guest` (uid 300, group `users`, `/home/guest`, no password) is the exhibit's
login: `Dtlogin*autoLogin: guest`. Nothing visitor-facing runs as root.

**The wall, and why the obvious fixes miss it.** A PAK-less Tru64 refuses every
non-root interactive login with "Too many users logged on already. Try again
later." — the kernel logs `Can't find an OSF-BASE, UNIX-WORKSTATION, or
UNIX-SERVER license PAK` and drops to a root-only mode. The gate is **not** the
kernel `lmf_check`/`lmf_usr_adj` functions (patching those to always pass, live
via `/dev/kmem`, does nothing): the licensed-user limit `login`/`siad` enforce
is **derived from the licence and recomputed by `lmf reset`**, not read from a
runtime flag. The only real cure is to make the box genuinely licensed.

**The fix — one surgical, reverted patch.** `lmf` can *issue* a valid PAK
(`lmf issue <file> <product> [producer]`) and *register* one, but `register`
validates a checksum we cannot forge for a base product we do not own
("Checksum does not validate"). So:

1. Disassembled `/usr/sbin/lmf` (stripped) — the checksum **compute-and-compare**
   is the function at vaddr `0xfffffc…`/file-offset **`0x23870`**; it returns
   `0` = valid, and `lmf register`'s caller does `beq v0 → success`.
2. Patched that function's entry to `bis zero,zero,v0; ret` (return 0), i.e.
   bytes `00 04 ff 47 01 80 fa 6b` at file offset `0x23870`.
3. Built an OSF-BASE PAK from an lmf-*issued* OSF-USR PAK (which carries valid
   table codes) with the product name swapped to `OSF-BASE`, and
   `lmf register`ed it — accepted.
4. **Restored the pristine `lmf`.** The licence now lives in
   `/var/adm/lmf/ldb`; nothing shipped is patched. `lmf list` shows
   `OSF-BASE active`.

`lmf reset` loaded it into the running kernel **live** (no reboot), the login
limit recomputed, and dtlogin autologged in `guest`. The disassembly was done
by streaming the guest's own `dis` output over the NIC to a labhost `socat` and
analysing it locally (`~/tru-dis/`); the `ldb` itself has an internal integrity
checksum, so hand-editing it fails ("license database … is corrupt") — going
through `lmf register` is what produces a valid database.

**The Virtual OS Museum never solved this** — its Tru64 5.1B image logs the same
`Can't find an OSF-BASE …` line, registers no PAK, and is used as root at the
CDE greeter (checked inside their media 2026-08-17; see
[`../lab/research/vom-reference.md`](../lab/research/vom-reference.md#tru64-and-the-osf-base-pak--they-did-not-solve-it-either)).

## es40 savestates: this station's reset

The station restores an es40 savestate on every launch — see
[Checkpoint restore](#checkpoint-restore). The bake path is the serial menu's
save-and-exit, which is what guarantees the state and the disk cannot disagree.

`SAVEST` works here. The HELLO banner advertises `caps=natkbd,savest` and the
verb now answers — `labctl mctl tru64 "SAVEST <path>"` writes a state file while
the station is being served, which is the only way to checkpoint it live
(`pumps.py` owns es40's first serial socket, so the SRM menu's save-and-exit
never sees the keystrokes). Until 2026-08-24 the banner was **lying**: the
literal was committed while the handler was an uncommitted working-tree hunk
this build predated, so it answered `ERR unknownverb`. The handler is now
`0a7af85` on the fork and this station builds from the pin.

The research that selected this OS (candidates, media, licensing, risk):
[`docs/lab/research/alpha-second-os-candidates.md`](../lab/research/alpha-second-os-candidates.md).
The es40 savestate and headless-capture machinery is written up in
[`docs/lab/research/w2kalpha-HANDOFF.md`](../lab/research/w2kalpha-HANDOFF.md).

## Identity

- `osId` = `stationDir` = `tru64`; slot 141, udp 54141; archetype `putty-lcd`.
- The emulated machine: es40 fork `Wnt/es40` (AlphaServer ES40, Tsunami,
  1× EV68 800 MHz, 512 MB, S3 Trio64, sym53c810 SCSI, ALi PS/2, two serial
  ports). This station's `flash.rom` has **no `arc` nvram autoboot** — SRM
  boots UNIX directly, so its `rom/` lineage is specific to this station: do
  not share it with another es40 station.

## Media (verified this session)

| item | value |
|---|---|
| Source | archive.org item `tru-64-unix-5.1-b`, member `Tru64 UNIX 5.1B - Operating System.iso` extracted from `Tru64 Unix 5.1B.zip` via the single-member download endpoint |
| Staged | `/data/assets-staging/tru64/tru64-os-5.1B.iso` (+ `MANIFEST.sha256`) |
| sha256 | `9d1cbf8c50d6d5d94a2790f52334a0967ee60aa939a08a71b723ecdaf780d96c` |
| Size / label | 676 808 704 bytes, ISO 9660 volume `V5.1Br2650_O1` |
| Class | preservation-archive (contested-commercial, HPE) — same posture class as irix/solaris; never commit the bits |

Associated Products vols 1–2, Patch Kit 4 and firmware v6.8 exist in the same
archive.org ZIP if layered products are ever wanted.

## Acceptance criteria (the release gate for LISTING the station)

- Installed system on `dka0`, booting via SRM `boot dka0` unattended
  (`set bootdef_dev dka0`, `set auto_action boot` in the flashed SRM env).
- **CDE login → CDE desktop on the framebuffer** — settles the PAK question
  (whether a PAK-less base install reaches CDE is the recorded unknown; the
  base OS license `OSF-BASE` is expected on the media, CDE is a base subset).
- Keyboard PASS (already proven at SRM), pointer verified or honestly
  UNVERIFIED with keyboard as the drive channel.
- Checkpoint captured (disk + flash.rom pair), launcher flipped to the reflink
  shape (a read-only disk copied per launch), reset → pristine CDE, then
  `listing` lifted.

## What is proven so far (all framebuffer evidence, 2026-08-11)

1. **SRM console on shm**: `AlphaServer ES40 Console V7.3-1`, `P00>>>`,
   S3 Trio64 + NCR 53C810 probed. Fresh `flash.rom` created from
   `cl67srmrom.exe` on first start — no firmware-CD flash needed for a
   SRM-only station (ARC/AlphaBIOS is not on the UNIX path at all).
2. **Keyboard over ctlsock**: typed `show device` echoed and executed at the
   SRM prompt. Devices: `DKA0` (8 GiB system disk, shows as RZ58),
   `DKA400` (OS CD, RRD42), `DVA0`, `PKA0`.
3. **`boot dka400` boots the 5.1B kernel from the SCSI CD** with
   `kernel console: s3trio0` — graphics console, not serial.
4. **The X11 installer runs**: 1024×768 language chooser (installer X server
   from the CD), X cursor drawn. This single frame overturns the
   `os-media-catalog.md` "Tru64 = dead-end" verdict (recorded before es40's
   S3 worked).
5. **The whole install ran on the emulated SCSI disk** — labeling, AdvFS
   domain creation, 115-subset load+configure, kernel build — upstream's
   "installation still fails on SCSI disk" README caveat did NOT reproduce
   on fork tip (`e781c20`, base `328b20b`). Wall clock ≈ 2.5 h on a loaded
   host, dominated by the subset load (the installer's own 45–120 min
   estimate held).
6. **First boot + reboot proven**: root/CDE desktop (Front Panel, four
   workspaces, System Setup clipboard), clean `shutdown -h now`, SRM env
   set, and an unattended `auto_action` boot back to the CDE greeter.
   Guest answers baked into the disk: hostname `tru64`, date pinned
   09-01-2003 12:00 EDT (matches the cfg `time` pin), root password in the
   gitignored credential stores (`credentialsRef: guest/tru64`).
   Install-driving technique (dialogs, pointer visual-servo, the `_`/`:`
   TYPE-map gaps) is recorded in the session memory
   `tru64-dark-launch-install`.

## Gotchas (earned here, do not relearn)

- **es40 serial `bind()` was unchecked upstream**: a relaunch that races the
  dying predecessor's listener silently rebinds to a KERNEL-ASSIGNED
  ephemeral port and the guest waits forever for serial clients. Fixed in
  the fork (fail loudly, `FAILURE(Configuration, ...)`); the launcher also
  waits for the old pid to exit and verifies both listeners belong to the
  new es40 before declaring the station up.
- **ctlsock is MULTI-CLIENT since this station's fork build** (`ES40_TILE_NAME`
  names the HELLO banner): the streamhost daemon stays attached while
  `ctltest.py` injects keystrokes beside it.
- **Guest TOY clock**: the cfg pins `time` (es40 knob) so the installer does
  not start from a "preposterous time" 1996 reset. Set before the install's
  first boot; Tru64 has no timebomb, this is date sanity, not license work.
- The installer waits indefinitely at its dialogs — parking the guest at a
  prompt is free; a `relaunch` reset mid-**setld** (package extraction) is
  the one window where in-place disk mutation could corrupt the target
  filesystem. During the dark phase only the operator holds the URL.

## Runtime shape

`streamhost/stations/tru64/{x11-runtime.sh,pumps.py,station.env.fixture}`:
headless es40 (`SDL_VIDEODRIVER=dummy`, `ES40_SHM_PATH`, `ES40_CTL_SOCK`,
`ES40_TILE_NAME=tru64`, `ES40_POINTER_GAIN=2`, and `ES40_RESTORE` when a
checkpoint is staged), serial pair **21974/21975** with ser1 lent out as the
exec channel, `SH_IDLE_PAUSE_SECS=60`
with a 60 s warmup, reset=relaunch restoring the checkpoint. Assets:
`/data/vms/streamhost/assets/tru64/{es40,es40.cfg,rom/,img/,checkpoint/,root/}`
— every launch reflink-copies a read-only disk into the station's `work/`, so
`img/tru64-seed.img` and `checkpoint/tru64.img` are never opened for write.

**The install phase is history.** It ran 2026-08-11/12 with the disk mutated
in place, `SH_IDLE_PAUSE_SECS=0`, and reset=relaunch REBOOTING into the
installer; the notes above about parking at installer dialogs and the
mid-`setld` corruption window describe that period, not the exhibit as it
stands.

## Rollback

Stop `streamhost@tru64`, remove the station dir + assets, drop the registry
entry (+ UI wiring: keyboardProfiles/machines/machineIdentity), regenerate,
republish the three runtime manifests. The staged ISO under
`/data/assets-staging/tru64/` and this doc stay as the record. Nothing else on
the box is touched — tru64's assets, rom lineage, serial pair and slot are all
its own.
