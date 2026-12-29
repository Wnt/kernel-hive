# Kernel Hive — verified install-media & boot-recipe catalog

> **The living list is on GitHub: the [`wishlist` label](https://github.com/Wnt/kernel-hive/issues?q=is%3Aissue+is%3Aopen+label%3Awishlist).** One
> ticket per system or machine that the museum lacks. This document stays the
> place for media and boot recipes.

A **verified installation-media + boot-recipe catalog** for candidate operating
systems that could join the OS gallery. The current roster is registry-derived;
`python3 scripts/stations-registry.py count` reports it. For each candidate OS it records
**where the install media lives**, its **licensing posture**, the **format**,
whether a **ROM** is needed, an approximate **size**, an **effort/feasibility/
museum-value** score, the exact **boot recipe** (QEMU flags or emulator command),
and the **gotchas** — the URLs and boot commands are the point of this document.

## How it was produced

Research done **2026-07-08** by a fan-out of 11 parallel agents (10 OS-family
researchers + 1 synthesis) that **WebFetched and verified download URLs** and
install writeups, cross-checked against the two earlier fork drafts, and returned
structured per-OS entries. This doc folds all 10 family returns (69 OS entries)
into one reference.

- **`mediaVerified: true`** means the agent actually fetched the download page /
  file / API and confirmed it resolves to the claimed media. **`false`** means the
  source was confirmed to *exist* via search snippets or is gated (dev-account,
  Anubis/anti-bot, TLS bug) but the exact file was not opened this pass —
  re-verify before building. Both states are called out per row (`✓` / `~`).
- Availability is current as of the July 2026 assessment; **re-verify the media
  links before building.** Preservation-archive links are for genuinely
  discontinued software.

### The constraint that drives every difficulty score

<!-- folded in from gallery-os-expansion-candidates.md (2026-07 restructure) -->

streamhost captures a **QEMU framebuffer over dbus**, on an **x86-64, no-GPU** host
(KVM for x86 guests, TCG for other architectures). That yields three regimes:

- **x86 + a VGA framebuffer** → drops straight into the existing pipeline.
- **Non-x86 but a QEMU target with a framebuffer** (m68k, PPC, SPARC, HPPA, MIPS, ARM,
  RISC-V) → works, but TCG-slow and finickier.
- **Serial/3270-only, or needs a non-QEMU emulator** (SIMH, Hercules, Previous, VICE,
  gxemul, POSE, vendor SDK emulators) → the emulator runs **host-native** on
  labhost with its own video backend disabled, and streamhost captures its
  framebuffer directly (the Tier-3 path proven by `irix` and the nine converted
  MAME stations). This unlocks entire wings (teletype UNIX, mainframes, 8-bit
  home computers, most mobile/watch OSes) at roughly **69% of the cost** of the
  kiosk it replaces.

> **Policy update, 2026-08-17 — "needs-bridge" is now a PoC label, not a plan.**
> Every row below that this catalog scored as `needs-bridge` was written when a
> captured-Linux kiosk was the delivery form. It no longer is. A kiosk is
> allowed only as a throwaway step to prove an emulator reaches a desktop; the
> shipped station is always **direct framebuffer capture + input forwarding**.
> Read `needs-bridge` as "needs a non-QEMU emulator, therefore Tier 3
> host-native", and add the host-native work to the effort score. See
> [`../GUEST-TIERS.md`](../GUEST-TIERS.md) and
> [`../lab/DEBRIDGE-CONVERSION-BRIEF.md`](../lab/DEBRIDGE-CONVERSION-BRIEF.md).

> **Where media comes from.** This catalog's URLs are the supply. We source and
> hash our own media, always. Pre-built collections are **reference only** — and
> the one that matters is the Virtual OS Museum, whose 1703 installations
> usually already answer *which* emulator and settings solve a given install,
> and whose credits index points at each image's real upstream. Start there
> before spending an agent on recon: [`../lab/research/vom-reference.md`](../lab/research/vom-reference.md)
> covers what it holds, how to mount and read it, and the licence boundary —
> it is CC BY-NC-SA against our MIT public repo, so **read the facts, never copy
> its files, configs or argument strings**.

**Difficulty scale:** 🟢 Easy · 🟡 Medium · 🟠 Hard · 🔴 Very Hard / impractical.

### Legal posture buckets (prefer the top two)

1. **officially-free** — vendor/successor released it open or free (BSDs, Minix,
   Oberon/A2, Genode/Sculpt, Inferno, Syllable, OpenVMS x86 via VSI Community
   License, CP/M, PC-GEOS, DR-GEM, EmuTOS/AltirraOS, LibreELEC, AsteroidOS,
   webOS-OSE, C64/Apple-II GEOS freeware, Amstrad ROMs by permission).
2. **public-domain / preservation-with-a-real-license** — MVS 3.8j (IBM public
   domain), Research UNIX v6/v7 + 2.11BSD (Caldera/TUHS letter), Multics (Bull/MIT
   2007), ITS (community reconstruction).
3. **preservation-archive (abandonware)** — proprietary but discontinued, hosted
   by preservation projects (WinWorld, Internet Archive, Macintosh Garden, PalmDB,
   fsck.technology).
4. **contested-commercial** — owner still sells/supports it (HP-UX→HPE, AIX→IBM,
   Solaris/Sun→Oracle, IRIX→HPE, KaiOS, LG/Samsung/Google mobile). Archived copies
   exist.

### Major hubs (bookmark)

| Hub | Covers | URL |
|---|---|---|
| WinWorld | Windows/DOS/OS-2/NeXTSTEP/BeOS/Xenix/SCO/Sun-x86 | https://winworldpc.com/library/operating-systems |
| Internet Archive | nearly everything (ISOs, emulator images, TUHS) | https://archive.org |
| Macintosh Garden / Repository | Classic Mac OS install CDs **+ Mac ROMs** | https://macintoshgarden.org · https://www.macintoshrepository.org/ |
| TUHS | PDP-11 Research UNIX v5/6/7, early BSD (Caldera-licensed) | https://www.tuhs.org/ |
| PalmDB | Palm OS emulators + ROMs | https://palmdb.net/ |
| fsck.technology | SCO / Sun / vintage UNIX media | https://fsck.technology/software/ |

---

## How to use this with the emulator bridge

Two delivery regimes, decided by whether QEMU can natively scan out the guest's
framebuffer:

- **Native QEMU (no bridge)** — x86 guests run under KVM; m68k / PPC / SPARC /
  HPPA run under TCG (slow but fine for a museum tile). All present a
  framebuffer QEMU scans out; drop straight into the existing pipeline with
  `-display dbus,p2p=on` (swap this for any `-display cocoa/sdl/gtk` in a
  guide's recipe). Everything the tables mark **`native`** is here.
- **Emulator-in-a-captured-guest bridge** — for machines QEMU can't emulate
  (6502/Z80/PDP-11/S-370/PDP-10, Atari ST, NeXTcube, MIPS-SGI) or emulators that
  are non-stock QEMU forks (qemu-pebble, Tizen `maru`, Android `ranchu`, EKA2L1,
  MAME, SIMH, Hercules, dps8m, KLH10): run the emulator **full-screen inside a
  captured x86 Linux kiosk guest**, and streamhost captures *that* Linux guest's
  framebuffer + audio like any other tile. Full reusable recipe:
  **`streamhost/docs/BRIDGE.md`**. Rows marked **`needs-bridge`** are here.

**The bridge is proven.** The **C64 + GEOS** tile is the live reference
implementation (`/data/vms/streamhost/stations/c64/`, udp/54114, GEOS deskTop +
non-silent SID confirmed 2026-07-08 — see `docs/guests/c64.md`). The
shared base `/data/vms/bridge/bridge-base.qcow2` already ships VICE `x64sc` +
`hatari` + `cap32` — **Atari ST and Apple II are now LIVE** on that same base
(plus the `amiga` bridge tile); the Amstrad CPC was a `cap32` kiosk too until it went host-native on MAME (2026-10-04). One bridge build amortizes across the whole
8-bit wing plus the heritage-serial, CP/M-80, IRIX, mobile-SDK and TV/watch wings.

> Note the "bridge" comes in weights: *lightweight* (run one x86 ELF binary
> full-screen in a Linux tile we already capture — Inferno `emu`, KaiOS `kaiosrt`,
> B2G desktop, EKA2L1, CloudpilotEmu) vs *heavy* (build a decade-old QEMU fork, or
> nest a full captured **Windows** guest — Openmoko, Windows Mobile/Phone,
> BlackBerry pre-10, Symbian UIQ).

---

## Ranked build order — what to build next

> Written in the summer of 2026. What is still missing has a ticket under the
> [`wishlist` label](https://github.com/Wnt/kernel-hive/issues?q=is%3Aissue+is%3Aopen+label%3Awishlist);
> what each row became is under [Coverage](#coverage-vs-the-current-registry-lineup).

Synthesized from the family `topPicks` + `feasibility`/`effort`/`museumValue`.
MV = museum value (1–5).

For the **90s graphical-desktop** slice specifically — the five candidates that
leave the Unix-workstation and Windows axes the lineup already covers densely —
see [`candidates-90s-desktops.md`](candidates-90s-desktops.md).

### Wave 1 — Native-QEMU-x86 easy wins (no bridge, works-known, small effort, cleanest licensing)

Ship these first; they reuse existing tile recipes and fill glaring gaps.

| OS | license | why | MV |
|---|---|---|---|
| **FreeBSD 15.1** (+ NetBSD 10.1, OpenBSD 7.9) | officially-free | fills the gallery's total **BSD gap**; KVM-fast; OpenBSD ships fvwm in base. **OpenBSD 7.9 BUILT → `openbsd`** (exact version match); FreeBSD/NetBSD shipped as older exhibits instead (`freebsd411` = FreeBSD 4.11, `netbsd14` = NetBSD 1.4.1) — the modern 15.1/10.1 releases this row proposed are still unbuilt | 5/4/4 |
| **A2 / Bluebottle Oberon** | officially-free | **live-boots** Wirth's zooming-tile GUI from ISO, no install | 5 |
| **Sculpt OS 26.04** (Genode) | officially-free | the "museum isn't only retro" tile; 35 MiB image, capability microkernel GUI | 4 |
| **Minix 3.3.0** | officially-free | Tanenbaum, "the OS that provoked Linus"; console-only but trivial | 5 |
| **Syllable Desktop** (Live CD) | officially-free | independent BeOS-like desktop, boots straight to GUI | 4 |
| **PC/GEOS Ensemble** (bluewaysw) | officially-free (Apache-2.0) | true multitasking GUI on a 286; unzip onto a FreeDOS disk. **BUILT → `pcgeos`**, live 2026-09-02 | 5 |
| **OpenGEM 7** (DR GEM) | officially-free (GPL-2.0) | the Atari-ST-look GUI Apple sued DRI over; pairs with GEOS | 4 |
| **CP/M-86 1.1** | permissive (2022 CP/M license) | "the OS before DOS" on real PC hardware; boots as a floppy | 4 |
| **LibreELEC / Kodi** | officially-free (GPL) | easiest whole "TV OS" tile; instantly recognizable 10-foot UI | 4 |
| **OpenVMS x86 9.2-3** | officially-free (VSI Community) | DEC/VMS lineage; **text** Guest Console works-known (CDE needs bridge). **BUILT → `openvms`** | 5 |
| **Windows NT 4.0 SP6a** | preservation | classic Explorer shell on the NT kernel; prebuilt VM = near-trivial. **BUILT → `nt4`** | 4 |
| **BeOS R5 PE** | preservation (PE was freeware) | "the original behind Haiku". **BUILT → `beos`** | 5 |
| **Debian GNU/Linux 2.2 "potato"** | officially-free (DFSG) | GNOME 1.0 desktop, kernel 2.2.19; a full Linux distro tile, air-gapped like `redstar2`. **BUILT → `debian22`** | 4 |
| **MeeGo 1.2 Netbook** | preservation (LF/Intel/Nokia) | Sailfish's ancestor; one 864 MB x86 image boots to the Netbook UX | 5 |

### Wave 1b — Native, works-known, a bit more choreography (medium effort)

| OS | regime | note | MV |
|---|---|---|---|
| **Classic Mac OS 7.5.3 / 7.1 / 8.1** | native m68k (TCG) | top-3 museum draw; needs a Quadra 800 ROM. **7.5.3 BUILT → `macos753`**; 7.1/8.1 still unbuilt | 5/5/4 |
| **Mac OS 9.2.2** | native PPC (TCG) | **no external ROM** (OpenBIOS); platinum-era Mac. **BUILT → `macos9`** | 4 |
| **HP-UX 11i v1 (11.11)** | native HPPA (TCG) | boots to a **full CDE desktop** over the Artist framebuffer, no bridge. **BUILT → `hpuxvue`** | 5 |
| **SunOS 4.1.4 / Solaris 1.1.2** | native SPARC (TCG) | pre-CDE OpenWindows/OpenLook; complements the Solaris 10 tile (`-vga cg3`!). **SunOS 4.1.4 BUILT → `sunos414`** | 5 |
| **UnixWare 7.1.4 / SCO OpenServer 5.0.7** | native x86 | "literally AT&T System V" with a Motif/CDE desktop; UnixWare has a free eval | 4 |
| **Windows NT 3.51** | native x86 (isapc) | the museum jewel: last Program-Manager-shell OS. **BUILT → `nt351`** | 4 |
| **NeXTSTEP 3.3 (x86)** | native x86 | birthplace of the Web; fussy install choreography. **BUILT → `nextstep`** | 5 |
| **Palm/HP webOS** | native x86 (vmdk→qcow2) | the SDK "emulator" is an x86 webOS VM; boots the Luna cards UI | 5 |
| **BlackBerry 10 sim** | native x86 (vmdk→qcow2) | QNX-based → pairs with the existing QNX 6.5 tile | 4 |
| **Android TV x86** | native x86 (software GL) | reuse the existing Android tile's GL recipe | 3 |
| **webOS TV / webOS OSE** | native x86 (vmdk→qcow2) | LG card UI; use OSE (Apache-2.0) for a clean license | 4 |
| **Windows CE CEPC** (CE5/6/WEC7) | native x86 | only Windows-mobile-family tile that boots as a plain x86 guest | 3 |

### Wave 2 — Needs the bridge (build the bridge, then these unlock)

**8-bit wing (bridge seed already has the emulators):**
- **C64 + GEOS 2.0** — ✅ **LIVE** (reference tile).
- **Atari ST + GEM (EmuTOS)** — ✅ **LIVE** (`atarist` tile). 100% GPLv2, zero proprietary ROM; `hatari` in base.
- **Apple IIe + GEOS** — ✅ **LIVE** (`apple2` tile, LinApple). Apple II GEOS is official freeware.
- **Atari 8-bit + Atari BASIC (AltirraOS)** — trivial, no ROM, no disk; the iconic blue READY screen. **BUILT → `atari800xl`** (host-native MAME, not this bridge route).
- **Amstrad CPC + Locomotive BASIC** — ROMs redistributable by permission. **BUILT → `amstradcpc`**, a `cap32` kiosk at first, host-native MAME `cpc6128` since 2026-10-04 (the kiosk lost typed keys under host load).

**Heritage / serial (one SIMH/Hercules/dps8m/KLH10+x3270 bridge unlocks all seven — all MV 5):**
- **2.11BSD** on SIMH pdp11 — ready RP06 kit, boots to login in one command (easiest). **BUILT → `pdp11`**.
- **Multics MR12.8** on dps8m — pre-cold-booted QuickStart, `telnet 6180`.
- **IBM MVS 3.8j / TK5** on Hercules — public-domain turnkey; the **only 3270 tile** (green ISPF); needs x3270.
- **TOPS-20 Panda** on KLH10 — prebuilt Linux binaries, runs out of the box.
- **Research UNIX v6 / v7** on SIMH — install-from-tape (the two medium-effort ones).
- **ITS** on SIMH/KLH10 — must build from source; the EMACS/Lisp-Machine ancestor.

**Other bridge wins:**
- **IRIX 6.5.22 via MAME** (MV 5) — **BUILT → `irix`.** MAME's Indy/Indigo2 driver reaches a full graphical **4Dwm** desktop with `xl24` graphics; live on retronet.
- **Tru64 / Digital UNIX (Alpha)** — **BUILT → `tru64`**, no bridge needed: qemu-system-alpha `clipper` has no SRM firmware, but the lab's es40 fork (`docs/lab/ES40-FORK-BRIEF.md`) emulates the ES40 platform directly and boots it.
- **NeXTcube (m68k)** via **Previous** (MV 5) — the actual magnesium cube Berners-Lee wrote the Web on; QEMU has no NeXT machine.
- **CP/M-80** via z80pack **Altair 8800 front panel** (MV 5) — the blinking-lights money shot.
- **Inferno** hosted `emu` (MV 4) — the *cheapest* bridge (one ELF binary); complements 9front.
- **Pebble OS** via qemu-pebble fork (MV 5) — on-brand (already QEMU); boots real Rebble firmware to a watchface.
- **Symbian S60** via EKA2L1 (MV 5) — modern open native emulator, light Linux bridge.
- **KaiOS** (`kaiosrt`) / **Firefox OS** (B2G desktop) (MV 4) — light "app-in-a-tile" runtimes; caption honestly (not a kernel boot).
- **Palm OS 4/5** via CloudpilotEmu/uARM (MV 4) — clean open emulators; ROMs on PalmDB.
- **AsteroidOS** (MV 4) — stock qemu but hard-requires GL (software llvmpipe); bridge as fallback.
- **AIX 7.2** (MV 4) — boots, but pseries has **no framebuffer** AIX can drive → serial-only; CDE effectively unreachable.
- **OpenVMS CDE** (MV 5) — DECwindows/CDE must be pushed over X11 to an X server in a captured Linux guest.
- **Maemo 5** (Xephyr+scratchbox, heavy), **Wear OS** (ranchu+SwiftShader), **Tizen TV/Wear** (maru fork), **BlackBerry pre-10** (fledge-in-Windows), **Windows Mobile 6.x** (MS Device Emulator-in-Windows), **Fire OS** (Android emulator, redundant).

### Parked / dead-ends (poor effort:payoff, or can't build on free tooling)

- **Windows Me** — same 9x/Explorer story as the existing Win98 tile, worst KVM stability. Skip.
- **Windows Vista / Windows 7** — signature **Aero Glass is GPU/WDDM-gated** so it renders as Aero Basic on this no-GPU host; media contested-commercial. Lean skip (Win7 only if you want the XP→7→11 progression).
- **Symbian UIQ** — **dead-end**: EKA2L1 refuses UIQ; only the fragile legacy Windows SDK emulator, nested in a Windows guest.
- **Windows Phone 7/8** — **dead-end**: WP8 is Hyper-V/XDE-locked (video over an RDP-like channel, no plain framebuffer); WP7 marginally more tractable.
- **Openmoko** — borderline dead-end: mainline QEMU has no neo/gta machine; only the un-buildable ~2008 fork. postmarketOS-on-FreeRunner is the modern stand-in.
- **Maemo 5 device boot (N900)** — not in mainline QEMU (dead-end); the SDK-under-Xephyr route shows the real Hildon UI but is the dev image.
- **Roku OS** — no image exists; 2026 cloud emulator is SaaS; brs-engine is an app simulator. Skip.
- **watchOS / Fitbit OS / Garmin Connect IQ** — no bootable firmware; app-level simulators only (watchOS additionally macOS-locked). Skip.
- **Fire OS** — no clean redistributable image; duplicates the Android tile. Skip.

---

# Per-family catalogs

Media-verified column: `✓` = fetched & confirmed this pass, `~` = exists but not
opened / gated / re-verify.

## 1. BSD / microkernel / independent x86 desktops

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| FreeBSD 15.1-RELEASE amd64 | https://download.freebsd.org/releases/amd64/amd64/ISO-IMAGES/15.1/ (✓) | officially-free (BSD-2) | ISO / qcow2 | none | ~1.2 GB ISO | small | works-known | 5 |
| NetBSD 10.1 amd64 | https://cdn.netbsd.org/pub/NetBSD/NetBSD-10.1/amd64/installation/cdrom/ (✓) | officially-free (BSD-2) | ISO | none | ~500 MB | small | works-known | 4 |
| OpenBSD 7.9 amd64 | https://cdn.openbsd.org/pub/OpenBSD/7.9/amd64/install79.iso (✓); mirror used for the build: https://ftp.spline.inf.fu-berlin.de/pub/OpenBSD/7.9/amd64/ (cdn.openbsd.org measured 0.8 MB/s from labhost vs 59 MB/s at fu-berlin) | officially-free (ISC/BSD) | ISO + 12 release sets, unattended autoinstall(8) over loopback HTTP (`openbsd.sh`) | none | ~800 MB | small | works-known (station `openbsd`: KVM, `pc-i440fx-11.0`, `-cpu host`, 1024 MB, 2 vCPU, `-vga none -device VGA,edid=on,xres=1024,yres=768`, one virtio qcow2 4 GiB, `virtio-net-pci`/SLIRP, `-usb -device usb-tablet`, AC97 — fvwm desktop, root/kernelhive, no sshd) | 4 |
| NetBSD 1.4.1 i386 (1999) | http://archive.netbsd.org/pub/NetBSD-archive/NetBSD-1.4.1/i386/ (✓, fetched + hashed: boot.fs + 13 binary sets) | officially-free (BSD-2) | boot floppy + 13 tgz sets → sets.iso | none | 62 106 331 B (59.2 MiB) | small | works-known (station `netbsd14`: KVM, `pc-i440fx-11.0`, cirrus, XFree86 3.3.3.1) | 4 |
| OpenBSD 7.9 amd64 | https://cdn.openbsd.org/pub/OpenBSD/7.9/amd64/install79.iso (✓) | officially-free (ISC/BSD) | ISO | none | ~800 MB | small | works-known | 4 |
| Minix 3.3.0 i386 | http://iso.linuxquestions.org/minix/minix-3.3.0/ (~ — official minix3.org has a TLS altname bug) | officially-free (BSD-3) | ISO (bz2) | none | ~280 MB | trivial | works-known | 5 |
| Oberon A2 / Bluebottle | https://sourceforge.net/projects/a2oberon/files/ (✓ `A2_Rev-6498_serial-trace.iso`) | officially-free (ETH) | live ISO | none | ~120–165 MB | trivial | works-known | 5 |
| Genode / Sculpt OS 26.04 | https://genode.org/files/sculpt/sculpt-26-04.img (✓, sha256 listed) | officially-free (AGPLv3+) | raw img | none | 35 MiB | trivial | works-known | 4 |
| Inferno | https://github.com/inferno-os/inferno-os (✓) | officially-free (GPLv2/MIT) | source → hosted `emu` | none | ~200 MB tree | small | needs-bridge (light) | 4 |
| Syllable Desktop (AtheOS) | https://archive.org/details/SyllableDesktop0.6.6LiveCD.i586 (✓) | officially-free (GPL) | Live CD ISO | none | ~65–97 MB | small | works-known | 4 |
| bootOS (Óscar Toledo G., 2019 — an OS in one 512-byte boot sector) | https://github.com/nanochess/bootOS — `os.img` + `osall.img` fetched from raw.githubusercontent.com at commit `329b75e60d04e89616bc1844578098df43d4f432` (✓, fetched + hashed: os.img `35e1231c…`, osall.img `20927188…`) | officially-free (BSD-2-Clause) for bootOS and Toledo's programs; `osall.img` also bundles five third-party boot-sector programs (bootSlide, tetranglix, snake, bootMine, sokoban) under their own licences — staged locally, never committed | 360K raw floppy → qcow2 (`bootos.sh`) | none (SeaBIOS) | 512 B + 368 640 B | trivial | works-known (station `bootos`: KVM, `pc-i440fx-11.0`, 64 MB, `-vga std`, BIOS 80x25 text, keyboard-only) | 5 |
| ravynOS 0.6.1 “Hyperpop Hyena” (amd64) | http://ftp.nvg.ntnu.no/pub/mirrors2/mirrors.nomadlogic.org/www/releases/0.6.1/ravynOS_0.6.1_amd64.iso (✓, fetched + hashed); mirrors https://mirrors.nomadlogic.org/ravynOS/releases/0.6.1/ and https://mirror.clarkson.edu/ravynos/releases/0.6.1/ (both ✓). **The GitHub release and the SourceForge mirror are both 404 — deleted upstream, not moved** | officially-free (BSD; ISO tooling BSD-3-Clause) | live ISO (UEFI-only) | none | 762 972 160 B (728 MiB) | small | works-known (station `ravynos`) | 5 |
| Fedora 45 Cloud Base Generic image (Olo's base) | https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Cloud/x86_64/images/Fedora-Cloud-Base-Generic-45-1.4.x86_64.qcow2 (✓, fetched + hashed, sha256 `50bdc5e70f6a24f540932d15411c1c6ae9fcfa40fb990d876d83c5cc823b2ad0`) | officially-free (Fedora Project) | qcow2 cloud image | none | 606 732 288 B | medium (cloud-init seed + headless installer, software rendering) | works-known (station `olo`) | 5 |
| Olo 2026.12.20 installer | https://github.com/benmyles/olo/releases/download/v2026.12.20/olo-installer-x86_64 (✓, fetched + hashed, sha256 `23babaf416831569cd74a703b45b62c5a6671f21ee78c10e89cfb516682d889f`) | officially-free (MIT) | self-contained installer | none | 50 692 944 B | small | works-known (station `olo`) | 5 |
| Olo 2026.12.20 desktop bundle (commit 7e5956e6) | https://github.com/benmyles/olo/releases/download/v2026.12.20/olo-2026.12.20-7e5956e6-x86_64.tar.zst (✓, fetched + hashed, sha256 `a4f77390166a61736ee3a883907ebabd5859e3827ea920f7ede1794b27bb0339`) | officially-free (MIT) | tar.zst bundle | none | 711 444 640 B | small | works-known (station `olo`) | 5 |
| Olo 2026.12.20 wallpaper pack | https://github.com/benmyles/olo/releases/download/v2026.12.20/olo-wallpapers-2026.12.20-7e5956e6.tar.zst (✓, fetched + hashed, sha256 `fa0f6e8757e678fc39dc963e023708f8df112a729c0ed2544b21f1dcd9927b09`) | officially-free (MIT) | tar.zst pack | none | 1 668 210 023 B | small | works-known (station `olo`) | 5 |
| PC-BSD 1.5.1 "Edison" (FreeBSD 6.3-RELEASE + KDE 3.5.8, i386, Apr 2008) | https://archive.org/download/pcbsd-1.5.1-x-86-cd-1/PCBSD1.5.1-x86-CD1.iso (✓, fetched + hashed, sha256 `69aa17171e0afe45735c3bb16a398319fa82b3f30a3e1aa3a5d6f25ac4bee0a3`) | officially-free (BSD base; KDE components GPL) | ISO (CD1 only needed) | none | 688 930 816 B (657 MiB) | medium (graphical Qt installer, no unattended path) | works-known, assisted install (station `pcbsd`) | 4 |
| FreeBSD 4.11-RELEASE i386 disc1-kde | http://ftp-archive.freebsd.org/pub/FreeBSD-Archive/old-releases/i386/ISO-IMAGES/4.11/4.11-RELEASE-i386-disc1-kde.iso (✓, fetched + hashed; https fails — certificate name mismatch) | officially-free (BSD-2) | ISO | none | 663 328 768 B | small | works-known (station `freebsd411`) | 5 |

**bridgeNeeded:** only **Inferno**, and it is the lightest kind — build/run the
hosted `emu` binary full-screen inside a normal captured x86 Linux tile
(`./emu -g1024x768 wm/wm` → Tk/acme desktop); NOT a nested VM. Everything else is
native x86 `-display dbus,p2p=on`.

Notable recipes / gotchas:
- **NetBSD 1.4.1**: curses `sysinst` (assisted, not automated) — Install → wd0 whole disk, default sizes → source CD-ROM `cd0`, dir `/i386/binary/sets` → select all 13 sets incl. X → reboot; XFree86 3.3.3.1 ships in the sets, configure `XF86Config` after first boot.
- **FreeBSD**: `qemu-system-x86_64 -enable-kvm -M q35 -cpu host -smp 2 -m 4096 -drive if=virtio,format=qcow2,file=freebsd.qcow2 -cdrom FreeBSD-15.1-...-disc1.iso -boot d -vga std -netdev user,id=n0 -device virtio-net,netdev=n0 -display dbus,p2p=on`. No live GUI — `bsdinstall` is text; reach X post-install (`pkg install xorg twm xterm`, `.xinitrc`+`startx`). With `-vga std` use the Xorg `scfb`/`vesa` path.
- **OpenBSD** is best-in-family for a light-WM tile: **fvwm ships in base Xenocara**, so `startx` needs zero extra packages. NetBSD: select the **X sets** at install (easy to miss) → `startx` gives ctwm.
- **OpenBSD unattended install**: boot `cd79.iso` to the `bsd.rd` `(I)nstall … (A)utoinstall` prompt, type `a`, then at `Response file location?` point it at a response file served over **loopback HTTP** (`http://10.0.2.2:8079/install.conf` from the guest, `python3 -m http.server 8079 --bind 127.0.0.1` on the host) — the whole disk layout, set selection and site tarball (`site79.tgz`, carrying the desktop config) come from that one file, no further keystrokes. **Pointer gotcha**: `usb-tablet` attaches as `ums0`/`wsmouse1`, and Xorg's wscons autoconfig registers it twice — once directly, once through the `/dev/wsmouse` mux, which has no calibration range and clamps the absolute pointer to the bottom-right corner. Fix with one `xorg.conf.d` `InputClass`: `Option "Ignore" "true"` for `/dev/wsmouse[0-9]*`, plus explicit `MinX`/`MaxX`/`MinY`/`MaxY` 0..32767 on the `/dev/wsmouse` mux device.
- **A2 Oberon** and **Syllable Live CD** boot straight to a desktop (no install). A2 needs a **3-button mouse** (middle-click "interclick" is core). Do NOT confuse A2 with the *book* Project Oberon (RISC5 CPU → separate emulator bridge).
- **Sculpt**: `-M q35 -cpu Skylake-Client` matters; boots to the "Leitzentrale" config GUI (looks most alive after a couple of clicks).
- **ravynOS 0.6.1**: a FreeBSD-15 base wearing a clean-room Cocoa stack (AppKit, Foundation, CoreGraphics, Onyx2D, CoreText) and the macOS layout (`/Applications`, `/Library`, `/System`, `/Users`, `/Volumes`). **UEFI is mandatory** — legacy BIOS dies at `mountroot>`, so an OVMF pflash pair (readonly `OVMF_CODE_4M.fd` + a per-station writable `OVMF_VARS_4M.fd`) is required — and the machine must be **`pc-q35-11.0`**: i440fx + OVMF gives a black screen with a white rectangle (upstream #433). `-enable-kvm -cpu host` (**SSE4.2 is a hard requirement**), 4096 MB, 4 cores, `-vga std`. There is **no GPU driver at all**: since 0.5.1 WindowServer paints straight into the framebuffer OVMF's EFI GOP hands it, so no OpenGL, no DRM/KMS, no virtio-gpu/qxl, and **no in-guest resolution change** — the canvas is whatever OVMF sets (1280×800 on this host). **Input must be USB** (`qemu-xhci` + `usb-kbd` + `usb-tablet`); the release notes name PS/2 and virtio input as lag sources, and upstream calls the QEMU tablet the preferred mouse for KVM/QEMU VMs. NIC `virtio-net-pci` (`vtnet(4)`), `e1000` as fallback. Boots live to a LoginWindow — log in as **`liveuser` with no password** (stated in the upstream release notes) — landing on WindowServer + SystemUIServer's global menu bar + Dock.app + Terminal.app 0.9.2. Be sober about the payload: **Filer (the file manager) and the graphical installer are commented out of the 0.6.x build and do not ship, and there is no web browser** — it is a convincing shell of a Mac desktop over a BSD, not a usable Mac. Escape hatches: Cmd-Shift-Q quits WindowServer, Alt-F2 gives a console. **Why this exact build:** ravynOS 0.6.1 shipped 2025-10-25; on 2025-10-29 lead developer Zoë Knox opened Discussion #529 (“It's decision time. Please read.”) and the project abandoned FreeBSD to restart on Apple's real Darwin/XNU kernel, after which **every FreeBSD-era release, v0.4.x–v0.6.1, was deleted from GitHub releases and from SourceForge**. 0.6.1 is the last FreeBSD-based ravynOS and survives only on volunteer mirrors; the current official artifact (tag `demo-vm`, v0.7.1) is console-only with no GUI, so the Mac-like desktop exists only in the deleted line. The published GitHub checksum was captured before the deletion and **matches our locally measured `e7a2b90e8d87c073857bce6f65ec5023542ec76d4f694b55f49af981c4ff9516`** — with the release page gone, that agreement is the only integrity anchor left. Ignore the wiki's Virtualization page, which still warns of “no graphics under virtual machines”: the 0.6.x release notes supersede it. Known upstream limits: one display only, no global display coordinates, no OpenGL, USB 3.0 unsupported. Details: `../guests/ravynos.md`.
- Minix is **console-only** (text VGA still scans out); its value is historical. Minix/Syllable/A2/Inferno projects are all dormant but still boot. Licensing is 100% clean across this family.
- **FreeBSD 4.11**: the archive's `https://ftp-archive.freebsd.org` certificate does not match the hostname — fetch over plain `http` instead, don't "fix" it by ignoring TLS. `disc1-kde` is the one-disc variant that carries base + XFree86 4.3.0 + KDE 3.3.2 packages together; `disc1-gnome` and the miniinst discs are separate media and won't have KDE on the CD for the in-installer package step.

## 2. DOS-hosted GUIs + CP/M

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| PC/GEOS Ensemble (bluewaysw) — station `pcgeos` | https://github.com/bluewaysw/pcgeos/releases/download/CI-latest/pcgeos-ensemble_nc.zip (✓, measured 10932546 bytes) | officially-free (Apache-2.0) | DOS app folder (zip) | none | 10.9 MB | small | works-known | 5 |
| Slackware Linux 3.4 (1997, kernel 2.0.30) — station `slackware` | https://mirrors.slackware.com/slackware/slackware-3.4/ (✓, 128 files, 54 251 183 bytes of .tgz + kernel/bootdsk/rootdsk) | officially-free (GPL/BSD-ish, per-package) | mirror .tgz set, composed host-side | none | ~55 MB | small | works-known | 4 — boot-loader trap: 1997 LILO wedges at `LI` under SeaBIOS, and QEMU `-kernel` hangs this zImage, so boot is GRUB2 `linux16` from a `grub-mkrescue` ISO around the pinned zImage; X trap: XFree86 3.3.1 on QEMU's cirrus (CL-GD5446) needs `Option "no_bitblt"` or the fvwm95 desktop never paints |
| DR GEM — OpenGEM 7 RC3 | https://archive.org/download/opengem7-rc-3/OPENGEM7-RC3.zip (✓) | officially-free (GPL-2.0) | DOS installer (zip) | none | 2.2 MB | small | works-known | 4 |
| CP/M-86 1.1 | https://github.com/tsupplis/cpm86-kernel (✓); hubs cpm.z80.de, seasip.info/Cpm | permissive (2022 CP/M) | bootable floppy IMG | none | ~1.44 MB | small | works-known | 4 |
| CP/M-80 2.2 (Z80/8080) | z80pack https://github.com/udo-munk/z80pack (✓); RunCPM https://github.com/MockbaTheBorg/RunCPM (✓) | officially-free | emulator + .dsk | none | <5 MB | medium | needs-bridge | 5 |

**bridgeNeeded:** only **CP/M-80** (no QEMU Z80 target). Preferred: **z80pack**
`altairsim`/`imsaisim` full-screen in a Linux tile — its X11/SDL **blinking-lights
front panel** is a real framebuffer, `cpmsim` boots CP/M 2.2 behind it. Lighter
fallback: **RunCPM** in a full-screen VT100 terminal. GEOS/GEM/CP/M-86 need no bridge.

Notable recipes / gotchas:
- **PC/GEOS**: no installer — make a small FreeDOS hard-disk qcow2 (reuse the freedos tile), unzip the `ENSEMBLE\` folder onto C:, wire `C:\ENSEMBLE\LOADER.EXE` into `AUTOEXEC.BAT`, then `qemu-system-i386 -machine pc -cpu pentium -m 32 -hda freedos-geos.qcow2 -vga std -display dbus,p2p=on -enable-kvm`. Boots to a full graphical desktop (GeoManager/GeoWrite/GeoDraw) — distinct from the FreeDOS prompt tile. Use `-vga cirrus` if SVGA misbehaves.
- **OpenGEM**: same FreeDOS pipeline; run `SETUP`/`M.BAT` once, append `GEM` to AUTOEXEC. If RC3's setup fails on FreeDOS, use the **Commander-Zal fork's fixed Setup.BAT**.
- **CP/M-86**: `qemu-system-i386 -machine pc -fda cpm86.img -boot a -no-fd-bootchk -m 4 -vga std -display dbus,p2p=on`. `-no-fd-bootchk` is **essential** (no boot-sector signature). Character UI (`A>` prompt). **Dead link flagged:** the old `claunia.com/qemu` CP/M-86 image 404s — use tsupplis or cpm.z80.de/seasip.
- **CP/M-80**: z80pack needs X11/OpenGL/SDL+JPEG baked into the bridge image; the Altair front panel is the standout visual of the family. This is the genuine Kildall 1974 CP/M. Park behind the bridge; CP/M-86 covers the CP/M story on x86 meanwhile.

## 3. Classic Mac + Be + NeXT

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| **Lisa Office System 3.1** (Apple Lisa 2, 68000) | archive.org `apple-lisa-profile-hd-disk-images-for-lisaem-and-idle-lisa-office-system-3.1-lis` (✓ pre-installed ProFile image, sha256 bbc97e82…) + `los-3.1-en` (✓ five install floppies) | preservation-source (Apple); LisaEm GPL-2.0 | 10 MB DC42 ProFile image, no install needed | boot ROM rev H = MAME `lisa2` halves `341-0175-h`/`341-0176-h` interleaved (archive.org `mame-0.264-roms-non-merged`) — the `apple-lisa-h-1983` item is a BAD dump | 5 MB AppImage + 10 MB disk | small | works-known (**BUILT → `lisa`**, host-native LisaEm 2.0 in an nspawn sandbox, 2026-09-09; MAME `lisa2` has no ProFile and cannot boot LOS) | see docs/lab/LISA-WAVE.md |
| Classic Mac OS 7.1 | https://macintoshgarden.org/apps/mac-os-install-cd-library (✓, entry #1) | preservation | CD ISO + ROM | **Quadra 800 ROM** | ~80 MB | small | works-known | 5 |
| Classic Mac OS 7.5.3 | https://macintoshgarden.org/apps/mac-os-install-cd-library (✓, `SYSTEM_7-5-3-RETAIL`) | preservation | CD ISO + ROM | **Quadra 800 ROM** | ~255 MB | small | works-known | 5 |
| Classic Mac OS 8.1 | https://macintoshgarden.org/apps/mac-os-install-cd-library (✓, `MAC_OS_8-1_RETAIL`) | preservation | CD ISO + ROM | **Quadra 800 ROM** | ~401 MB | small | works-known | 4 |
| Mac OS 9.2.2 Universal | https://macintoshgarden.org/apps/mac-os-922-universal (✓); mirror https://archive.org/details/MacOS9.2.2-Drag_and_install_Universal | preservation | bootable CD ISO (zip) | **none** (OpenBIOS) | ~500 MB | small | works-known | 4 |
| BeOS R5 Professional 5.0.3 | https://archive.org/details/beos-5.0.3-professional-gobe (✓; the `beos-professional-edition-5.0.3` item this row used to point to no longer exists) | preservation (Pro edition; PE was freeware) | bin/cue, three MODE1/2352 tracks (track 1 bootable ISO 9660 `BeOS_Tools`, track 2 raw BFS `BeOS 5 Pro Edition` system volume, track 3 other/PPC) | none | ~772 MB | small | works-known | 5 |
| Rhapsody 5.1 DR2 (Intel) | https://archive.org/details/rhapsody5.1 (✓, `Rhapsody_5.1/`: boot + drivers floppies, raw CD, all .gz; md5s published) | preservation (commercial Apple, no freeware re-release — same posture as NeXTSTEP 3.3) | 2× 1.44 MB floppy + 630 MB raw CD (`RhapsodyDR2`) | none | ~250 MB (gz) | small | works-known (station `rhapsody`, /opt/qemu-rhapsody) | 5 |
| NeXTSTEP 3.3 (x86) | https://winworldpc.com/product/nextstep/3x (✓); https://archive.org/details/NeXTSTEP33CISC | preservation | ISO (BSD/FFS) + floppies | none | ~373 MB | medium | promising | 5 |
| NeXTSTEP 3.3 on NeXTcube (m68k) | Previous https://github.com/probonopd/previous (✓); ROM https://www.macintoshrepository.org/52628-next-hardware-roms (✓) | preservation | Previous + ROM + media | **Rev_2-5_v66.bin** (54 KiB) | media ~300–400 MB | medium | needs-bridge | 5 |

**bridgeNeeded:** only the **NeXTcube (m68k)** — QEMU has no NeXT machine; run
**Previous** (Hatari+WinUAE-m68k+i860 core) full-screen in a captured x86 Linux
tile. All 6 others are native QEMU framebuffer tiles (m68k `q800` / ppc `mac99` /
i386, under TCG or KVM).

Notable recipes / gotchas:
- **q800 ROM**: Macintosh Garden ROM archive **DL#6** ("ROM dumped from a Quadra 800, courtesy of Mac84") or `Quadra800.rom` from `mac-rom-archive-20110819.zip`, ~1 MB, MD5 on page.
- **Mac OS 7.x recipe**: `qemu-system-m68k -M q800 -m 128 -bios Quadra800.rom -display dbus,p2p=on -drive file=pram.img,format=raw,if=mtd -device scsi-hd,scsi-id=0,drive=hd0 -drive file=disk.img,format=raw,if=none,id=hd0 -device scsi-cd,scsi-id=3,drive=cd0 -drive file=macos.iso,format=raw,if=none,id=cd0 -boot d`. **First HDD partition must be ≤2 GB** or it won't boot post-install; **Mac OS ≤7.6.1 must init the disk with "Apple HD SC Setup"**, not Drive Setup. 7.5.3 is the sweet spot (E-Maculation + `matthewdeaves/QemuMac` automate it).
- **Mac OS 9.2.2**: `qemu-system-ppc -M mac99,via=pmu -cpu g4 -m 512 -display dbus,p2p=on -g 1024x768x32 -drive file=macos9.img,format=raw -drive file=macos922.iso,format=raw,media=cdrom -boot d -device usb-kbd -device usb-mouse`. **Must use `via=pmu`** (not default `via=cuda`) for USB kbd/mouse. **No external ROM** — biggest advantage over the m68k tiles. Audio needs the community "screamer" patch (optional).
- **BeOS R5**: split the bin/cue into per-track 2048-byte images (no `bchunk` on this box; a small Python script does it) — QEMU cannot present a multi-track disc, so install is done by copying the track-2 BFS system volume's files (with attributes) onto a fresh MBR-partitioned disk via a Haiku helper VM, not by running the disc's own Installer. The real blockers are NOT the boot menu's "disable BIOS calls" toggle, which covers neither of them: (1) R5's ISA `config_manager/isa` add-on calls the 16-bit PnP BIOS entry point, which SeaBIOS doesn't implement — page-faults the kernel inside `input_server`'s driver scan, so the desktop never gets a cursor or Tracker; remove the add-on (`config_manager_off/isa`). (2) R5's kernel GPFs in the idle thread under KVM with `-cpu pentium2/pentium3` (works fine under TCG `-cpu pentium3`) — ship on TCG only, like `os2warp`. Set VESA mode `1024 768 16` and serial-debug settings in `config/settings/kernel/drivers/`, but they are only honoured when the volume is booted directly (`-boot c`); booting the CD's loader with the partition selected ignores them. Cap **RAM ≤768 MB** (R5's kernel ceiling); NIC = `ne2k_pci`. The deliberate "original behind Haiku" pairing.
- **Rhapsody 5.1 DR2 (Intel)**: installer floppy → Device Drivers floppy → page 3 option 4 “Intel PIIX PCI EIDE/ATAPI (v5.01)” → Mach kernel from the CD; installs to one IDE disk. On stock QEMU ≥ ~1.0 sustained IDE I/O dies with `hc0: interrupt timeout … Resetting drives` (the community's “endless EIDE lockups”): a **guest** bug — Mach never EOIs the master 8259 on a spurious cascaded IRQ15, which QEMU's batched IRQ delivery provokes on the first timer/IDE coincidence. Ship on the station-specific `/opt/qemu-rhapsody` (kernel-hive fork + `streamhost/qemu-patches/0006-i8259-lenient-spurious-cascade.patch`, `KH_I8259_LENIENT_CASCADE=1`). TCG, `-cpu pentium2 -m 64` (kernel won't boot above 192 MB), serial Microsoft mouse only (`-chardev msmouse -serial chardev:`), `ne2k_pci`. Details: `docs/guests/rhapsody.md`.
- **NeXTSTEP 3.3 x86** is genuinely **fussy**: SCSI driver **option #2** to dodge a corrupt beta driver disk; ne2000 networking effectively broken (use a small extra partition for file transfer); keyboard remap after update #3; TCG or a plain `-cpu` can be more stable than aggressive KVM. Boot floppies `3.3_Boot_Disk.floppyimage` / `3.3_Core_Drivers.floppyimage`; walkthrough at gunkies.org.
- **NeXTcube (Previous)**: set Machine type = **"NeXTcube"** (not the default "NeXT Computer"), load `Rev_2-5_v66.bin`, SCSI0=HD, SCSI1=boot floppy, SCSI2=CD. Turbo vs non-Turbo ROM must match the machine or it won't POST. Easiest path: attach a community pre-installed HD image. Pre-made images + guide: WinWorld forum #6503.

## 4. Windows NT rungs (+ Me/Vista/7 assessment)

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| Windows NT 4.0 Workstation SP6a | https://winworldpc.com/download/4162c2ba-c3b7-18c3-9a11-c3a4e284a2ef (✓); prebuilt VM https://archive.org/details/Microsoft_Windows_NT_4_0_Workstation_Service_Pack_6_Virtual_Machine_VMware_WinWorld (✓) | preservation | CD ISO (~312 MB) or prebuilt VMware VM | none | ISO ~312 MB | small | works-known | 4 |
| Windows NT 3.51 Workstation | https://winworldpc.com/product/windows-nt-3x/351 (✓); bootable SP5 ISO https://archive.org/details/ntwks-351-upd (✓) | preservation | CD ISO (~142 MB) + floppies | none | ISO ~142 MB | medium | works-known | 4 |
| Windows Me | https://winworldpc.com/product/windows-me/me (~); guide https://computernewb.com/wiki/QEMU/Guests/Windows_ME | preservation | bootable CD ISO | none | ~350–500 MB | small | promising | 2 (skip) |
| Windows Vista | no clean preservation source (~, contested) | contested-commercial | DVD ISO | none | ~3–4 GB | small | works-known | 2 (skip) |
| Windows 7 | no clean preservation source (~, contested) | contested-commercial | DVD ISO | none | ~3–4 GB | small | works-known | 3 (lean skip) |

**bridgeNeeded:** none — all native x86 `-display dbus,p2p=on`. The NT 4.0 SP6
VMware image is just a disk-format convenience (convert the `.vmdk` to qcow2).

Notable recipes / gotchas:
- **NT 4.0**: `qemu-system-i386 -M pc,hpet=off -cpu pentium3 -m 128 -hda nt4.qcow2 -cdrom nt4ws.iso -device VGA -netdev user,id=n0 -device pcnet,netdev=n0 -accel kvm -rtc base=localtime -boot d`. **Must** use `-cpu pentium3` (host CPU → setup BSOD), `hpet=off`, **uniprocessor HAL only** (`-smp 1`; MP HAL crashes under KVM), system partition **≤4 GB**. Shortcut: convert the prebuilt SP6 `.vmdk` to qcow2 and skip install entirely. Ctrl-Alt-Del via monitor `sendkey ctrl-alt-delete`.
- **NT 3.51**: `qemu-system-i386 -M isapc -cpu 486 -m 64 -hda nt351.qcow2 -cdrom ntwks-351-sp5.iso -device VGA -net nic,model=ne2k_isa -net user -boot d`. Retail CD is **not bootable** — use the community **SP5 bootable ISO** or the 3 setup floppies. ISA machine (`-M isapc`), NE2000 ISA NIC, disk ≤1 GB. The last Program-Manager-shell OS — visually distinct from every Explorer NT tile.
- **Assessment trio — skip:** Me (same 9x/Explorer story as Win98, worst KVM stability, broken tablet pointer); Vista (Aero Glass is GPU/WDDM-gated → renders as Aero Basic, contested media); Win7 (most iconic of the three, gives XP→7→11, but same GPU-gated Aero + contested media — only add deliberately).

## 5. Enterprise / legacy UNIX

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| OpenVMS x86-64 9.2-3 | https://vmssoftware.com/community/community-license/ (✓, register first) | officially-free (VSI Community) | install ISO + PAK | none (OVMF) | ~2–3 GB | small | works-known (text); CDE needs-bridge | 5 |
| HP-UX 11i v1 (11.11) PA-RISC | http://tenox.pdp-11.ru/ + archive.org `hpux1100`; depots http://hpux.connect.org.uk/ (✓ install writeup) | contested-commercial | install ISO set | **none** (built-in PDC) | ~1.5–2 GB | medium | works-known | 5 |
| AIX 7.2 (POWER8 pseries) | archive.org `AIX_CD-ROM_Collection`; prebuilt https://worthdoingbadly.com/aixqemu/ (✓) | contested-commercial | install DVD ISOs / qcow2 | **none** (SLOF) | ~4–6 GB | large | needs-bridge (serial) | 4 |
| UnixWare 7.1.4 / SCO OpenServer 5.0.7 | https://archive.org/details/UnixWare71 ; https://archive.org/details/OpenServer5.0.7Hw10Jun051800 (✓) | mixed (UW has free eval) | install ISO | none | UW ~3.5 GB / OSR ~277 MB | medium | works-known | 4 |
| SunOS 4.1.4 / Solaris 1.1.2 (SPARC) | https://winworldpc.com/product/sun-solaris/1x ; https://fsck.technology/software/Sun%20Microsystems/SunOS%20Install%20Media/ (✓) | contested-commercial | install CD ISO | none (OpenBIOS) | ~500 MB–1 GB | medium | works-known | 5 |
| Tru64 UNIX / Digital UNIX (Alpha) | no boot path via QEMU's `clipper` machine (✓ verdict); es40 fork boots it instead | contested-commercial | — | SRM (the QEMU blocker, bypassed by es40) | n/a | shipped | **BUILT → `tru64`** | 4 |
| **Amiga UNIX (AMIX) 2.1** (Amiga 3000, 68030+MMU+68882) | https://www.amigaunix.com/ (✓ — boot + root ADFs and the 29-segment installation tape) | contested-commercial (Commodore's licensed AT&T **SVR4**) | 2 install ADFs + a tape image, restored to an RDB disk | **Kickstart 2.04 r37.175 (A3000)**, archive.org `commodore-amiga-firmware` | ~105 MB packed / ~152 MB unpacked; 2 GB installed | medium | works-known (host-native FS-UAE, **LIVE as `amix`**) | 5 |
| **AmigaOS Workbench 2.04** (Amiga 3000, 68030+68882) | archive.org `commodore-amiga-operating-systems-workbench` (✓ — four TOSEC ADFs: Workbench/Extras/Fonts/Install) | preservation-source (Commodore) | 4 install ADFs, composed host-side onto a 256 MiB FFS hardfile | **Kickstart 2.04 r37.175 (A3000)**, archive.org `commodore-amiga-firmware` (same dump `amix` stages) | ~3.5 MB packed; 256 MB hardfile | small | works-known (host-native FS-UAE, station `a3000`) | 5 |
| **Interlisp Medley** (Xerox PARC Lisp environment, 1987 line; Interlisp project release medley-260826) | GitHub `Interlisp/medley` releases (✓ — `medley-full-linux-x86_64-260826-3a14c9aa_260319-9259716e.tgz`, 185512952 bytes, sha256 9e163aaf87a30f0e14e721826172d22c680153bab597c57ef20f39bea3736f76) | **MIT** | one tarball: `medley/` (sysouts, greetfiles, library) + `maiko/linux.x86_64/ldex` (the Lisp VM, a native X client) | none — no emulated machine; needs libX11/libbsd on the host | 185 MB | small | works-known (**BUILT → `medley`**, live 2026-09-09; host-native X client under Xvfb, x11 capture + XTEST) | see docs/lab/MEDLEY-WAVE.md |
| IRIX 6.5.22 (SGI/MIPS) | https://winworldpc.com/product/irix/65 + /6522 (✓); guide https://sgi.neocities.org/installguide | contested-commercial | 6–8 CD ISOs → MAME CHD | **Indy PROM** (MAME romset) | ~3–4 GB | large | needs-bridge | 5 |
| SuSE Linux 6.4 i386 (2000, kernel 2.2.14, XFree86 3.3.6, KDE 1.1.2) — station `suse64` | https://archive.org/download/suse-linux-6.4/suse-linux-6.4-cd1.iso (✓, measured 663029760 bytes; CD1 of the six-CD retail set, only CD used) | contested-commercial | install CD ISO (YaST2 graphical installer) | none | 663 MB (CD1) | medium | works-known | 4 |

**bridgeNeeded:** three — **IRIX** (MAME `indy_4610`/`indigo2_4415` in a Linux
tile), **OpenVMS CDE** (DECwindows pushed over X11 to an X server in a captured
Linux guest; the text Guest Console itself needs no bridge), **AIX** (pseries has
no usable framebuffer → SLOF serial VTY only → serial-terminal bridge). HP-UX,
SunOS, UnixWare/SCO produce a graphical tile with **no bridge**. Tru64 needs no
bridge either — it runs on the es40 fork's own ES40 platform emulation, not QEMU.

Notable recipes / gotchas:
- **HP-UX** (best value/effort, MV 5): `qemu-system-hppa -machine B160L -smp cpus=4 -accel tcg,thread=multi -boot d -drive if=scsi,bus=0,index=6,file=hpux.qcow2,format=qcow2 -m 512 -d nochain -cdrom mcoe.1_5.iso -net nic,model=tulip -net user`. Reaches a **full CDE desktop** over the built-in Artist framebuffer. Gotchas: copy `/etc/nsswitch.files`→`/etc/nsswitch.conf` or CDE login hangs; **do NOT exceed 1280×1024** (crash / dtwm mouse can't reach y≥1146); grow filesystems with `lvextend`+`extendfs`; no OpenGL; PA-RISC 1.1 (32-bit) media only, max 11.11. Verified writeup: virtuallyfun.com (Oct 2025, qemu 10.1).
- **SunOS 4.1.4** (MV 5): `qemu-system-sparc -M SS-5 -m 256 -vga cg3 -drive file=sunos414.qcow2,if=scsi,bus=0,unit=0,media=disk -drive file=sunos_4.1.4_install.iso,if=scsi,bus=0,unit=2,media=cdrom -net nic,model=lance -net user`. **CRITICAL: `-vga cg3`** — SunOS/OpenWindows has no driver for QEMU's default TCX. Run OpenWindows from `/usr/openwin/bin/openwin` (not on PATH). Pre-CDE OpenLook desktop; complements the Solaris 10 CDE tile.
- **UnixWare/SCO**: `-M pc -cpu pentium3` (modern CPU features confuse the installers), IDE HDD before CDROM, `pcnet` NIC (GUI DHCP broken — `dhcpc -i <iface>` manually), `kbm.wheel=no` in DEFBOOTSTR. Genuine x86 VGA Motif/CDE tile. UnixWare 7.1.4 has an official free 90-day eval.
- **OpenVMS**: `qemu-system-x86_64 -machine q35 -accel kvm -cpu host -m 8G -smp 2 -bios OVMF.fd ...`; at the EFI shell `MAP FS*` then `FS0:\efi\vms\vms_bootmgr`. 9.2-3's VGA Guest Console is **text-only**; CDE runs but has no local-VGA path (VSI won't add one). Download links appear only **after** registering/approval.
- **AIX**: `qemu-system-ppc64 -cpu POWER8 -machine pseries -m 4096 -serial mon:stdio ... -nographic`. **AIX 7.1 will NOT boot** (no virtio) — must be 7.2 TL3 SP1+. `fsck64` can hang boot (workaround: replace `/sbin/helpers/jfs2/fsck64` with `exit 0`). CDE **not achievable** under QEMU.
- **Tru64 BUILT → `tru64`**: qemu-system-alpha `clipper` uses `palcode-clipper`, which implements neither SRM firmware callbacks nor the SRM CLI → no bootloader can load a kernel via mainline QEMU. The lab's own fork of es40 (`docs/lab/ES40-FORK-BRIEF.md`) emulates the ES40 platform natively and boots it; the station is live.
- **AMIX 2.1** (MV 5, shipped as `amix`): **FS-UAE 3.2.35** with `amiga_model = A3000` — the 68030 MMU and 68882 the AMIX kernel needs. Not a QEMU tile at all: the emulator runs host-native under a pinned Xvfb, captured with `SH_CAPTURE=x11`. Four traps, each of which costs real time. (1) UAE presents a host directory as a SCSI tape, but **only** through a hand-written `index.tape` listing the segments in `seglist` order — its directory-scan fallback has an inverted filename test (`src/scsitape.cpp`) and reads the tape as **empty with no error**. (2) FS-UAE's config layer knows nothing about tapes, so the drive goes in as a raw UAE passthrough: `uae_uaehf1 = tape4,ro,TAPE:<host-dir>,0,0,0,512,0,,scsi4`. (3) The AMIX installer **hardcodes SCSI ID 4 = tape and ID 6 = target disk**; a disk anywhere else is simply not found. (4) Bind a key for the boot→root floppy swap (`keyboard_key_f10 = action_drive_0_insert_floppy_1`) or the install stops waiting for a hand. Answer **`ufs`** (the default is `s5`) and package set **(2) "Everything on the tape"** — the set that guarantees `Xcore`/`Xbasic`/`olcore`. `mkfs` on the 2 GB root is ~20 min and the tape restore ~2 h under emulation. The desktop is **OPEN LOOK**, not Motif — the only one in the lineup — and it is **monochrome 640×512**: AMIX's Amiga-chipset X server is depth 1 StaticGray, and colour X on AMIX means a colour graphics board (A2410 / Resolver / 1600GX). FS-UAE 3.2.35 *compiles* the A2410 TMS34010 core but never calls it — the symbol table says supported and the framebuffer says otherwise — so colour needs a different emulator build, not a config change. See [`../guests/amix.md`](../guests/amix.md).
- **SuSE Linux 6.4** (MV 4, station `suse64`): native x86 QEMU, `pc-i440fx-11.0`, KVM at runtime with `noapic` for the SMP kernel; INSTALL under `-accel tcg -cpu pentium3` (the 2.2 IDE PIO path is a KVM exit per outw, 70 KiB/s), 256 MB, 1 vCPU, `-vga cirrus`, one 1.5 GiB IDE qcow2, `ne2k_pci` on SLIRP, CD1 for the install (`-boot d`); CD2 only for `suse/kde2/kbase.rpm` (KDE 1.1.2 base). YaST2 graphical installer (640x480 framebuffer) (English, us keyboard, CD source, one swap + one ext2 `/`, default + KDE package selection, LILO to MBR, root password set, eth0 DHCP). Post-install: `/etc/XF86Config` SVGA server on cirrus at 1024x768x16, tty1 autologin into `startx` → KDE 1.1.2, `xhost +10.0.2.2` so the host X11-warp bridge can reach the guest's X server (`SH_X11WARP_DISPLAY=127.0.0.1:80` over `127.0.0.1:6080→10.0.2.15:6000`). Bake `golden` with the station device set (no `-cdrom` once installed). See `docs/lab/SUSE64-WAVE.md` for the full allocation ledger.
- **IRIX headline correction**: the old "no working GUI emulation" verdict held for QEMU (incomplete SGI) and gxemul (console only) — but **MAME now installs and runs IRIX 5.3/6.5.22 to a real 4Dwm desktop** with `xl24` 24-bit graphics + TUN/TAP net. `./mame64 indy_4610 -gio64_gfx xl24 -hard1 irix65.chd` (Indigo2: `indigo2_4415 -gio64_gfx xl24 -gio64_exp0 xl24`). Long, choreographed install (fx partitioning, PROM vars); MIPS-in-MAME is slow. Upgraded **dead-end → needs-bridge**.

## 6. Open / x86-bootable mobile OSes

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| MeeGo 1.2.0 Netbook UX | https://archive.org/details/meego-netbook-ia32-1.2.0 (✓) | preservation (LF/Intel/Nokia) | raw disk img | none | 864 MB | small | works-known | 5 |
| Palm / HP webOS (1.4.5 / 2.1 / 3.0.5) | https://archive.org/details/webOSLegacySDK (~); OVA https://sdk.webosarchive.org; x86-native https://archive.org/details/openwebos-desktop-1005 | preservation (OSE build = Apache-2.0) | VirtualBox vmdk → qcow2 | none | ~150–400 MB | medium | works-known | 5 |
| KaiOS 2.5 (kaiosrt) | https://s3.amazonaws.com/kaicloudsimulatordl/developer-portal/simulator/Kaiosrt_ubuntu.tar.bz2 (✓) | contested-commercial | Gecko runtime (tar.bz2) | none | ~200–300 MB | small | needs-bridge (light) | 4 |
| Firefox OS / B2G 2.x | https://archive.org/details/b2g-44.0a1.en-US.win32 (✓, win32); Linux = build from https://github.com/mozilla-b2g/B2G | officially-free (MPL-2.0) | desktop client binary | none | ~100–120 MB | medium | promising | 4 |
| Ubuntu Touch (UBports/Lomiri) | tooling https://github.com/ubports/utqemu ; https://github.com/ubports/ubports-pdk (~, image pulled by tool) | officially-free (GPL/various) | raw.xz | none | ~2–4 GB | medium | promising | 3 |
| Maemo 5 Fremantle (N900) + Maemo 4 (N810) | Maemo5 SDK https://wiki.maemo.org/Documentation/Maemo_5_Developer_Guide/... ; N810 https://qemu.readthedocs.io/en/v9.0.4/system/arm/nseries.html (~) | mixed (closed Hildon + N810 bootloader) | scratchbox rootfs / zImage+mtd | **N810 mtd/NOLO dump** (blocker) | ~1–3 GB SDK | large | needs-bridge | 5 |
| Openmoko (Neo FreeRunner/1973) | recipe https://wiki.openmoko.org/wiki/Openmoko_under_QEMU (~); QtMoko images on archive.org | officially-free (GPL) | rootfs jffs2 + uImage | none (open u-boot/Qi) | ~60–200 MB | large | needs-bridge (heavy) | 5 |

**bridgeNeeded:** **light** — Firefox OS (B2G desktop client), KaiOS (`kaiosrt`
Gecko runtime), Maemo 5 (x86 Fremantle scratchbox under Xephyr). **heavy** —
Openmoko (build the ~2008 `qemu-neo1973` fork). **No bridge** — MeeGo (native
x86+KVM), Ubuntu Touch (native, GL-software caveat), Palm/HP webOS (x86 vmdk→qcow2).

Notable recipes / gotchas:
- **Sharpest correction to prior fork research**: only MeeGo is a true drop-in x86 image. The rest split three ways.
- **MeeGo**: `qemu-system-x86_64 -enable-kvm -cpu host -m 2048 -drive file=meego-netbook-ia32-1.2.0.img,format=raw,if=ide -vga std -device AC97 -netdev user,id=n0 -device e1000,netdev=n0 -display dbus,p2p=on`. Pre-installed live image, boots straight to the Mutter/Clutter Netbook UX; the compositor wants GLX → let Mesa fall back to **llvmpipe** software GL.
- **Palm/HP webOS**: the key insight — the SDK "emulator" is a **full x86 build of webOS in a VirtualBox VM**, not an ARM device emulator. `qemu-img convert -O qcow2 'Palm SDK vmdk' webos.qcow2` then boot with `-vga std`; self-boots to the Luna cards UI (2.1 = phone, 3.0.5 = TouchPad tablet). `novacom` only needed to side-load apps, not to boot. Cleanest license: the x86-native **Open webOS Desktop 1005** (Apache-2.0).
- **KaiOS / Firefox OS** are **runtimes, not booting OSes** — caption honestly. KaiOS: inside a captured **Ubuntu 18.04+** tile (needs glibc, not Alpine/musl), `tar -axvf Kaiosrt_ubuntu.tar.bz2 && ./kaiosrt`. Firefox OS: run the `b2g` desktop build (win32 archive works today; Linux path = build "desktop" target from source — Mozilla FTP purged). Avoid `emulator-x86` (Mozilla marked it unstable).
- **Maemo trap**: Maemo 5/N900 (OMAP3) is NOT in mainline QEMU. Honest routes: (a) x86 Fremantle SDK under Xephyr (real Hildon UI, dev image); (b) drop to **Maemo 4 Diablo on `-M n810`** (mainline QEMU, real framebuffer) — but that needs a **device mtd1/NOLO bootloader dump** Nokia never freely released (the blocker is media, not the emulator).
- **Openmoko**: prior research's `-M gta01` example is from the **fork**, not upstream (mainline can't emulate the Smedia Glamo LCD). Building the decade-old fork is the entire job → borderline dead-end. postmarketOS-on-FreeRunner is the modern shortcut but loses the authentic Om2008/QtMoko UX.
- **GL note**: MeeGo (Clutter), Ubuntu Touch (Mir/Lomiri), webOS all want GL → force **llvmpipe/softpipe** software rendering on the no-GPU host. Redundancy: Ubuntu Touch overlaps postmarketOS/Sailfish (Lomiri is the draw).

## 7. 8-bit home computers (all need the bridge)

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| Commodore 64 + GEOS 2.0 | VICE https://sourceforge.net/projects/vice-emu/files/releases/ (✓); GEOS https://archive.org/details/geos64_J1AD (✓); source https://github.com/mist64/geos | VICE GPLv2; **GEOS = official freeware (Feb 2004)** | D64 disk images | C64 KERNAL/BASIC/CHARGEN (bundled in VICE) | D64 ~1 MB | small | needs-bridge | 5 |
| Apple IIe + ProDOS / Apple GEOS 2.1 | LinApple https://github.com/linappleii/linapple ; sa2 https://github.com/audetto/AppleWin ; media https://archive.org/details/apple-ii-disk-collection (✓) | emulators GPL; **Apple GEOS = official freeware (Aug 2003)** | .dsk/.woz/.po floppy | Apple //e ROM (bundled in LinApple/sa2; MAME `apple2e.zip`) | ~800 KB | small | needs-bridge | 5 |
| Atari 800/XL + Atari BASIC | https://atari800.github.io/ + https://github.com/atari800/atari800/releases (✓) | atari800 GPLv2; **AltirraOS+BASIC bundled, free** | none (boots to BASIC) | **none** (AltirraOS built in) | ~2–5 MB emu | trivial | needs-bridge | 4 |
| Atari 520/1040 ST + GEM (TOS) | Hatari https://www.hatari-emu.org/download.html (✓); EmuTOS https://github.com/emutos/emutos/releases (✓) | Hatari GPLv2; **EmuTOS GPLv2** | EmuTOS `etos1024k.img` (free) | none (EmuTOS replaces TOS) | ROM ~256 KB–1 MB | small | needs-bridge | 5 |
| Amstrad CPC 6128 + Locomotive BASIC | MAME `cpc6128` (host-native since 2026-10-04; was Caprice32 https://github.com/ColinPitrat/caprice32 in a kiosk) | MAME GPLv2+; **CPC ROMs redistributable by Amstrad permission** | CPC ROM set (the two ROMs Caprice32 bundles) | ~48 KB | small | host-native | 4 |

**bridgeNeeded:** **ALL FIVE** — no QEMU machine for 6502/6510 (C64, Apple II,
Atari 8-bit), Z80 (CPC), or the m68k **Atari ST** (QEMU has no ST machine, only
q800/next-cube/virt). Native SDL emulator mandatory each time, full-screen in an
x86-64 KVM Linux tile. Build the bridge ONCE (medium) → each is a small
near-identical drop-in. **The bridge seed already ships VICE/hatari/cap32** — C64,
Atari ST and Apple II are LIVE; the CPC shipped the same way and has since moved to host-native MAME.

Notable recipes / gotchas (inside the Linux tile; outer QEMU = `-device virtio-vga -display dbus,p2p=on`):
- **C64** (LIVE reference): see `docs/guests/c64.md` for the hard-won VICE 3.9/3.10 SDL2 flags. **`-drive8truedrive` is REQUIRED** or the GEOS deskTop hangs; `-autostart-handle-tde` keeps true-drive on; use a **double-size window (`-VICIIdsize`)** not `-VICIIfull` (real fullscreen renders BLACK in the captured std-VGA fb); AC97 card must be present or VICE pops a modal sound-init dialog; don't redirect stdout (x64sc segfaults if stdout isn't a tty). Same VICE binary also yields C128/VIC20/PET/Plus4 for near-zero extra effort.
- **Apple IIe**: `sa2 --d1 /media/GEOS.po --fullscreen` (AppleWin-sa2 better-maintained than LinApple, which failed to build in the base — needs ImageMagick + a Video.o g++ fix). Apple GEOS needs a mouse card in slot 4. Simpler fallback: boot plain ProDOS/DOS 3.3 to the Applesoft `]` prompt.
- **Atari 8-bit**: lowest-friction in the whole gallery — `atari800 -fullscreen -xl` lands on the iconic **blue READY** BASIC screen; **no ROM, no disk, no licensing**. `-nobasic` for the Memo Pad.
- **Atari ST**: `hatari --tos /media/etos1024k.img --fullscreen` → the GEM desktop. **Hatari mandatory — do NOT attempt qemu-system-m68k** (no ST machine). EmuTOS is clean-room GPLv2 (plainer than Atari's TOS; source a real TOS 2.06 from preservation for exact cosmetics). This is the real-Atari lineage of the DR-GEM tile.
- **Multitech Microprofessor II**: MAME `mpf2` is required; neither an Apple II
  emulator nor Apple II software will run its incompatible map and keyboard
  matrix. Stage only `mpf_ii.rom` (16 384 bytes; CRC32 `8780189f`, SHA1
  `92378b0db561632b58a9b36a85f8fb00796198bb`) at
  `/data/assets-staging/mpf2/mpf_ii.rom`; the thin-overlay builder installs
  MAME and verifies `mame -rompath /opt/mpf2/roms -verifyroms mpf2`. In merged
  MAME sets the ROM is in `tk2000.zip`, while split sets use `mpf2.zip`.
- **Amstrad CPC**: `cap32 --fullscreen` → the yellow-on-blue Locomotive BASIC `Ready` prompt. Keep the unaltered Amstrad copyright string to stay within the granted permission.
- **Licensing is unusually clean**: C64 and Apple II GEOS are **official freeware** (not abandonware; source at github.com/mist64/geos); Atari needs zero proprietary ROMs; only the small Apple //e ROM is copyrighted-and-unlicensed (bundled/preservation-hosted). VICE 3.10 (2025-12-24) is current.
- **apple2e (host-native sibling, 2026-09-08)**: a second, period-typical Apple //e station next to the LinApple-bridge `apple2` row above — ProDOS 2.4.2 + AppleWorks 3.0 + Dazzle Draw 1.2 behind a one-keypress `STARTUP` menu, on MAME's `apple2ee` driver (`-sl7 cffa2 -hard1 hive.hdv`), no bridge. See `docs/lab/APPLE2E-WAVE.md` for the wave ledger and `scripts/build-guests/tiles/apple2e.sh` for the media builder; Angry Birds (8-Bit Shack) is a planned fourth entry, not yet staged — its free-download mirror is currently unreachable.
- **atari800xl (host-native, 2026-09-08)**: an Atari 800XL (PAL) on MAME's `a800xlp` driver with a 1050 drive (default `-sio` slot, never passed explicitly — see the wave ledger's own wall — with `-flop1 hive.atr -flop2 hive2.atr`), no bridge — the successor to the "Atari 800/XL + Atari BASIC" row above, which assumed atari800-in-a-bridge and a bare BASIC prompt. The boot disk is a **MyDOS SINGLE-density ATR whose boot sectors are MyPicoDos 4.06N** (HiassofT), so the machine powers on into a file menu: River Raid, Star Raiders and The Last Word 3.2 (80-column word processor, freeware), all on D1:; Dropzone is on a second single-density drive, `hive2.atr` (D2:, `-flop2`, currently unreachable — see `docs/lab/ATARI800XL-WAVE.md`). Boulder Dash was dropped (golden4 stream, 2026-09-08): the only clean XEX source found reboots the machine on load. An `XBASIC.XEX` stub back to Atari BASIC was also removed (golden5 stream, 2026-09-08): it never reached a BASIC READY prompt across three fix attempts — a menu entry that does nothing does not ship. Sources are pinned by sha256 in `scripts/build-guests/tiles/atari800xl.sh`; the wave ledger is `docs/lab/ATARI800XL-WAVE.md`. **Neither a double-density nor an enhanced-density image works** — MAME's emulated 1050 (`src/devices/bus/a800/atari1050.cpp`) only implements single and double density, and enhanced density (the obvious "fit more titles" choice, and a real 1050 CAN read it) boots to a correctly-drawn menu but fails every XEX load partway through, so build single density (90 KB is the hard per-drive ceiling) and split overflow onto a second drive; titles distributed only as bootable ATRs (Yoomp!, Rescue on Fractalus!) still cannot go on the menu at all.

- **samcoupe (host-native, 2026-09-08)**: the SAM Coupé (Miles Gordon Technology, 1989) on MAME's `samcoupe` driver, no bridge. Media is one composed 800K MGT floppy (`-flop1 hive.mgt`): SAMDOS 2.0 boots it and auto-runs a SAM BASIC `auto` menu with Manic Miner, Mr. Pac, Splat! and The Secretary (word processor) on keys 1-4 and SAM BASIC on B. Licensing is ordinary abandonware-URL: SAMDOS from worldofsam.org, the games from the archive.org MGT Champion Collection, The Secretary from `ftp.nvg.ntnu.no`. There is no Linux tool that writes a SAMDOS filesystem, so `scripts/build-guests/lib/mgtfs.py` composes the disk and MAME types the BASIC menu in; see `docs/lab/SAMCOUPE-WAVE.md` for the wave ledger and the menu key table.

## 8. Heritage / serial-console (all need the bridge)

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| 2.11BSD | https://www.retro11.de/data/oc_w11/oskits/211bsd_rpset.tgz (✓); index https://wfjm.github.io/home/211bsd/ | public-domain (Caldera/TUHS) | SIMH disk kit (.tgz) | none | ~28 MB gz | small | needs-bridge | 5 |
| Research UNIX V6 | https://www.tuhs.org/Archive/Distributions/Research/ (~) | public-domain (Caldera/TUHS) | SIMH tape + RK05 | none | a few MB | medium | needs-bridge | 5 |
| Research UNIX V7 | https://www.tuhs.org/Archive/Distributions/Research/Keith_Bostic_v7/ (~) | public-domain (Caldera/TUHS) | SIMH tape + RP06 | none | RP06 ~176 MB | medium | needs-bridge | 5 |
| IBM MVS 3.8j / TK5 Update 5 | https://www.prince-webdesign.nl/tk5 (✓, `mvs-tk5.zip` 2026/02/18) | **public domain** | Hercules DASD + bundled emu (zip) | none | few hundred MB | small | needs-bridge (3270) | 5 |
| Multics MR12.8 | QuickStart https://multics-wiki.swenson.org/mr12-8 ; binary https://dps8m.gitlab.io/dps8m/Releases/ (✓, R3.1.0) | MIT-style (Bull/MIT 2007) | dps8m + QuickStart disks | none | ZIP tens of MB | small | needs-bridge | 5 |
| TOPS-20 (PANDA) | http://panda.trailing-edge.com (✓, `panda-dist.tar.gz` ~221 MB) | preservation (DEC hobbyist) | KLH10 + ready system (tar) | none | ~221 MB | small | needs-bridge | 5 |
| ITS | https://github.com/PDP-10/its (✓, build from source) | preservation (community reconstruction) | make-driven disk image | none | tens of MB built | medium | needs-bridge | 5 |

**bridgeNeeded:** **ALL SEVEN** — none present a QEMU framebuffer. Two terminal
flavors the bridge must render in a full-screen terminal inside a captured Linux
tile: **Flavor A — serial VT100/teletype** (V6, V7, 2.11BSD via SIMH pdp11;
Multics via dps8m `telnet 6180`; TOPS-20 via KLH10; ITS via SIMH/KLH10). **Flavor
B — IBM 3270 block-mode** (MVS 3.8j only) — Hercules listens on TCP 3270; render
**x3270** (X11, not curses) full-screen; the green formatted TSO/ISPF panel is the
draw. Reusable bridge = a minimal Alpine/Debian tile bundling
`{open-simh, hercules, dps8m R3.1.0, klh10, x3270, a kiosk terminal}` + per-OS
autostart. Build once; then 6 of 7 are trivial-to-small.

Notable recipes / gotchas:
- **2.11BSD** (easiest — prebuilt disk): SIMH pdp11 `set cpu 11/70; set rp0 rp06; att rp0 211bsd.dsk; boot rp0` → straight to a multiuser login. Pick the no-net kit unless you want emulated Ethernet.
- **Multics**: drop the `dps8` binary into the QuickStart folder, `./dps8 MR12.8_boot.ini` (cold-boots headless — the multi-hour cold boot is already done), then `telnet localhost 6180` in the tile's fullscreen terminal. Surface the **telnet 6180** session as the tile (not the emulator console).
- **MVS 3.8j / TK5**: unzip, `./mvs` (Linux) starts bundled Hercules and IPLs MVS 3.8j (JES2/TSO/ISPF 2.2); then `x3270 localhost:3270` fullscreen, TSO LOGON (default userids in the bundled manual). The only entry needing the **3270 render path**, not a serial terminal — highest visual wow.
- **TOPS-20**: unpack `panda-dist`, run the included KLH10 `klt20` config (**prebuilt Linux/Intel binaries — no build**), boots TOPS-20 7.1. Plain SIMH KS10 only runs old 4.x — need KLH10 or SIMH pdp10-KL for 7.1.
- **V6 / V7**: genuine multi-step install-from-tape (mkfs/restor each filesystem); the two medium-effort entries. V6/V7 console echoes UPPERCASE (confuses newcomers).
- **ITS**: only entry with **no prebuilt download** — `make EMULATOR=simh` (or klh10). The DSKDMP → type `its` → `ESCG` → wait → Ctrl-Z login dance is unusual; script it in the bridge autostart.
- Standardize on **OPEN-SIMH** (opensimh.org) for pdp11; **KLH10** or Cornwell's SIMH pdp10-kl for PDP-10; TK5 bundles its own tested Hercules.

## 9. Smart-TV + Smartwatch OSes

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| LibreELEC / Kodi (Generic x86_64) | https://releases.libreelec.tv/LibreELEC-Generic.x86_64-12.2.1.img.gz (✓) | officially-free (GPL) | img.gz / OVA | none | ~180 MB gz | trivial | works-known | 4 |
| Android TV / Google TV (x86) | https://archive.org/details/androidtv-x86 (✓) | preservation / AOSP (no-GApps ISOs cleanest) | bootable ISO | none | 0.3–1.4 GB | small | works-known | 3 |
| webOS TV (LG) | https://webostv.developer.lge.com/develop/tools/emulator-installation (✓, deprecated after v22, last=6.0, dev-account) | contested-commercial (OSE = Apache-2.0) | VirtualBox vmdk → qcow2 | none | ~1.3 GB | medium | promising | 4 |
| Tizen TV (Samsung) | http://download.tizen.org/snapshots/tizen/ + Tizen Studio TV Extension (~) | officially-free base + proprietary ext | maru emulator image (i586) | none | ~0.3–0.9 GB | medium | needs-bridge | 3 |
| Tizen Wear (Galaxy Watch) | Tizen Studio + Wearable Extension https://developer.samsung.com/galaxy-watch/develop/tools (~) | officially-free base + proprietary ext | maru wearable image (i586) | none | ~0.3–0.9 GB | medium | needs-bridge | 3 |
| Pebble OS | qemu https://github.com/pebble/qemu (+ qemu-binaries); firmware via Rebble SDK https://developer.rebble.io/... (✓) | preservation (fork GPL; firmware Rebble-redistributed) | ARM Cortex-M firmware blobs | **tintin_boot.bin + tintin_fw.bin** | few MB each | medium | needs-bridge | 5 |
| Wear OS / Android Wear | Android Studio SDK `system-images;...;android-wear;x86` (✓) | contested-commercial (Google) | AVD system image | none | ~0.6–1.5 GB | medium | needs-bridge | 3 |
| AsteroidOS | https://release.asteroidos.org/nightlies/emulator/ (✓, bzImage + rootfs.ext4) | officially-free | kernel + ext4 rootfs | none | ~200–400 MB | large | promising | 4 |
| Roku OS | no image exists (✓) | contested-commercial | — | — | n/a | impractical | **dead-end** | 2 |
| watchOS / Fitbit OS / Garmin | app-simulators only (✓) | contested-commercial | — | — | n/a | impractical | **dead-end** | 1 |

**bridgeNeeded:** five of the eight buildable — their emulator is a non-stock
QEMU fork/GL-pipe that can't take `-display dbus,p2p=on`: **Pebble** (qemu-pebble,
pre-dbus), **Tizen TV** + **Tizen Wear** (`maru` fork), **Wear OS** (ranchu +
SwiftShader). **AsteroidOS** is borderline (stock qemu but hard-requires GL → run
with `gl=on` + software Mesa, bridge as fallback). **No bridge**: LibreELEC,
Android TV x86, webOS TV/OSE (vmdk→qcow2).

Notable recipes / gotchas:
- **Recurring unlock = SOFTWARE GL** (Mesa llvmpipe via `virtio-vga-gl`; SwiftShader for Android). Every modern TV/watch UI here needs OpenGL/GLES — the existing Android tile already proves the known-good kernel+Mesa combo works; treat it as a reusable asset.
- **LibreELEC**: `qemu-system-x86_64 -enable-kvm -m 2048 -smp 2 -drive file=LibreELEC-...img,format=raw,if=virtio -device virtio-vga-gl -display dbus,p2p=on -usb -device usb-tablet`. `-vga std` alone gives a black/garbled Kodi. First boot auto-resizes STORAGE then lands on the Kodi 10-foot UI. Current stable 12.2.1 = Kodi 21.3.
- **Android TV**: reuse the phone tile's software-GL recipe; Leanback launcher is **D-pad driven** (arrow keys). Match the current Android tile's kernel/Mesa to skip a fresh GL debug cycle.
- **webOS TV**: emulator deprecated after webOS TV 22 (last = 6.0 on VirtualBox 6.1, LG dev-account gated). `qemu-img convert -O qcow2 webos.vmdk webos.qcow2` then `-device virtio-vga-gl`. **Clean open alternative: webOS OSE** (Apache-2.0) ships a `qemux86-64` `.wic.vmdk.gz` you build yourself.
- **Pebble** (on-brand, MV 5): assemble flash — `truncate -s 64k tintin_boot.bin; cat tintin_boot.bin tintin_fw.bin > micro_flash.bin; truncate -s 512k micro_flash.bin`. Per platform (from pebble-tool `emulator.py`): basalt/color `-machine pebble-snowy-bb -cpu cortex-m4 -pflash qemu_spi_flash.bin`; chalk/round `-machine pebble-s4-bb`. The fork predates dbus → **must be bridged**. Boots to a watchface standalone; upscale the tiny screen.
- **Wear OS**: install Android Studio in a captured Linux tile, `emulator @WearRound -gpu swiftshader_indirect -no-snapshot` full-screen. ranchu isn't stock QEMU → bridge. Use an **older API level** for a self-contained watchface (newer wants Play sign-in).
- **Tizen**: the `maru` fork has a custom display/skin → won't accept dbus → host it inside a captured Linux tile; needs **nested KVM** or it drops to slow TCG. **One Tizen Studio install serves both the TV and Wear tiles.** Re-verify the exact TV/Wear image path (wiki.tizen.org refused direct fetch).
- **AsteroidOS**: `qemu-system-x86_64 -enable-kvm -kernel bzImage-emulator.bin -device virtio-vga-gl -drive format=raw,file=asteroid-...rootfs.ext4 -m 512 -usb -device usb-tablet --append 'root=/dev/sda rw video=800x800' -display dbus,p2p=on,gl=on`. Boots the Lipstick/Nemo Qt-Wayland round watch face. Hard requirement: GL-capable virtio-gpu → software Mesa on this host (the whole effort).
- **Dead-ends** (note only): Roku (no image; 2026 cloud emulator is SaaS; brs-engine is an app simulator), watchOS (macOS-locked UIKit sim), Fitbit/Garmin (app-level simulators).

## 10. Vendor-SDK mobile OSes

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| BlackBerry 10 (QNX) | https://archive.org/details/blackberry10-device-simulator (✓) | preservation | x86-64 VMware vmdk → qcow2 | none | ~507 MB–1.3 GB | small | promising | 4 |
| Symbian S60 (v3/v5/S^3) | EKA2L1 https://github.com/EKA2L1/EKA2L1/releases (✓); Dumber https://github.com/EKA2L1/Dumber | emulator GPL; ROMs contested/preservation | EKA2L1 + device ROM dump | **device ROM dump** (per phone) | ROM ~50–250 MB | medium | needs-bridge (light) | 5 |
| Palm OS 4 (68k) & 5 (ARM) | ROMs https://palmdb.net/app/palm-roms-complete ; CloudpilotEmu https://cloudpilot-emu.github.io/ ; uARM https://github.com/uARM-Palm/uARM (~) | emulators open; ROMs preservation | emulator + Palm ROM | **Palm ROM** (.rom) | ROM ~2–16 MB | small | needs-bridge (light) | 4 |
| Windows CE / CEPC (CE5/6/WEC7/2013) | https://github.com/WindowsNT351/CE-Collections (✓); https://archive.org/details/win-ce-6-emulator_202201 | preservation | x86 CEPC (nk.bin + loadcepc) | none | nk.bin ~10–40 MB | medium | promising | 3 |
| Windows Mobile 6.x / Pocket PC | https://archive.org/details/WM6LocalizedEmulatorImages + https://archive.org/details/WMSDK (~) | preservation (free MS download) | MS Device Emulator + .bin images | .bin IS the OS | ~30–60 MB/img | medium | needs-bridge (Windows) | 4 |
| BlackBerry OS pre-10 (5/6/7) | https://archive.org/details/blackberryos-smartphone-simulator (~) | preservation (free RIM download) | fledge.exe Win32 sim | none (fledge bundles OS) | ~50–150 MB | medium | needs-bridge (Windows) | 4 |
| Symbian UIQ (P800/P900) | archive.org UIQ/Symbian SDK collections (~, scarce) | preservation | legacy Win32 epoc.exe | none | ~200–600 MB | large | **dead-end** | 4 |
| Windows Phone 7 / 8 | archive.org WP SDK emulator collections (~) | preservation (free MS SDK) | Virtual PC / Hyper-V VHD | none | WP7 ~0.5–1 GB / WP8 ~1.5–3 GB | large | **dead-end** | 4 |
| Fire OS | https://github.com/worthdoingbadly/fireos-android-emulator-repack (✓, scripts only) | contested (needs Amazon OTA) | Android system.img | OTA-extracted image | ~1.5–4 GB | medium | needs-bridge | 2 |

**bridgeNeeded:** most of the family. **Light Linux bridge**: Symbian S60
(EKA2L1 native), Palm OS (CloudpilotEmu WASM / uARM), Fire OS (Android emulator).
**Heavy — nested captured Windows guest**: BlackBerry pre-10 (`fledge.exe`),
Windows Mobile 6.x (MS Device Emulator), Symbian UIQ (legacy `epoc.exe`), Windows
Phone (XDE/Hyper-V). **No bridge**: BlackBerry 10 (x86-64 vmdk→qcow2) and Windows
CE CEPC (native `qemu-system-i386`). Highest-leverage single build = the reusable
**captured-Windows-guest bridge** (unlocks UIQ, BB pre-10, WinMo 6.x, WP).

Notable recipes / gotchas:
- **BlackBerry 10** (best effort:payoff): extract the `.vmdk`, `qemu-img convert -O qcow2 BlackBerry10Simulator.vmdk bb10.qcow2`, then `qemu-system-x86_64 -enable-kvm -m 2048 -smp 2 -drive file=bb10.qcow2,format=qcow2 -vga vmware -net nic,model=e1000 -net user -usbdevice tablet`. **`-vga vmware`** (image expects VMware SVGA). QNX guest → thematically pairs with the existing QNX 6.5 tile. Full Windows set ~9.3 GB, versions BB10 0.09–10.3.2 (stable 10.3.1.2558).
- **Symbian S60** via **EKA2L1** (MV 5, light bridge): full-screen in a captured Linux tile, one-time `File > Install > Device` pointing at a ROM (+RPKG via the "Dumber" tool or preservation RPKG packs). Supports S60v1/v2/v3/v5, S^3, S80 — **NOT** S^2/S90/**UIQ**. No qemu-system-arm involved (high-level emulator). No official Linux maintainer (CI builds).
- **Palm OS**: easiest = **CloudpilotEmu** in a kiosk-Chromium full-screen inside a Linux tile — handles both 68k (OS≤4, POSE core) and **ARM Tungsten E2 (OS5, uARM core; CloudpilotEmu 2.0 added OS5 late 2025)**. POSE alone is **68k-only** — don't expect it to run OS5. ROMs on PalmDB. Graffiti via mouse.
- **Windows CE CEPC** (only Windows-mobile tile that boots as a plain x86 guest): `qemu-system-i386 -m 128 -fda loadcepc-boot.img -hda ce6.img -vga std -net nic,model=pcnet -net user` (loadcepc chainloads `nk.bin`). **pre-CE5 (CE2.x/3.x, PPC2000/02/03) will NOT boot cleanly on QEMU** — 86Box for those; realistic QEMU targets are CE5/CE6/WEC7/WEC2013.
- **Windows Mobile 6.x** / **BlackBerry pre-10**: Win32 apps → run `DeviceEmulator.exe` / `fledge.exe` full-screen inside a captured **Windows** guest (both run standalone, no Visual Studio). WinMo networking needs the Virtual PC 2007 NIC.
- **Dead-ends**: **Symbian UIQ** — EKA2L1 refuses UIQ (checks a version file UIQ stores elsewhere; issue #492 unresolved) → only the fragile legacy Windows SDK emulator. **Windows Phone** — WP8 is Hyper-V/XDE-locked (video over an RDP-like channel, no plain framebuffer); WP7 marginally tractable via raw-VHD extraction. **Fire OS** — no clean prebuilt image (repo is scripts targeting Apple-Silicon arm64), duplicates the Android tile.
- **Corrections to prior fork notes**: CEPC is NOT a clean easy win for *old* CE (only CE5+); POSE covers Palm ≤4 only; EKA2L1 does not support UIQ.

---

## 11. TRON / BTRON — Japanese desktop (native QEMU-x86)

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| 超漢字 / B-right/V (BTRON3) | https://archive.org/details/chokanji (✓, item `chokanji`, `chokanji.zip` sha256 `b8fd99a9…`) | preservation (Personal Media commercial; terms unclear) | zip → nested rar/7z; `qemuckj/mc.img` = pre-installed raw disk | none | 810 MB set | small | **works-known** (LIVE station `chokanji`) | 5 |

**bridgeNeeded:** none — native QEMU-x86, drops straight into the streamhost
`-display dbus,p2p=on` pipeline.

Ken Sakamura's BTRON3 desktop — the commercial heir to the TRON school-computer
plan the US **Super-301** trade fight shut down in 1989. The visual hook is the
"real object / virtual object" desktop and a colossal kanji character set.

Notable recipe / gotchas (station `chokanji`, LIVE):
- The operator-provided archive.org set bundles a community **QEMU-CKJ** port
  whose `qemuckj/mc.img` is a **pre-installed, bootable B-right/V Kernel 4.202
  disk** — no install to automate. Repack it: `unar` the nested `qemuckj.7z`,
  then `qemu-img convert -S 0 -f raw -O qcow2 mc.img chokanji.qcow2` (use `-S 0`;
  zero-run detection produced an empty qcow2 on the ZFS store).
- `qemu-system-x86_64 -enable-kvm -m 256 -machine pc-i440fx-11.0,vmport=off -cpu host -boot c -vga cirrus -drive file=chokanji.qcow2,format=qcow2,if=ide`.
  **`vmport=off` is essential:** the disk is an ex-VMware guest, so QEMU's default
  `vmmouse` becomes the current pointer and swallows all injected motion (the hand
  cursor never moves); disabling it lets the default PS/2 relative mouse through.
  BTRON has no absolute/tablet driver → **relative** pointer. `-vga std` renders
  black; the driver is Cirrus-specific. 800×600.
- The **consumer 超漢字V 4.540** (`ckv-setup.exe` inside `CKV4540.iso`) is a Delphi
  self-extractor that deploys a VMware VM on Windows; its disk image is **not
  host-extractable without Windows**, so the exhibit ships the QEMU-CKJ `mc.img`
  (B-right/V 4.202) instead. Details: `docs/guests/chokanji.md`.

---

## Coverage vs the current registry lineup

Two entries are showcase posters (macOS, RISC OS 5 — both static, no live guest).
Most of the
BSD/UNIX/DOS-GUI/classic-Mac/NT/home-computer/minicomputer candidates this
catalog originally scoped are built; run
`python3 scripts/stations-registry.py count` for the live count instead of
trusting a number in this doc.

Gaps this catalog identified, with their status on 2026-12-29:
- **No pre-CDE non-Solaris commercial UNIX beyond what shipped** → UnixWare/SCO, [#90](https://github.com/Wnt/kernel-hive/issues/90)
  (HP-UX, SunOS 4.1.4 and IRIX all shipped as `hpuxvue`, `sunos414`, `irix`).
- **No TV/watch OS** → LibreELEC [#103](https://github.com/Wnt/kernel-hive/issues/103), Pebble [#100](https://github.com/Wnt/kernel-hive/issues/100), AsteroidOS
  [#107](https://github.com/Wnt/kernel-hive/issues/107).
- **Handhelds and telephones**: Palm OS (`palmos`) and Symbian Series 80
  (`nokia9300`) are live. Open: Symbian S60 [#53](https://github.com/Wnt/kernel-hive/issues/53), BlackBerry 10 [#101](https://github.com/Wnt/kernel-hive/issues/101),
  Windows CE [#106](https://github.com/Wnt/kernel-hive/issues/106), webOS [#58](https://github.com/Wnt/kernel-hive/issues/58), MeeGo [#102](https://github.com/Wnt/kernel-hive/issues/102), Maemo
  [#105](https://github.com/Wnt/kernel-hive/issues/105), Firefox OS [#104](https://github.com/Wnt/kernel-hive/issues/104).
- **Mainframes and minicomputers**: `mvs38`, `multics`, `its`, `pdp11` and
  `cpm22` are live. Open: TOPS-20 [#97](https://github.com/Wnt/kernel-hive/issues/97), Research UNIX V7 [#98](https://github.com/Wnt/kernel-hive/issues/98),
  the Altair 8800 [#108](https://github.com/Wnt/kernel-hive/issues/108).
- **Desktops**: FM Towns (`fmtowns`) and Magic Cap (`magiccap`, `datarover`) are
  live. Open: DESQview/X [#91](https://github.com/Wnt/kernel-hive/issues/91), OpenGEM [#89](https://github.com/Wnt/kernel-hive/issues/89), Syllable
  [#88](https://github.com/Wnt/kernel-hive/issues/88), A2/Bluebottle [#132](https://github.com/Wnt/kernel-hive/issues/132), Inferno [#99](https://github.com/Wnt/kernel-hive/issues/99).
- **Left without a ticket on purpose**: Android TV, webOS TV, Tizen, Wear OS and
  Fire OS (Android and Linux variants of what is here), Ubuntu Touch and Openmoko
  (`postmarketos` covers them), BlackBerry before 10 and Windows Mobile (only
  inside a simulator on Windows), CP/M-86, modern FreeBSD and NetBSD, Mac OS 7.1,
  AIX 7.2 (no graphics), and everything under Parked and Dead-ends.

Deliberate "original vs recreation" pairings (add only intentionally): BeOS↔Haiku,
Inferno/serial-UNIX↔9front, A2↔(book Project Oberon RISC5), BB10↔QNX,
Maemo/Openmoko↔postmarketOS, Fire OS↔Android.

## Dead-ends (can't build on free tooling)

Tru64 was on this list; it shipped as `tru64` via the lab's es40 fork
(`docs/lab/ES40-FORK-BRIEF.md`) and is no longer a dead-end.

- **Symbian UIQ** — EKA2L1 refuses UIQ; only the fragile legacy Windows SDK emulator nested in Windows.
- **Windows Phone 7/8** — WP8 is Hyper-V/XDE-locked (no plain framebuffer); WP7 barely tractable.
- **Openmoko** — mainline QEMU has no neo/gta machine; only the un-buildable ~2008 fork.
- **Maemo 5 device boot (N900)** — not in mainline QEMU (the SDK-under-Xephyr route is the dev image, not a device boot).
- **Roku OS** — no bootable image exists (2026 cloud emulator is SaaS).
- **watchOS / Fitbit OS / Garmin Connect IQ** — no bootable firmware; app-level simulators only (watchOS macOS-locked).

Effort/payoff skips (buildable but not worth it): **Windows Me** (redundant with
Win98, worst stability), **Windows Vista / 7** (Aero GPU-gated → renders as Aero
Basic, contested media), **Fire OS** (redundant with Android, no clean image).

---

*Supersedes the earlier fork drafts `gallery-os-expansion-candidates.md` and
`gallery-os-media-sourcing.md` (both deleted in the 2026-07 restructure) — their
content is folded in and verified here.
Research produced 2026-07-08 by 10 parallel OS-family research agents +
synthesis; see `streamhost/docs/BRIDGE.md` and `docs/guests/c64.md` for the
proven bridge implementation.*

## 12. Linux distributions — native QEMU-x86

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| Ubuntu 4.10 "Warty Warthog" (first Ubuntu, Oct 2004, GNOME 2.8) | http://old-releases.ubuntu.com/releases/4.10/warty-release-live-i386.iso (✓, sha256 `189746859b539c37d978b107589610aa49a7415f7c089d22667867a918591013`, 674 152 448 bytes) | GPL/various (open-source) | live CD ISO, no install | none | 643 MB | small | **works-known (station `ubuntu`)** | 5 |

## 13. Amiga 1000 — host-native FS-UAE, floppy boot

| OS | media URL (verified?) | license | format | ROM | size | effort | feasibility | MV |
|---|---|---|---|---|---|---|---|---|
| Workbench 1.2 rev 33.56 (1987, Commodore, A500 Disk 1+2 GB Extras) on an Amiga 1000 | archive.org item `commodore-amiga-operating-systems-workbench` (verified, sha256 4dfd92a4589346f157593d1a3098966b43e2298c46b749c689b9dc457480be4c / 7edba9fcbffacde7f1bf94920b76c57e2002ae07b877f26de152ae96c631ba69, 901120 bytes each) | proprietary (Commodore); private preservation exhibit, not committed | two ADFs, floppy boot, no HDF/installer | Kickstart v1.2 r33.180 (1986-10, A500/A1000/A2000), sha256 87cddb1f499e32758de20145e73031a84bab299e3f6e5c8487e76d02b2ee9d16, 262144 bytes | small | works-known (**BUILT → `a1000`**, shipped 2026-09-09 alongside `a3000`) | see docs/lab/A1000-WAVE.md |
