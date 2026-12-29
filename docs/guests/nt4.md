# nt4 guest — Windows NT 4.0 Workstation SP6a

Status: **LIVE** (production streamhost station, VMID 89 / UDP 54089). The curated
checkpoint auto-logs on as Administrator to a clean accelerated
1024x768x65,536-color (16bpp) Explorer desktop, uses true absolute vmmouse
input, and resets with `loadvm golden`.

GH issue #23. Catalog: `docs/catalog/os-media-catalog.md` §4 "Windows NT rungs".

## Identity and source

- Public ID / station directory: `nt4`
- Reserved slot / UDP port: `89` / `54089`
- Archetype: `putty-lcd`
- OS: **Windows NT 4.0 Workstation, Service Pack 6a** (i386),
  preservation-licensed. NT4 still reports "Service Pack 6"; installed hotfix
  `Q246009` is the offline registry proof that this is the SP6a level.
- Media (skip-install path used): archive.org **preinstalled VMDK** —
  item `windows-nt-4.0-workstation-vmdk`, file `Windows NT Workstation 4.0.zip`
  (121 MB zip → single 458 MB monolithicSparse `.vmdk`, 8 GiB virtual, NTFS).
  URL: <https://archive.org/download/windows-nt-4.0-workstation-vmdk/Windows%20NT%20Workstation%204.0.zip>
  `qemu-img convert -O qcow2` the `.vmdk` → `nt4-golden.qcow2` (skips the installer).
  Fallback: WinWorldPC NT4 Workstation ISO (~312 MB) + full setup.

## Build and device set

- Builder: `scripts/build-guests/tiles/nt4.sh` (download → convert → offline boot.ini
  fix → framebuffer-verify).
- Canonical output: `/data/gallery-guests/Nt4/nt4-golden.qcow2`.
- Device set (catalog §4 recipe; pins matter — see gotchas):

  ```
  -enable-kvm -m 128 -smp 1
  -machine pc-i440fx-11.0,hpet=off,vmport=on -cpu pentium3
  -rtc base=localtime
  -device isa-cirrus-vga,global-vmstate=on
  -drive file=nt4-golden.qcow2,format=qcow2,if=ide
  -netdev user,id=n0 -device pcnet,netdev=n0
  -display dbus,p2p=on
  ```

### Hard gotchas (verified 2026-07-27)

1. **`-cpu pentium3`** — the host CPU model BSODs NT4. pentium3 is the newest
   model NT4's kernel tolerates.
2. **`-smp 1` (uniprocessor HAL only)** — the image ships the UP HAL; SMP → hang/STOP.
3. **`hpet=off`** — HPET disturbs NT4's HAL timer bring-up.
4. **`vmport=on`** — QEMU 11 automatically instantiates its built-in `vmmouse`
   on i8042. The preserved NT4 VMware mouse driver consumes that device as true
   absolute input. Do not add a second explicit `-device vmmouse`: QEMU 11
   rejects the duplicate because it has no second i8042 link.
5. **Pinned ISA Cirrus QEMU** — the accelerated SP6a Cirrus display driver
   requires `/opt/qemu-cirrusfix2/bin/qemu-system-i386 -L /usr/share/kvm`.
   That build contains patch 0004 for ROP1 fills and patch 0005 for ISA Cirrus
   vmstate substructure restore. Stock QEMU corrupts accelerated redraws, and a
   0004-only binary restores `loadvm golden` as blue/lavender. Rebuild and
   framebuffer-reverify the dedicated binary whenever the packaged QEMU
   version changes. Do not replace `/opt/qemu-cirrusfix`, which remains the
   separately versioned NT 3.51 dependency.
6. **`-device pcnet`** — retained as part of the Stage-1 pinned hardware
   contract. The archive's AMDPCN driver does not bind to this QEMU instance and
   is disabled in the curated checkpoint; the gallery surface needs no guest network.
7. **System partition ≤ 4 GB** — matters only for a *fresh install*; the
   preinstalled image already boots, so it is moot for the skip-install path.
8. **boot.ini ARC path — THE blocker for the prebuilt VMware image.** The image
   was built on a BusLogic **SCSI** controller, so `boot.ini` uses
   `scsi(0)disk(0)rdisk(0)partition(1)\WINNT` and expects `ntbootdd.sys` (a copy
   of the SCSI miniport). Under QEMU we present an **IDE** disk and `ntbootdd.sys`
   is absent, so NTLDR ("OS Loader V4.01") prints *"Could not read from the
   selected boot disk"*. Fix: rewrite the ARC path `scsi(0)` → `multi(0)` (both
   lines in `boot.ini`) so NTLDR reads the disk via INT13h/IDE. Applied offline
   (ntfs-3g mount of the qcow2 over qemu-nbd). The NTFS BPB geometry (63 spt /
   255 heads / hidden 63) and MBR start-CHS (`01 01 00` = LBA 63) already match
   SeaBIOS's 8 GB translation, so no MBR/VBR byte surgery is needed (unlike the
   win2000 image). `atapi.sys` is already a boot-start driver in the hive, so no
   MergeIDE / STOP 0x7B fix is required either.

## First-light (2026-07-27)

On a namespaced clone under `/data/vms/sandbox/` with the recipe above:

1. Cold boot → NTLDR "OS Loader V4.01" (proves the NT boot chain executes).
2. After the boot.ini `scsi→multi` fix → the "Microsoft Windows NT Workstation
   4.0" GUI boot splash, then the **full Explorer desktop** via Administrator
   auto-logon (My Computer / Network Neighborhood / Recycle Bin, Start bar, clock).
3. Cosmetic: a `Dr. Watson` dialog for `VMwareService.exe` (privileged-instruction
   `0xc0000096`) — the leftover VMware Tools service faulting on the VMware
   backdoor I/O port outside VMware. Harmless; Stage 2 removes VMware Tools.

## Stage-2 curation, input, and checkpoint

- Cleanup preserves `WINNT/system32/drivers/vmmouse.sys` and its `i8042prt`
  binding, but disables the crashing VMware Tools service and user programs.
  Unused archive drivers that produced the startup warning (`BusLogic`,
  `ctpcint4`, and `AMDPCN`) are disabled. Administrator auto-logon is enabled
  and the Administrator/Default/legacy profile screen savers are off.
- The SP6a `cirrus.sys` and `cirrus.dll` payloads are installed, and Display
  Properties selects adapter `Cirrus Logic ... CL 5430`, `65536 Colors`,
  `1024 by 768 pixels`, and `70 Hertz`. The production device is
  `isa-cirrus-vga,global-vmstate=on`; the PCI Cirrus device does not bind this
  NT4 miniport.
- **True absolute pointer:** `vmport=on` exposes QEMU's built-in vmmouse and the
  existing NT4 VMware driver consumes the absolute coordinates directly.
  Streamhost therefore uses `--pointer abs`, scale `1.0`, offset `(0,0)`.
  A five-position raw framebuffer grid landed within one pixel at 10/10,
  50/10, 90/10, 25/75, and 75/75 percent. The genuine UI path landed within
  two pixels at the same targets; browser Ctrl+Esc visibly opened Start.
- Reset mode is `loadvm`; checkpoint `golden` lives inside the standalone
  `nt4-golden.qcow2`. The final gate saved once, then launched three independent
  QEMU processes plus a final fresh process with `-loadvm golden`. All pre-save,
  post-save, and fresh-load idle PPMs are byte-identical at SHA-256
  `4f35ac3b50ee031543781740209f21bc9d5f30ca9ac978ca01c10b2d2c30db42`.
- Promotion proof root:
  `/data/vms/sandbox/nt4-cirrus-promote-20260728T-SAP4aj/`.
  `acceptance/` contains the three full adversarial raw-QMP runs:
  ten Notepad Page Downs, a window drag across the desktop icons, an icon move,
  the five-position pointer grid, the visible mode panel, and every fresh-load
  idle frame. `live-proof/` contains the deployed `labctl`/QMP frames and the
  decoded UI screenshots.
- The pre-promotion production disk is
  `/data/vms/streamhost/stations/nt4/nt4-golden.qcow2.bak-preHiRes-20260728T110112Z`
  (SHA-256
  `76f1fb0e11aee51ded7b8b75e203984f7a0b97d2fad5c2d3addd7b660684b487`).
- Credentials reference only (never values): `guest/nt4`.
- Rebuild/rollback source remains `scripts/build-guests/tiles/nt4.sh`; production
  always boots the station-local copy under `/data/vms/streamhost/stations/nt4/`.

## Patched-QEMU maintenance

Production pins:

```text
/opt/qemu-cirrusfix2/bin/qemu-system-i386 -L /usr/share/kvm
```

The binary is pve-qemu 11.0.2 with
`streamhost/qemu-patches/0004-cirrus-blt-rop1-fill.patch` and
`streamhost/qemu-patches/0005-cirrus-isa-vmstate-descend-substruct.patch`.
Patch 0004 is required for clean accelerated scroll and window redraw. Patch
0005 descends the ISA Cirrus vmstate substructure so a fresh process restores
the same framebuffer bytes saved by `savevm golden`. On a QEMU version change,
rebuild this dedicated path and repeat the raw framebuffer gate before updating
the station. NT4 does not need gallery-hid patch 0003 because input is vmmouse.

## Printing to hpm477 (2026-12-20)

The station prints to [`hpm477`](hpm477.md), the retronet's HP Color LaserJet
Pro MFP M477fdw at **10.99.0.50**. The checkpoint has
**"HP Color LaserJet MFP M477fdw"** installed as the only printer, so it is the
default. File → Print in Notepad, WordPad, Paint or IE sends straight to it, and
the page lands in hpm477's output bin.

| | |
|---|---|
| Protocol | **LPR Port** (`lprmon.dll`) to `10.99.0.50`, queue `lp` (hpm477's LPD takes any queue name). The job goes out as `l` (raw): PJL `ENTER LANGUAGE = POSTSCRIPT` + PostScript level 2. |
| Driver | in-box **HP Color LaserJet 5/5M PS** (`ntprint.inf` → `HPCLJ5V2.PPD` + `PSCRIPT.DLL`/`PSCRPTUI.DLL` 4.00). The test page prints in colour (4 planes). |
| Why not something else | NT4 has no Standard TCP/IP Port (that arrived with Windows 2000). The in-box "Hewlett-Packard Network Port" is DLC, not IP, and the "Lexmark TCP/IP Network Port" talks only to Lexmark MarkNet. LPR is NT4's only IP route. |

**What the archive image lacked.** The prebuilt VMware disk (see Identity and
source) had no `I386` tree. It had no `lprmon.dll` and no PostScript driver
files, so neither the LPR Port nor any PS model could be added from the GUI.
The payload is seven files, hashed in
[`scripts/build-guests/tiles/nt4-print/payload.sha256`](../../scripts/build-guests/tiles/nt4-print/payload.sha256):

- `lprmon.dll`, `lprhelp.dll`, `pscript.dll`, `pscrptui.dll` are the **SP6a**
  copies, from Microsoft's `sp6i386.exe` (archive.org item `sp6i386.`). Extract
  them with `cabextract -F <name> sp6i386.exe`.
- `pscript.hlp` and `hpclj5v2.ppd` come from the NT4 Workstation CD,
  `I386/PSCRIPT.HL_` and `I386/HPCLJ5V2.PP_` (archive.org item
  `ntwks-40-a_202109`, `NTWKS40A.iso`; single files download from
  `…/NTWKS40A.iso/I386/<name>`). Expand them with `cabextract`.
- `lprmon.reg` registers the monitor:
  `HKLM\SYSTEM\CurrentControlSet\Control\Print\Monitors\LPR Port`,
  `"Driver"="lprmon.dll"`.

Installing the "Microsoft TCP/IP Printing" network service is **not** needed.
That service is the LPD *server* (`lpdsvc`). The client side is only the
monitor DLL plus that registry key. A spooler restart loads the monitor, so no
reboot is needed and the ICQ/retronet state survives.

**Recipe** (scripts in
[`scripts/build-guests/tiles/nt4-print/`](../../scripts/build-guests/tiles/nt4-print/)):

1. `labctl reset nt4`, and hold a wake lease for the whole run.
2. Serve the payload over TFTP from the gateway CT 10.99.0.2. Use
   `tinytftp.py` (read-only, temporary) via `pct push 951` and
   `pct exec 951`. Stop it and delete the files afterwards: nothing serves TFTP
   there normally.
3. Run `stage.sh 10.99.0.12 7788 10.99.0.2` on labhost. Over the exec channel it
   runs `tftp -i` for each file into `C:\PRNSRC`, copies the two LPR DLLs into
   `system32`, runs `regedit /s lprmon.reg` and `net stop/start spooler`.
   NT4's `copy` has no `/y`.
4. Run `gui.sh <qmp.sock> <shotdir>`. It drives the Add Printer wizard by
   keyboard only, because window positions differ between runs: My Computer →
   Add Port → LPR Port → New Port (`10.99.0.50` / `lp`; OK sends the LPD
   queue query, which the printer must answer) → model HP / "HP Color
   LaserJet 5/5M PS" → name → Not shared → test page Yes → Files Needed
   `C:\PRNSRC`. The UK guest layout types `\` with qcode `less`.
5. Confirm the test page arrived in hpm477
   (`curl -s http://127.0.0.1:31477/api/pages`), then answer Yes. Close the
   Printers window, drag the HiveBot window clear of the icons, and run
   `labctl exec nt4 "rmdir /s /q C:\PRNSRC"`.
6. Run
   `CPG_SETTLE=20 CPG_MASK="846,84,162x186 ICQ 2001b contact list…" checkpoint-guard recapture nt4`.
   The contact list repaints as other stations come and go, and the mask is
   recorded in `.checkpoint-mask.json`.

**Worked out on a clone** first. That clone was the live qcow2 with the same
guest device set and the netdev backend swapped to slirp
`net=10.99.0.0/24,host=10.99.0.2,dhcpstart=10.99.0.12,tftp=<payload>`, so the
guest's retronet lease and addresses work unchanged. It also forwarded
`guestfwd=tcp:10.99.0.50:515-cmd:python3 lpd-capture.py`.
**Trap: only the `cmd:` form works for LPD.** libslirp forks the command once per
guest connection, so the script's exit closes the guest socket. lprmon's
Add Port query waits for that close. A `tcp:` chardev guestfwd is one
long-lived stream with no per-connection close, and the Add Port dialog hangs
forever on OK. Registering the port through the registry
(`LPR Port\Ports\10.99.0.50:lp`, `Server Name`/`Printer Name`) does not work
either: lprmon did not enumerate it after a spooler restart.

**Proof (2026-12-20):** the live test page came out as hpm477 page 41 in colour
("Windows NT Printer Test Page … Printer name: HP Color LaserJet MFP M477fdw,
Port name(s): 10.99.0.50:LP, Data format: RAW"). The recapture was restore-proven
byte-identical, and a `labctl reset nt4` afterwards shows the printer in the
Printers folder.

## What a visitor clicks (2026-12-23, LIVE)

Repaired in the golden by
[`nt-visitor/install-nt4.sh`](../../scripts/build-guests/tiles/nt-visitor/install-nt4.sh)
(run on labhost over the exec channel, right after `labctl reset nt4`):

- "Free AOL & Unlimited Internet" (desktop, Favorites, Start menu; from the ICQ
  installer) opened a page the retronet does not have. It now opens
  `http://free.aol.com/`.
- Internet Explorer 5's home page was a local file from an older version and its
  search page a dead address: now `www.microsoft.com/misc/mstw/`
  ([`START-PAGES.md`](../lab/retronet/START-PAGES.md)) and `search.retronet`. Its
  window opened under the ICQ window, which stays on top, so its close button could
  not be reached: it now opens 700 pixels wide, clear of ICQ.

The Administrator profile has no Internet Explorer icon or menu item. A visitor gets
to the browser by the AOL icon, or by an address in Start, Run.

Recaptured with the mask above, `CPG_SETTLE=8` and
`CPG_DIRTY_CMD='labctl exec nt4 "start notepad"'`.

## Fax

(408) 555-0196 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 ("Standard 14400 bps Modem",
Class 1). WinFax PRO 10; its controller is in Startup and answers by itself. The phone book has
every other machine. Made by hand in the checkpoint on 2026-12-24.

- **Control Panel's Modems did not open, and said nothing.** ICQ 2001b had put a Windows 9x
  `cfgmgr32.dll` (25,600 bytes) in `system32`. SP6a does not carry the right one; it is
  `I386\CFGMGR32.DL_` on the NT 4.0 CD (58,128 bytes unpacked). ICQ works with it too.
- Send with an empty cover page opens an empty page to fill in: write a note first.
- The line needs `late_connect`.
- **Look at the address before a recapture** (`labctl exec nt4 "ipconfig /all"`: 10.99.0.12 from
  10.99.0.2). A rig with QEMU's own network hands out `.15`, which is tru64's, and no name
  server; the checkpoint keeps it. Cure: `ipconfig /release & ipconfig /renew`, then recapture
  (2026-12-25).

## Start state: Paint and WordPad within reach

The start state keeps the HiveBot chat window **open**, moved right of the icon columns
(2026-12-26). A message always arrives within half a minute of a start, and a closed
window opens again at the upper left, over the Paint and WordPad icons. So before a recapture drag its
title bar to about 280,121; do not close it. Mask the contact
list: `CPG_MASK="843,65,165x210 ICQ contact list"`.
