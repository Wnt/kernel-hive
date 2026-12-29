# win311 web station — the bridge as-built

**Status: LIVE.** `win311` (Windows for Workgroups 3.11, VMID 90) is on the
retronet **web plane** over a real bridged NIC on `vmbr-rn`, on **DHCP**, with a
**unique MAC**, and browses the museum corpus in **Netscape Navigator 4.08
(16-bit)** — no proxy configured, no live internet reachable. Open the station,
run Netscape from the Internet group, and `www.mrshowbiz.com` renders from the
corpus — logo, nav buttons, headlines, photo, poll widget, "Document: Done".

This is the win98se/win95 pattern ([`ICQ-STATION.md`](ICQ-STATION.md),
[`WEB-STATION-win95.md`](WEB-STATION-win95.md)) replicated on WfW 3.11; read
[`WEB-PROXY.md`](WEB-PROXY.md) for the shared addressing plane. This doc records
what is specific to win311. The station's freeze-fix history —
[`docs/lab/win311-interrupts-disabled-freeze.md`](../win311-interrupts-disabled-freeze.md)
— matters here, because the fix's ROM bytes live in the vmstate and the join
required a cold re-bake (see §The golden).

## The headline finding: everything was already on the disk

The task brief assumed win311 had no network device and no stack. Neither was
true, and **no install media was sourced**:

- The launcher already carried `-nic user,ipv6=off,model=ne2k_pci` — the NIC was
  in the golden's device set all along, leasing a slirp `10.0.2.15` it had
  nothing to talk to.
- The guest (an image with a donor-PC history on a `192.168.178.0/24` home LAN —
  `[Network] Comment=Jaap & Jol`) already runs **Microsoft TCP/IP-32** bound to
  the **RTL8029 NDIS3 driver** (`PROTOCOL.INI`: `netcard=RTL8029` /
  `DriverName=PCIND$`, `transport=tcpip-32r`; SYSTEM.INI `[386Enh]`
  `netcard=PCIND.386`, `transport=…vdhcp.386,vtcp.386,vnbt.386`). QEMU's
  `ne2k_pci` **is** an RTL8029 — the in-guest driver matches the emulated card
  exactly, which decided the NIC-model question by evidence: nothing to install,
  nothing to rebind.
- **DHCP was already enabled** (`[RTL80290] IPAddress=0.0.0.0`, `vdhcp.386`
  loaded).
- The browser shelf was preloaded: Netscape Communicator/Navigator **4.08
  16-bit** (`C:\Netscape\Comm`), Navigator Gold 3 (`C:\NETSCAPE`), IE3
  (`C:\IEXPLORE`), IE5 for 3.1x (`C:\IE5`), NCSA Mosaic 2.1 (`C:\MOSAIC`),
  WS_FTP, Forte Agent, AIM.

So the join was: backend swap (slirp→tap) + unique MAC + three offline INI edits
+ a cold re-bake. `scripts/dev/win311-retronet-stack.sh` (idempotent,
self-verifying, CRLF-preserving) is the whole in-guest prep:

1. `SYSTEM.INI [RTL80290] DefaultGateway=192.168.178.1` → empty (Lock 1 belt).
2. `SYSTEM.INI [DNS] DNSServers=` → `10.99.0.2`, `DomainName=` → `retronet.lab`
   (TCP/IP-32 prefers static `[DNS]` entries over the lease).
3. Home pages onto corpus-archived sites: Netscape 4.08 `prefs.js`
   `browser.startup.homepage` → `http://www.mrshowbiz.com/`; Navigator Gold's
   `NETSCAPE.INI` and IE3's `IEXPLORE.INI` are meant to carry the same value
   (`scripts/dev/win311-retronet-stack.sh prep` writes all three from a stopped
   disk) — see "Open item" below for why the 2026-09-14 live edit only reached
   two of the three on disk. The choice converged on `www.mrshowbiz.com`
   (76/76 bitmaps mirrored, 28 KB, no redirect/refresh scripts) after a
   render-and-stability bake-off against the corpus completeness scoring:
   `home.netscape.com` (Netscape's old default) is 100% complete but thin at
   only 19 bitmaps; `home.microsoft.com` (IE3's old default) is just 43%
   complete — 42 of 74 bitmaps missing, the reason IE3's home had to move too;
   `www.weather.com` (79/79 bitmaps, the first choice) painted beautifully in
   both browsers but carries a 6-frame animated GIF ad
   (`image.weather.com/cobrand/abcnews/weatherheadlines.gif`) that never
   settles, so `checkpoint-guard`'s idle-framebuffer-stability gate (two shots
   3 s apart must be near-identical) refused every capture attempt; the scroll
   position never moved that ad off-screen, and Netscape 4.x has no
   right-click "stop animation". `www.fortunecity.com` (92/92 bitmaps, the
   second choice) is worse: its homepage auto-navigates to an ad-server
   redirect a few seconds after load and lands on the corpus's own "not in the
   museum" 404. `www.mrshowbiz.com` (the fourth-ranked candidate) painted
   fully in both Netscape 4.08 and IE3 on the live station — logo, nav
   buttons, headlines, a photo, a poll widget, "Document: Done" — and two
   framebuffer shots 3 s apart came back byte-identical, letting
   `checkpoint-guard recapture win311` promote the scene as the new golden
   (restore-proven via `CPG_DIRTY_CMD` sending Alt+F to Netscape — win311 has
   no exec channel, so typing alone never dirtied the idle framebuffer).

   **Open item:** the live edit (Netscape's Preferences dialog and IE3's
   Options dialog, driven over QMP `send-key` — win311 has no exec channel and
   no working pointer path from outside the daemon) updated Netscape 4.08's
   `prefs.js` on disk and IE3's in-memory start page (captured correctly into
   the new golden's RAM, so IE3 opens on `www.mrshowbiz.com` for as long as
   this checkpoint keeps getting restored by `loadvm`), but IE3's own
   `WINDOWS/IEXPLORE.INI` `Home Page=` line and Navigator Gold's
   `NETSCAPE/NETSCAPE.INI` `Home Page=` line were never touched — the browsers'
   "Use Current Page" actions did not flush to those files before the capture.
   A future cold re-bake (which reads `WINDOWS/IEXPLORE.INI` and
   `NETSCAPE/NETSCAPE.INI` from a stopped disk) will now write the right value,
   since the script's constants are fixed; a from-disk IE3 relaunch on THIS
   golden before that re-bake would still read the stale `home.microsoft.com`.

## The wiring, at a glance

| | |
|---|---|
| NIC | `-device ne2k_pci,netdev=n0,mac="$RN_WIN311_MAC"` — same RTL8029-class device the golden always had; backend `-netdev tap,id=n0,ifname=win311rn0,script=no,downscript=no` (was `-nic user`) |
| **MAC** | unique, fleet scheme `52:54:00:52:4e:1b` (`.27`). Real value in gitignored `registry/local.env` `RN_WIN311_MAC`; the committed launcher carries the scrubbed placeholder `02:00:00:00:00:1b` and reads the one line at boot. **Baked by the cold re-bake** — `loadvm` restores the MAC from the vmstate regardless of `mac=` |
| Tap | `win311rn0`, persistent, enslaved to `vmbr-rn`, created + guarded by `streamhost/stations/win311/rn-tapnet.sh up` from the launcher on every start (chain `WIN311RN-IN`, scoped to the guest IP) |
| Guest IP | **DHCP** — `retronet-dhcp` reserves `RN_WIN311_MAC → 10.99.0.27/24`, DNS `10.99.0.2`, **NO router option**. Proven in-guest: `ipconfig /all` shows the MAC, the lease, DNS `10.99.0.2` and an **empty Default Gateway** |
| Stack | MS TCP/IP-32 (wolverine) over RTL8029 NDIS3 (`PCIND$`), DHCP client `vdhcp.386` — all pre-existing |
| Browser | **Netscape Navigator 4.08 (16-bit)**, `C:\Netscape\Comm\Program\netscape.exe`, home `http://www.mrshowbiz.com/`, **no proxy** — the wildcard DNS + `:80` origin serve the corpus by `Host` |
| Pointer / exec | QEMU's VMware mouse, read by our own driver `khmouse.drv` (`streamhost/guest-agents/win311/khmouse`). `KHPTR.EXE` holds COM1 for the telephone exchange. There is no exec channel |
| Launcher | `streamhost/stations/win311/qemu-streamhost.sh` (TCG, `-cpu pentium`, `pc-i440fx-11.0`, patched SeaBIOS, `-vga std`, sb16, two golden qcow2s) |

## The golden — cold re-bake, and how the SeaBIOS fix was kept

The MAC lives in the ne2k vmstate, and the old golden's lease was slirp's
`10.0.2.15`, so the join required a **cold boot on the bridge** and a fresh
`savevm golden` — which is exactly the operation that can silently lose the
INT16h freeze fix, because the patched ROM's bytes live in the vmstate too.

Kept, and proven, three ways:

1. The launcher (and the rig, `scripts/dev/win311-retronet-rig.sh`, same device
   set, `-display none`) passes `-bios
   /data/vms/streamhost/firmware/bios-256k-int16if.bin` **unconditionally** and
   refuses to start without the file — a cold boot cannot boot the stock ROM.
2. The bake boot's `/proc/<pid>/cmdline` was read back:
   `-bios /data/vms/streamhost/firmware/bios-256k-int16if.bin`.
3. The functional probe from the freeze doc ran on the very boot that was baked:
   `input-wedge-repro/irqprobe.py --launch` — **survived 366 SkiFree key edges,
   `wedged=False` every round** (stock ROM wedged at 61).

Bake recipe (reproducible): copy the live goldens to the rig dir, `qemu-img
snapshot -a golden && -d golden` both disks, `win311-retronet-stack.sh prep` the
boot disk, `COLD=1 win311-retronet-rig.sh`, wait for the desktop, verify (lease,
containment, browser, probe), re-create the scene (Gallery Games group front,
Minesweeper selected — the registry note about a maximized Notepad fixture
predates the live scene), `savevm golden` over QMP.

**Restore-proven twice** before promotion: two kill/relaunch cycles on
`-loadvm golden`; after each the guest answered at `10.99.0.27` in seconds with
**no re-DHCP**, the warpd cursor moved, and (cycle 2) Netscape rendered
`home.netscape.com` to *Document: Done*.

## Containment — proven from inside the guest (`10.99.0.27`)

| From the guest to… | Result | Lock |
|---|---|---|
| gateway CT `10.99.0.2` | **4/4 replies, TTL=64** | intra-bridge L2 (the point) |
| labhost bridge `10.99.0.1` | **4/4 `Request timed out`** | the `WIN311RN-IN` guard chain |
| internet `1.1.1.1` | **`Destination host unreachable`** | no default route (Lock 1) |

`route print` in the guest shows loopback, on-link `10.99.0.0/24`, broadcast and
multicast — **no `0.0.0.0` default entry**. The DHCP reservation withholds
option 3 and the static `DefaultGateway` was cleared, so the addressing itself
keeps the no-WAN posture.

Note the guest still runs WfW file/print sharing (`vserver.386`) and NBT on the
bridge. That is period furniture visible only to the retronet (the bridge has no
uplink and the guard chain screens labhost); NetBEUI is not loaded — only
`ms$ndishlp` and TCP/IP are bound.

## The IM plane — DONE, and it is AIM, not ICQ

**Superseded 2026-09-01.** This section used to record ICQ as assessed-and-
deferred, and guessed that the preinstalled AIM client would want the gateway's
TOC door (`:9898`). Both guesses are now retired by measurement:

- The preinstalled client is **Netscape AOL Instant Messenger 1.0.414**, a plain
  **OSCAR** client (`OSCARUI.DLL`, `OSCORE.DLL`, `OSCLOGIN.OCM`), talking to
  `10.99.0.2:5190` like everything else. TOC is not used.
- Its `AIM.INI` shipped pointing at `login.oscar.aol.com`, which the retronet's
  wildcard DNS already resolves to the gateway — so it could reach our OSCAR
  service with **no configuration at all**, which is how this started.
- No Win16 ICQ client was needed or sourced.

What it did need was a bridge, because AIM and ICQ clients cannot name each
other: AIM refuses an all-numeric screen name and ICQ 2001b silently drops a
message from a non-numeric sender. The full account, the design, and the
acceptance evidence are in
[`ICQ-STATION-win311.md`](ICQ-STATION-win311.md). The transport described in
this document was sufficient as-built and **nothing about it changed**.

## Printing to hpm477

Windows prints to the museum's HP Color LaserJet M477 (`hpm477`, `10.99.0.50`) since
2026-12-24. WfW 3.11 has a PostScript driver on its own disks but no TCP/IP print client,
so two parts are joined by a file:

- **The driver** is Microsoft's `PSCRIPT.DRV` 3.58 (disk 6). The printer description
  `HPM477.WPD` is the disks' `TKPHZR31.WPD` (Tektronix Phaser III PXi: colour, PostScript
  Level 2, plain `setpagedevice` paper commands) with the name at offset 0x14 replaced by
  "HP Color LaserJet M477". Compressed files on the disks are KWAJ; libmspack opens them.
- **The port** is a file: `C:\HP\OUT.PRN=` under `[ports]` in `WIN.INI`.
- **The sender** is ours, `scripts/build-guests/assets/win311/hpport.c` (its header holds the
  build line), started from `load=`. It takes a finished job (one that ends in `%%EOF`)
  aside and sends it to the printer's raw port 9100 through `WINSOCK.DLL`.
- **From the desktop:** **File > Print** in any program. A page from Write takes 14 s after a
  restore. Netscape 4.08 prints www.mrshowbiz.com, two colour sheets, in 90 s; about 65 s of
  that is Netscape itself, with or without Print Manager.
- **The printer answers** the Ctrl-D around each job, so a sender must read until the printer
  closes. One that closes at once resets the connection, and the job is lost.
- **How the files got in:** the guest's own FTP client fetched them from a second station's
  FTP server on the bridge; then `C:\HP` was made and `WIN.INI` replaced at the DOS prompt,
  `smartdrv /c`, Ctrl-Alt-Del. Program Manager comes back in the same scene.

## Golden lineage & rollback (FULL paths)

- **Mouse driver (2026-12-28):** recaptured with `checkpoint-guard` after our own mouse
  driver went in; the scene is the same. The walk-in seeds in
  `/data/vms/walkin/seeds/win311/` are copies of that golden, and must be: the station's
  `SH_POINTER=abs` moves nothing on an older one.
- **LIVE golden (2026-08-25):** internal snapshot `golden` in
  `/data/vms/streamhost/stations/win311/{win311-golden.qcow2,games-golden.qcow2}`
  — tap-native, MAC `52:54:00:52:4e:1b` baked, lease `10.99.0.27` baked,
  Netscape homepage set, patched-BIOS vmstate, probe-clean.
- **Pre-retronet backup (the rollback for this whole change):**
  `/data/vms/streamhost/stations/win311/{win311-golden.qcow2,games-golden.qcow2,qemu-streamhost.sh}.bak-prern-20260825`
  + `SHA256SUMS.prern-20260825` beside them. Rollback = stop
  `streamhost@win311`, restore those three over the live files,
  `rn-tapnet.sh down`, drop the `52:54:00:52:4e:1b` reservation from
  `RETRONET_DHCP_RESERVATIONS` in `registry/local.env` +
  `install-dhcp.sh --apply`, revert the registry entry, start.
- Older backups (`*.bak-stockbios-20260817T161217Z`, `*.bak-cirrus-20260727*`)
  predate the INT16h fix and/or the vbesvga display and are **not** rollback
  targets for this change.

## Gotchas specific to win311

- **NCSA Mosaic goes through the proxy door.** It predates the `Host:` header
  (same class of fault as os2warp's WebExplorer), so the seamless web answers it
  with an error. `C:\WINDOWS\MOSAIC.INI` carries `http_proxy=http://10.99.0.2:3128/`
  and `Home Page=http://www.xerox.com/`; `www.mrshowbiz.com` loads too, but its
  1998 tables fall apart in Mosaic 2.1.
- **IE5's home page is `http://www.mrshowbiz.com/`**, set in its Internet Options
  dialog (it lives in the registry, not in an INI file). The donor's
  `www.google.com/ncr` ended every start in *IEXPLORE caused a General Protection
  Fault in module USER.EXE*.
- **The pointer agent is `C:\KHPTR.EXE`, never `AGENT.EXE`.** Windows 3.x starts
  no second program with the module name of a running one, so under the old name
  the Agent newsreader in the Internet group did nothing at all.
- **Box World's icon points at `C:\SOFTWARE\WINEXTRA\BOXWORLD.EXE`** (corrected in
  the golden 2026-12-23; the donor's icon named a file that was not there). Every
  other icon in the program groups names a file that exists.
- **The `qmp-type.py` text path eats bare backslashes** (`unicode_escape`);
  type guest paths as `C:\\\\dir\\\\file` when driving installs.
- The savevm scene note in `station.env.fixture` used to describe a maximized
  Notepad; the live scene since the 2026-08-17 re-bake is the Program Manager +
  Gallery Games desktop. The 2026-09-14 `www.mrshowbiz.com` home-page recapture
  (`6e8ea366`) left Netscape and IE3 both open on top of that desktop — the
  agent that set the home pages via each browser's own dialog never closed
  either window before calling `checkpoint-guard recapture`. Fixed 2026-09-15:
  Alt+F4 (QMP `sendkey`) closes Netscape, then IE3 (the one is stacked behind
  the other), back to a clean Program Manager with every group cascaded open
  and no application window on top, then recapture. Not a guest autostart bug
  — `WINDOWS/WIN.INI [windows]` `load=`/`run=` only names `KHPTR.EXE` (the
  warpd pointer agent) and `runonc16.exe` (stock RunOnce), no browser — so nothing
  reintroduces the open window on its own; a future recapture just needs the
  same close-both-windows step first if a browser was opened to verify or
  change anything.

## Operating it

```bash
ssh lab 'bash /data/vms/streamhost/stations/win311/rn-tapnet.sh show'   # tap + guard chain
ssh lab 'bridge fdb show dev win311rn0'                                 # the baked MAC
ssh lab 'pct exec 951 -- journalctl -u retronet-dhcp | grep 4e:1b'      # the lease
ssh lab 'ping -c3 10.99.0.27'                                           # guest alive on the bridge
ssh lab 'labctl reset win311 && sleep 10 && labctl shot win311'         # golden restores to the desktop
bash scripts/dev/win311-retronet-stack.sh show /data/vms/sandbox/<ns>/rig/win311-golden.qcow2   # in-guest net config (offline copy)
```

## Why there is no exec channel

A Winsock agent that runs `COMMAND.COM /C` was tried on a copy on 2026-12-29 and left
out ([what a channel must satisfy](../EXEC-CHANNEL-SPEC.md)):

- Windows blanks the whole screen for about a third of a second each time it makes a
  DOS box, also when the box is hidden and whatever its PIF asks for.
- One hidden box that is made once and waits for work leaves the picture alone, and it
  returned output and exit codes. But once Windows is idle an answer takes 6 to 14
  seconds. The settings that were meant to be faster used CPU time all the while.
- COMMAND.COM takes 120 characters, not the 1,000 a channel must carry.
