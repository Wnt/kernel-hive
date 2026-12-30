# Kernel Hive

**A computer museum you walk through in your browser. Step into the entrance
hall, pick an era and sit down at a running machine: 90+ operating systems from
1959 to today, on more than 140 machines, with highly optimized round-trip
latency.**

<a href="https://kernelhive.fi/brief">
  <img src="docs/media/museum-hall.webp" alt="The entrance hall of the 3D museum: red carpets lead to eight doorways, one for each era from 1959–1979 to the 2020s, past desks with running machines" width="100%">
</a>

[![licence: MIT](https://img.shields.io/badge/licence-MIT-informational)](LICENSE)
[![streamhost: GPL-2.0-or-later](https://img.shields.io/badge/streamhost-GPL--2.0--or--later-informational)](streamhost/LICENSE)

## Major features

- **A 3D museum is the front page.** An entrance hall and eight rooms, one for
  each era. The screens on the desks are the real machines: click one and you
  use it right there, in the room. Take a machine apart down to its chips, or
  read the paper guide on its desk to learn what to type first.
- **Instant machines.** Every guest launches from a full machine-state
  checkpoint — RAM, devices and disk together — and waits paused; the first
  visitor resumes it. A 1999 Alpha workstation is on screen in seconds.
  ([`docs/GUEST-TIERS.md`](docs/GUEST-TIERS.md))
- **A latency-first pipeline, end to end.** Input rides **WebTransport over
  QUIC/UDP**: pointer moves as unreliable datagrams, keys and clicks on their
  own reliable streams, so no class ever blocks another. The whole host-side
  critical path is **Rust** — one daemon per machine pulls a frame only when the
  emulator reports damage, encodes it in-process with **libx264 tuned for zero
  latency**, and ships one access unit per QUIC stream straight into
  **WebCodecs** in the browser. Measured LAN click-to-photon: **~20–25 ms**,
  down from ~200 ms on the WebRTC stack it replaced.
  ([`docs/INPUT-LATENCY.md`](docs/INPUT-LATENCY.md),
  [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md))
- **Headless, low-overhead emulators.** On the host-native path there is no X
  server and no virtual display: QEMU, MAME, VICE, FS-UAE and es40 publish
  their framebuffer straight into shared memory and take input over a control
  socket. An idle desktop costs nothing to stream, and an unwatched machine is
  paused outright. ([`streamhost/docs/DESIGN.md`](streamhost/docs/DESIGN.md),
  [`streamhost/docs/IDLE-PAUSE.md`](streamhost/docs/IDLE-PAUSE.md))
- **Absolute cursor positioning, on every kind of guest.** Machines that only
  understand relative mouse motion still put the cursor exactly under yours:
  closed-loop readback from the graphics chip's registers (AIX, HP-UX), the
  coordinate written into the place the OS keeps its own pointer (classic Mac
  OS, BeOS, Rhapsody, DOS GUIs), or the guest's own X server warped from
  outside (Amiga UNIX, the Linux and BSD fleet).
  ([`docs/lab/INPUT-DEBUGGING.md`](docs/lab/INPUT-DEBUGGING.md))
- **Patched emulators.** MAME, QEMU, VICE, FS-UAE, es40, Iris and EKA2L1 are all forked
  for shared-memory scanout, control-socket input, savestates and the device models
  these machines needed — see [Emulator forks](#emulator-forks).
- **A private 1990s internet.** Period browsers reach an archived 1998 web;
  ICQ and AIM connect the machines to each other and to a chatbot. No
  route to today. ([`docs/lab/RETRONET-BRIEF.md`](docs/lab/RETRONET-BRIEF.md))
- **No account needed.** Open the page and use the machines. There is nothing to
  sign up for. ([`docs/PUBLIC-GALLERY.md`](docs/PUBLIC-GALLERY.md))

## Visit the museum

**[kernelhive.fi](https://kernelhive.fi/brief)**

The front page is the 3D museum. Walk from the entrance hall into a room, click a
machine and use it where it stands. It works on a phone too. You need no account
and no invitation; only Windows 11 is kept for invited visitors, who sign in
with a passkey.

Prefer a list? [`/grid`](https://kernelhive.fi/grid) has every machine on one
plain page, and each machine has a page of its own at `/os/<id>`, with its
write-up and photographs of the real hardware. The public path (edge, gates,
media plane) is in [`docs/PUBLIC-GALLERY.md`](docs/PUBLIC-GALLERY.md).

## The lineup

Every machine on the floor, by the decade it came from. Each one is a link
straight into the running system.

<img src="docs/media/hero.webp" alt="Twenty desktops from the collection, side by side" width="100%">

<!-- lineup:start -->
### 1959–1969

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/pdp1"><img src="spa/public/posters/pdp1/desktop.webp" width="150" alt="DEC PDP-1"></a><br><sub>DEC PDP-1 · 1959</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/cdc6600"><img src="spa/public/posters/cdc6600/desktop.webp" width="150" alt="CDC 6600"></a><br><sub>CDC 6600 · 1964</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/pdp7"><img src="spa/public/posters/pdp7/desktop.webp" width="150" alt="DEC PDP-7"></a><br><sub>DEC PDP-7 · 1964</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/its"><img src="spa/public/posters/its/desktop.webp" width="150" alt="MIT ITS"></a><br><sub>MIT ITS · 1967</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/besm6"><img src="spa/public/posters/besm6/desktop.webp" width="150" alt="BESM-6"></a><br><sub>BESM-6 · 1968</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/multics"><img src="spa/public/posters/multics/desktop.webp" width="150" alt="Multics"></a><br><sub>Multics · 1969</sub></td>
</tr>
</table>

### 1970s

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/decos"><img src="spa/public/posters/decos/desktop.webp" width="150" alt="DEC PDP-11 — RT-11, RSX-11M, RSTS/E"></a><br><sub>DEC PDP-11 — RT-11, RSX-11M, RSTS/E · 1970</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/alto"><img src="spa/public/posters/alto/desktop.webp" width="150" alt="Xerox Alto II"></a><br><sub>Xerox Alto II · 1973</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/gt40"><img src="spa/public/posters/gt40/desktop.webp" width="150" alt="DEC GT40"></a><br><sub>DEC GT40 · 1973</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/pdp11"><img src="spa/public/posters/pdp11/desktop.webp" width="150" alt="DEC PDP-11/70 — 2.11BSD"></a><br><sub>DEC PDP-11/70 — 2.11BSD · 1975</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/pet2001"><img src="spa/public/posters/pet2001/desktop.webp" width="150" alt="Commodore PET 2001"></a><br><sub>Commodore PET 2001 · 1977</sub></td>
</tr>
</table>

### 1980s

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/cbm8032"><img src="spa/public/posters/cbm8032/desktop.webp" width="150" alt="Commodore CBM 8032"></a><br><sub>Commodore CBM 8032 · 1980</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/trs80m3"><img src="spa/public/posters/trs80m3/desktop.webp" width="150" alt="TRS-80 Model III"></a><br><sub>TRS-80 Model III · 1980</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/vic20"><img src="spa/public/posters/vic20/desktop.webp" width="150" alt="Commodore VIC-20"></a><br><sub>Commodore VIC-20 · 1980</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/bbcmicro"><img src="spa/public/posters/bbcmicro/desktop.webp" width="150" alt="Acorn BBC Micro Model B"></a><br><sub>Acorn BBC Micro Model B · 1981</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/mvs38"><img src="spa/public/posters/mvs38/desktop.webp" width="150" alt="IBM MVS 3.8j"></a><br><sub>IBM MVS 3.8j · 1981</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/star"><img src="spa/public/posters/star/desktop.webp" width="150" alt="Xerox Star 8010"></a><br><sub>Xerox Star 8010 · 1981</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/zx81"><img src="spa/public/posters/zx81/desktop.webp" width="150" alt="Sinclair ZX81"></a><br><sub>Sinclair ZX81 · 1981</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/c64"><img src="spa/public/posters/c64/desktop.webp" width="150" alt="Commodore 64"></a><br><sub>Commodore 64 · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/c64basic"><img src="spa/public/posters/c64basic/desktop.webp" width="150" alt="Commodore 64 BASIC"></a><br><sub>Commodore 64 BASIC · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/cbm2"><img src="spa/public/posters/cbm2/desktop.webp" width="150" alt="Commodore CBM 720"></a><br><sub>Commodore CBM 720 · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/cpm22"><img src="spa/public/posters/cpm22/desktop.webp" width="150" alt="CP/M 2.2 -- Kaypro II"></a><br><sub>CP/M 2.2 -- Kaypro II · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/dragon32"><img src="spa/public/posters/dragon32/desktop.webp" width="150" alt="Dragon 32"></a><br><sub>Dragon 32 · 1982</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/mpf2"><img src="spa/public/posters/mpf2/desktop.webp" width="150" alt="Multitech Microprofessor II"></a><br><sub>Multitech Microprofessor II · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/zxspectrum"><img src="spa/public/posters/zxspectrum/desktop.webp" width="150" alt="Sinclair ZX Spectrum 48K"></a><br><sub>Sinclair ZX Spectrum 48K · 1982</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/atari800xl"><img src="spa/public/posters/atari800xl/desktop.webp" width="150" alt="Atari 800XL"></a><br><sub>Atari 800XL · 1983</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/svi328"><img src="spa/public/posters/svi328/desktop.webp" width="150" alt="Spectravideo SV-328 — BASIC"></a><br><sub>Spectravideo SV-328 — BASIC · 1983</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/vision"><img src="spa/public/posters/vision/desktop.webp" width="150" alt="Visi On 1.0"></a><br><sub>Visi On 1.0 · 1983</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/crayconsole"><img src="spa/public/posters/crayconsole/desktop.webp" width="150" alt="Cray X-MP I/O console"></a><br><sub>Cray X-MP I/O console · 1984</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/craystation"><img src="spa/public/posters/craystation/desktop.webp" width="150" alt="Cray X-MP operator station"></a><br><sub>Cray X-MP operator station · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/lisa"><img src="spa/public/posters/lisa/desktop.webp" width="150" alt="Lisa Office System 3.1"></a><br><sub>Lisa Office System 3.1 · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/macsys1"><img src="spa/public/posters/macsys1/desktop.webp" width="150" alt="Macintosh 512K"></a><br><sub>Macintosh 512K · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/oricatmos"><img src="spa/public/posters/oricatmos/desktop.webp" width="150" alt="Oric Atmos"></a><br><sub>Oric Atmos · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/plus4"><img src="spa/public/posters/plus4/desktop.webp" width="150" alt="Commodore Plus/4"></a><br><sub>Commodore Plus/4 · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/sinclairql"><img src="spa/public/posters/sinclairql/desktop.webp" width="150" alt="Sinclair QL"></a><br><sub>Sinclair QL · 1984</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/svi328cpm"><img src="spa/public/posters/svi328cpm/desktop.webp" width="150" alt="Spectravideo SV-328 — CP/M"></a><br><sub>Spectravideo SV-328 — CP/M · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/svi728"><img src="spa/public/posters/svi728/desktop.webp" width="150" alt="Spectravideo SVI-728 — BASIC"></a><br><sub>Spectravideo SVI-728 — BASIC · 1984</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/a1000"><img src="spa/public/posters/a1000/desktop.webp" width="150" alt="Amiga 1000"></a><br><sub>Amiga 1000 · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/amstradcpc"><img src="spa/public/posters/amstradcpc/desktop.webp" width="150" alt="Amstrad CPC 6128"></a><br><sub>Amstrad CPC 6128 · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/apple2e"><img src="spa/public/posters/apple2e/desktop.webp" width="150" alt="Apple //e"></a><br><sub>Apple //e · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/c128"><img src="spa/public/posters/c128/desktop.webp" width="150" alt="Commodore 128"></a><br><sub>Commodore 128 · 1985</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/daybreak"><img src="spa/public/posters/daybreak/desktop.webp" width="150" alt="Xerox 6085"></a><br><sub>Xerox 6085 · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/msdoswin1"><img src="spa/public/posters/msdoswin1/desktop.webp" width="150" alt="MS-DOS 6.22 + Windows 1.0"></a><br><sub>MS-DOS 6.22 + Windows 1.0 · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/svi738"><img src="spa/public/posters/svi738/desktop.webp" width="150" alt="Spectravideo SVI-738 — CP/M"></a><br><sub>Spectravideo SVI-738 — CP/M · 1985</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/apple2gs"><img src="spa/public/posters/apple2gs/desktop.webp" width="150" alt="Apple IIGS"></a><br><sub>Apple IIGS · 1986</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/armeval"><img src="spa/public/posters/armeval/desktop.webp" width="150" alt="Acorn ARM Evaluation System"></a><br><sub>Acorn ARM Evaluation System · 1986</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/atarist"><img src="spa/public/posters/atarist/desktop.webp" width="150" alt="Atari ST (EmuTOS GEM)"></a><br><sub>Atari ST (EmuTOS GEM) · 1986</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/msx2"><img src="spa/public/posters/msx2/desktop.webp" width="150" alt="MSX2"></a><br><sub>MSX2 · 1986</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/perq"><img src="spa/public/posters/perq/desktop.webp" width="150" alt="PERQ POS G.7"></a><br><sub>PERQ POS G.7 · 1986</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/vax43bsd"><img src="spa/public/posters/vax43bsd/desktop.webp" width="150" alt="4.3BSD"></a><br><sub>4.3BSD · 1986</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/amiga"><img src="spa/public/posters/amiga/desktop.webp" width="150" alt="Amiga 500"></a><br><sub>Amiga 500 · 1987</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ps2m80"><img src="spa/public/posters/ps2m80/desktop.webp" width="150" alt="IBM PS/2 Model 80"></a><br><sub>IBM PS/2 Model 80 · 1987</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/apple2"><img src="spa/public/posters/apple2/desktop.webp" width="150" alt="Apple II"></a><br><sub>Apple II · 1988</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/domainos"><img src="spa/public/posters/domainos/desktop.webp" width="150" alt="Apollo Domain/OS"></a><br><sub>Apollo Domain/OS · 1988</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/hp370"><img src="spa/public/posters/hp370/desktop.webp" width="150" alt="HP 9000 Model 370"></a><br><sub>HP 9000 Model 370 · 1988</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/kc854"><img src="spa/public/posters/kc854/desktop.webp" width="150" alt="KC 85/4"></a><br><sub>KC 85/4 · 1988</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/medley"><img src="spa/public/posters/medley/desktop.webp" width="150" alt="Interlisp Medley"></a><br><sub>Interlisp Medley · 1988</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/samcoupe"><img src="spa/public/posters/samcoupe/desktop.webp" width="150" alt="SAM Coupé"></a><br><sub>SAM Coupé · 1989</sub></td>
</tr>
</table>

### 1990s

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/a3000"><img src="spa/public/posters/a3000/desktop.webp" width="150" alt="Amiga 3000"></a><br><sub>Amiga 3000 · 1990</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ataritt"><img src="spa/public/posters/ataritt/desktop.webp" width="150" alt="Atari TT030"></a><br><sub>Atari TT030 · 1990</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/os213"><img src="spa/public/posters/os213/desktop.webp" width="150" alt="OS/2 1.3"></a><br><sub>OS/2 1.3 · 1990</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/pcgeos"><img src="spa/public/posters/pcgeos/desktop.webp" width="150" alt="PC/GEOS Ensemble"></a><br><sub>PC/GEOS Ensemble · 1990</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/symbolics"><img src="spa/public/posters/symbolics/desktop.webp" width="150" alt="Symbolics XL1200"></a><br><sub>Symbolics XL1200 · 1990</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/msxturbor"><img src="spa/public/posters/msxturbor/desktop.webp" width="150" alt="MSX turbo R"></a><br><sub>MSX turbo R · 1991</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/newsos"><img src="spa/public/posters/newsos/desktop.webp" width="150" alt="NEWS-OS 4.1R"></a><br><sub>NEWS-OS 4.1R · 1991</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/xenix"><img src="spa/public/posters/xenix/desktop.webp" width="150" alt="SCO Xenix 386"></a><br><sub>SCO Xenix 386 · 1991</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/amix"><img src="spa/public/posters/amix/desktop.webp" width="150" alt="Amiga UNIX (AMIX)"></a><br><sub>Amiga UNIX (AMIX) · 1992</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/linux012"><img src="spa/public/posters/linux012/desktop.webp" width="150" alt="Linux 0.12"></a><br><sub>Linux 0.12 · 1992</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/riscos3"><img src="spa/public/posters/riscos3/desktop.webp" width="150" alt="RISC OS 3.11"></a><br><sub>RISC OS 3.11 · 1992</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/aux"><img src="spa/public/posters/aux/desktop.webp" width="150" alt="A/UX 3.0.1"></a><br><sub>A/UX 3.0.1 · 1993</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/drsnx"><img src="spa/public/posters/drsnx/desktop.webp" width="150" alt="ICL DRS/NX"></a><br><sub>ICL DRS/NX · 1993</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/indigo2"><img src="spa/public/posters/indigo2/desktop.webp" width="150" alt="SGI Indigo2"></a><br><sub>SGI Indigo2 · 1993</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/win311"><img src="spa/public/posters/win311/desktop.webp" width="150" alt="Windows 3.11"></a><br><sub>Windows 3.11 · 1993</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/indyr4400"><img src="spa/public/posters/indyr4400/desktop.webp" width="150" alt="SGI Indy R4400"></a><br><sub>SGI Indy R4400 · 1994</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/nextstep"><img src="spa/public/posters/nextstep/desktop.webp" width="150" alt="NeXTSTEP 3.3"></a><br><sub>NeXTSTEP 3.3 · 1994</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/sunos414"><img src="spa/public/posters/sunos414/desktop.webp" width="150" alt="SunOS 4.1.4 / OpenWindows"></a><br><sub>SunOS 4.1.4 / OpenWindows · 1994</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/voyager"><img src="spa/public/posters/voyager/desktop.webp" width="150" alt="SPARCstation Voyager"></a><br><sub>SPARCstation Voyager · 1994</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/bebox"><img src="spa/public/posters/bebox/desktop.webp" width="150" alt="BeBox"></a><br><sub>BeBox · 1995</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/fmtowns"><img src="spa/public/posters/fmtowns/desktop.webp" width="150" alt="FM TOWNS"></a><br><sub>FM TOWNS · 1995</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/magiccap"><img src="spa/public/posters/magiccap/desktop.webp" width="150" alt="Magic Cap for Windows"></a><br><sub>Magic Cap for Windows · 1995</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/nt351"><img src="spa/public/posters/nt351/desktop.webp" width="150" alt="Windows NT 3.51"></a><br><sub>Windows NT 3.51 · 1995</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/win95"><img src="spa/public/posters/win95/desktop.webp" width="150" alt="Windows 95"></a><br><sub>Windows 95 · 1995</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/copland"><img src="spa/public/posters/copland/desktop.webp" width="150" alt="Copland"></a><br><sub>Copland · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/hpuxvue"><img src="spa/public/posters/hpuxvue/desktop.webp" width="150" alt="HP-UX 10.20 / HP VUE"></a><br><sub>HP-UX 10.20 / HP VUE · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/macos753"><img src="spa/public/posters/macos753/desktop.webp" width="150" alt="Mac OS 7.5.3"></a><br><sub>Mac OS 7.5.3 · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/nt4"><img src="spa/public/posters/nt4/desktop.webp" width="150" alt="Windows NT 4.0"></a><br><sub>Windows NT 4.0 · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/o2"><img src="spa/public/posters/o2/desktop.webp" width="150" alt="SGI O2"></a><br><sub>SGI O2 · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/onyx2"><img src="spa/public/posters/onyx2/desktop.webp" width="150" alt="SGI Onyx2"></a><br><sub>SGI Onyx2 · 1996</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/os2warp"><img src="spa/public/posters/os2warp/desktop.webp" width="150" alt="OS/2 Warp 4"></a><br><sub>OS/2 Warp 4 · 1996</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/minix2"><img src="spa/public/posters/minix2/desktop.webp" width="150" alt="Minix 2.0.4"></a><br><sub>Minix 2.0.4 · 1997</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/octane"><img src="spa/public/posters/octane/desktop.webp" width="150" alt="SGI Octane"></a><br><sub>SGI Octane · 1997</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/palmos"><img src="spa/public/posters/palmos/desktop.webp" width="150" alt="PalmPilot Professional (Palm OS 2.0)"></a><br><sub>PalmPilot Professional (Palm OS 2.0) · 1997</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/palmpc"><img src="spa/public/posters/palmpc/desktop.webp" width="150" alt="PalmPilot's PC (Windows 95)"></a><br><sub>PalmPilot's PC (Windows 95) · 1997</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/slackware"><img src="spa/public/posters/slackware/desktop.webp" width="150" alt="Slackware 3.4"></a><br><sub>Slackware 3.4 · 1997</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/datarover"><img src="spa/public/posters/datarover/desktop.webp" width="150" alt="General Magic DataRover 840"></a><br><sub>General Magic DataRover 840 · 1998</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/g3aio"><img src="spa/public/posters/g3aio/desktop.webp" width="150" alt="Power Macintosh G3 All-in-One"></a><br><sub>Power Macintosh G3 All-in-One · 1998</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/rhapsody"><img src="spa/public/posters/rhapsody/desktop.webp" width="150" alt="Rhapsody DR2"></a><br><sub>Rhapsody DR2 · 1998</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/aix432"><img src="spa/public/posters/aix432/desktop.webp" width="150" alt="IBM RS/6000 — AIX 4.3.3"></a><br><sub>IBM RS/6000 — AIX 4.3.3 · 1999</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/netbsd14"><img src="spa/public/posters/netbsd14/desktop.webp" width="150" alt="NetBSD 1.4.1"></a><br><sub>NetBSD 1.4.1 · 1999</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/oberon"><img src="spa/public/posters/oberon/desktop.webp" width="150" alt="ETH Native Oberon 2.3.6"></a><br><sub>ETH Native Oberon 2.3.6 · 1999</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/ultra80"><img src="spa/public/posters/ultra80/desktop.webp" width="150" alt="Sun Ultra 80"></a><br><sub>Sun Ultra 80 · 1999</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/w2kalpha"><img src="spa/public/posters/w2kalpha/desktop.webp" width="150" alt="Windows 2000 for Alpha"></a><br><sub>Windows 2000 for Alpha · 1999</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/win98se"><img src="spa/public/posters/win98se/desktop.webp" width="150" alt="Windows 98 SE"></a><br><sub>Windows 98 SE · 1999</sub></td>
</tr>
</table>

### 2000s

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/beos"><img src="spa/public/posters/beos/desktop.webp" width="150" alt="BeOS R5"></a><br><sub>BeOS R5 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/blade1000"><img src="spa/public/posters/blade1000/desktop.webp" width="150" alt="Sun Blade 1000"></a><br><sub>Sun Blade 1000 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/debian22"><img src="spa/public/posters/debian22/desktop.webp" width="150" alt="Debian GNU/Linux 2.2"></a><br><sub>Debian GNU/Linux 2.2 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/proliant380"><img src="spa/public/posters/proliant380/desktop.webp" width="150" alt="Compaq ProLiant DL380"></a><br><sub>Compaq ProLiant DL380 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/redhat62"><img src="spa/public/posters/redhat62/desktop.webp" width="150" alt="Red Hat Linux 6.2"></a><br><sub>Red Hat Linux 6.2 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/suse64"><img src="spa/public/posters/suse64/desktop.webp" width="150" alt="SuSE Linux 6.4"></a><br><sub>SuSE Linux 6.4 · 2000</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/win2000"><img src="spa/public/posters/win2000/desktop.webp" width="150" alt="Windows 2000"></a><br><sub>Windows 2000 · 2000</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/c3700"><img src="spa/public/posters/c3700/desktop.webp" width="150" alt="hp workstation c3700"></a><br><sub>hp workstation c3700 · 2001</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/g4cube"><img src="spa/public/posters/g4cube/desktop.webp" width="150" alt="Power Mac G4 Cube"></a><br><sub>Power Mac G4 Cube · 2001</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/macos9"><img src="spa/public/posters/macos9/desktop.webp" width="150" alt="Mac OS 9.2.2"></a><br><sub>Mac OS 9.2.2 · 2001</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/winxp"><img src="spa/public/posters/winxp/desktop.webp" width="150" alt="Windows XP"></a><br><sub>Windows XP · 2001</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/fuel"><img src="spa/public/posters/fuel/desktop.webp" width="150" alt="SGI Fuel"></a><br><sub>SGI Fuel · 2002</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/tru64"><img src="spa/public/posters/tru64/desktop.webp" width="150" alt="Tru64 UNIX"></a><br><sub>Tru64 UNIX · 2002</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/v120"><img src="spa/public/posters/v120/desktop.webp" width="150" alt="Sun Fire V120"></a><br><sub>Sun Fire V120 · 2002</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/win2008"><img src="spa/public/posters/win2008/desktop.webp" width="150" alt="HP Workstation zx6000"></a><br><sub>HP Workstation zx6000 · 2002</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/macosx"><img src="spa/public/posters/macosx/desktop.webp" width="150" alt="Mac OS X 10.3 Panther"></a><br><sub>Mac OS X 10.3 Panther · 2003</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/kolibrios"><img src="spa/public/posters/kolibrios/desktop.webp" width="150" alt="KolibriOS"></a><br><sub>KolibriOS · 2004</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ubuntu"><img src="spa/public/posters/ubuntu/desktop.webp" width="150" alt="Ubuntu 4.10 Warty Warthog"></a><br><sub>Ubuntu 4.10 Warty Warthog · 2004</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/freebsd411"><img src="spa/public/posters/freebsd411/desktop.webp" width="150" alt="FreeBSD 4.11"></a><br><sub>FreeBSD 4.11 · 2005</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/g5"><img src="spa/public/posters/g5/desktop.webp" width="150" alt="Power Mac G5"></a><br><sub>Power Mac G5 · 2005</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/nokia9300"><img src="spa/public/posters/nokia9300/desktop.webp" width="150" alt="Nokia 9300 Communicator"></a><br><sub>Nokia 9300 Communicator · 2005</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/p5550q"><img src="spa/public/posters/p5550q/desktop.webp" width="150" alt="IBM System p5 550Q"></a><br><sub>IBM System p5 550Q · 2005</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/solaris"><img src="spa/public/posters/solaris/desktop.webp" width="150" alt="Solaris CDE"></a><br><sub>Solaris CDE · 2005</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/chokanji"><img src="spa/public/posters/chokanji/desktop.webp" width="150" alt="Chokanji (超漢字)"></a><br><sub>Chokanji (超漢字) · 2006</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/ultra40"><img src="spa/public/posters/ultra40/desktop.webp" width="150" alt="Sun Ultra 40"></a><br><sub>Sun Ultra 40 · 2006</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ultra45"><img src="spa/public/posters/ultra45/desktop.webp" width="150" alt="Sun Ultra 45"></a><br><sub>Sun Ultra 45 · 2006</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/xserve"><img src="spa/public/posters/xserve/desktop.webp" width="150" alt="Apple Xserve"></a><br><sub>Apple Xserve · 2007</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/xserve2008"><img src="spa/public/posters/xserve2008/desktop.webp" width="150" alt="Apple Xserve (Early 2008)"></a><br><sub>Apple Xserve (Early 2008) · 2007</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/pcbsd"><img src="spa/public/posters/pcbsd/desktop.webp" width="150" alt="PC-BSD 1.5.1"></a><br><sub>PC-BSD 1.5.1 · 2008</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/redstar2"><img src="spa/public/posters/redstar2/desktop.webp" width="150" alt="Red Star OS 2.0"></a><br><sub>Red Star OS 2.0 · 2009</sub></td>
</tr>
</table>

### 2010s–2020s

<table>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/qnx"><img src="spa/public/posters/qnx/desktop.webp" width="150" alt="QNX Neutrino 6.5"></a><br><sub>QNX Neutrino 6.5 · 2010</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/redstar3"><img src="spa/public/posters/redstar3/desktop.webp" width="150" alt="Red Star OS 3.0 Desktop"></a><br><sub>Red Star OS 3.0 Desktop · 2013</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/hpm477"><img src="spa/public/posters/hpm477/desktop.webp" width="150" alt="HP Color LaserJet Pro MFP M477fdw"></a><br><sub>HP Color LaserJet Pro MFP M477fdw · 2015</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/templeos"><img src="spa/public/posters/templeos/desktop.webp" width="150" alt="TempleOS"></a><br><sub>TempleOS · 2017</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/bootos"><img src="spa/public/posters/bootos/desktop.webp" width="150" alt="bootOS"></a><br><sub>bootOS · 2019</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/reactos"><img src="spa/public/posters/reactos/desktop.webp" width="150" alt="ReactOS 0.4.14"></a><br><sub>ReactOS 0.4.14 · 2021</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/win11"><img src="spa/public/posters/win11/desktop.webp" width="150" alt="Windows 11"></a><br><sub>Windows 11 · 2021</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/freedos"><img src="spa/public/posters/freedos/desktop.webp" width="150" alt="FreeDOS"></a><br><sub>FreeDOS · 2022</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/haiku"><img src="spa/public/posters/haiku/desktop.webp" width="150" alt="Haiku R1/beta5"></a><br><sub>Haiku R1/beta5 · 2024</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/helenos"><img src="spa/public/posters/helenos/desktop.webp" width="150" alt="HelenOS"></a><br><sub>HelenOS · 2024</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/openvms"><img src="spa/public/posters/openvms/desktop.webp" width="150" alt="OpenVMS x86-64 9.2"></a><br><sub>OpenVMS x86-64 9.2 · 2024</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ravynos"><img src="spa/public/posters/ravynos/desktop.webp" width="150" alt="ravynOS"></a><br><sub>ravynOS · 2025</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/sculpt"><img src="spa/public/posters/sculpt/desktop.webp" width="150" alt="Genode Sculpt OS"></a><br><sub>Genode Sculpt OS · 2025</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/symbos"><img src="spa/public/posters/symbos/desktop.webp" width="150" alt="SymbOS on MSX2"></a><br><sub>SymbOS on MSX2 · 2025</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/alpine"><img src="spa/public/posters/alpine/desktop.webp" width="150" alt="Alpine Linux"></a><br><sub>Alpine Linux · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/aros"><img src="spa/public/posters/aros/desktop.webp" width="150" alt="AROS"></a><br><sub>AROS · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/ninefront"><img src="spa/public/posters/ninefront/desktop.webp" width="150" alt="9front (Plan 9)"></a><br><sub>9front (Plan 9) · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/olo"><img src="spa/public/posters/olo/desktop.webp" width="150" alt="Olo 2026.12.20"></a><br><sub>Olo 2026.12.20 · 2026</sub></td>
</tr>
<tr>
<td align="center"><a href="https://kernelhive.fi/os/openbsd"><img src="spa/public/posters/openbsd/desktop.webp" width="150" alt="OpenBSD 7.9"></a><br><sub>OpenBSD 7.9 · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/serenityos"><img src="spa/public/posters/serenityos/desktop.webp" width="150" alt="SerenityOS"></a><br><sub>SerenityOS · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/tinycore"><img src="spa/public/posters/tinycore/desktop.webp" width="150" alt="Tiny Core Linux"></a><br><sub>Tiny Core Linux · 2026</sub></td>
<td align="center"><a href="https://kernelhive.fi/os/toaruos"><img src="spa/public/posters/toaruos/desktop.webp" width="150" alt="ToaruOS"></a><br><sub>ToaruOS · 2026</sub></td>
</tr>
</table>
<!-- lineup:end -->

















## Inside the museum

<!-- museum-views:start -->
<a href="https://kernelhive.fi/brief"><img src="docs/media/museum-room.webp" alt="The 1990–1994 room: a round table and green alcoves with period computers under a skylight, and a small map of the museum in the corner" width="100%"></a>

*The 1990–1994 room, one of eight. The map in the corner shows where you are.*

<a href="https://kernelhive.fi/os/indyr4400"><img src="docs/media/museum-indy.webp" alt="Sitting at the SGI Indy in the museum: the IRIX desktop on its monitor, the blue case below, keyboard and mouse in front" width="100%"></a>

*At the controls of an SGI Indy. The IRIX desktop on its monitor is the running machine.*

<a href="https://kernelhive.fi/os/c64basic"><img src="docs/media/museum-apart.webp" alt="A Commodore 64 taken apart in the museum: case, keyboard, circuit board, shield and screws hang above the desk, with a slider below" width="100%"></a>

*A Commodore 64, taken apart. Drag the slider to put it back together.*

<a href="https://kernelhive.fi/os/rhapsody"><img src="docs/media/museum-rhapsody.webp" alt="Rhapsody DR2 in the museum: OmniWeb on the archived 1998 apple.com beside a Terminal" width="100%"></a>

*Rhapsody DR2 on its own page. OmniWeb on the retronet's archived apple.com, May 1998.*

<a href="https://kernelhive.fi/grid"><img src="docs/media/museum-grid.webp" alt="The grid page: the 1990s section open, with cards for Amiga 3000, OS/2 1.3, MSX turbo R, NEWS-OS and Amiga UNIX" width="100%"></a>

*The same collection as a list, at [`/grid`](https://kernelhive.fi/grid), grouped by decade.*
<!-- museum-views:end -->

## How it works

![Browser, streaming daemon and emulator, with the retronet plane beside them](docs/media/architecture.svg)

One Rust daemon per machine: damage-gated capture from shared memory, QMP or an
in-guest agent; in-process x264 + Opus; WebTransport to the browser; input
injected back by whichever channel the guest supports. Behind it, a patched
emulator restored from a checkpoint. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
is the map into the rest.

## Emulator forks

### Machines that run because of this project

Some of the museum's machines did not work in any emulator we found, or not in
a current one, until we changed it:

- **AIX 4.3.3 with its CDE desktop**, IBM RS/6000 (QEMU). We wrote the Matrox
  graphics card that AIX has a driver for. Artyom Tarasenko's work boots AIX, and
  Hervé Poussineau's S3 card gives the firmware its screen.
  ([`aix432.md`](docs/guests/aix432.md))
- **HP Color LaserJet M477** (QEMU). A model of the whole printer, made in a
  sister project, runs HP's own firmware. The other machines print to it. Only
  the last four of its patches are in this repository.
  ([`hpm477.md`](docs/guests/hpm477.md))
- **Nokia 9300 Communicator** (EKA2L1). The Symbian emulator learned Series 80:
  the wide screen, the command buttons, the keyboard and the phone's own window
  server. ([`nokia9300.md`](docs/guests/nokia9300.md))
- **Space Travel on the PDP-7** (Open SIMH). SIMH knew only the text of the
  GRAPHIC-2 display. Now it draws the lines too. ([`pdp7.md`](docs/guests/pdp7.md))
- **Rhapsody DR2 for Intel** (QEMU). A patched QEMU 0.9 ran it, but in today's the
  installer lost its disk interrupts. ([`rhapsody.md`](docs/guests/rhapsody.md))
- **Solaris 2.6 on the SPARCstation Voyager** (LEMU, tenox7's QEMU). It died
  before its first line with the machine's own cg6 graphics.
  ([`voyager.md`](docs/guests/voyager.md))

Others ran already, and we fixed or added something they needed:

| Machine | Emulator | What we did |
|---|---|---|
| SGI Onyx2, O2, Octane, Fuel, Indigo2, Indy | [Iris](https://github.com/techomancer/iris) by techomancer | 3D models on the Onyx2 without missing faces, and its keyboard and snapshots, an O2 that starts every time and answers on the network, a pointer that no longer freezes on the Indigo2, less work for the host when idle ([our branch](https://github.com/Wnt/iris/tree/kernel-hive)) |
| PalmPilot | MAME | Full speed instead of a seventh of it, working buttons and sleep, and HotSync with a Windows 95 PC |
| Acorn with RISC OS 3 | MAME | Floating point, without which !Draw drew nothing |
| Macintosh 512K | MAME | A printer port that prints, no more keys that nobody pressed, and diskettes that change when the Mac asks |
| Atari 800XL | MAME | Star Raiders starts, and there is a RESET key |
| Power Macintosh G3 All-in-One | [DingusPPC](https://github.com/dingusdev/dingusppc) | Ethernet |
| Windows 2000 for Alpha, Tru64 UNIX | [es40](https://github.com/ES40-Emu/es40) | Savestates that restore, and a faster JIT compiler |
| HP-UX 10.20, Mac OS 9, Mac OS X | QEMU | Clock, disk and network that survive a restore. Mac OS X needs half the host CPU |
| Windows NT 4 | QEMU | Correct drawing and restore on the Cirrus graphics card |
| Cray X-MP | cray-sim by Andras Tantos | A clock at full speed instead of a tenth |
| IBM 7094 | s709 by Paul Pierce and David Pitts | Runs in the visitor's browser, with tapes, cards and printer at their real pace |

The patches are in [`streamhost/qemu-patches/`](streamhost/qemu-patches/),
[`scripts/build-guests/patches/`](scripts/build-guests/patches/) and the forks below.

### The forks

<!-- forks:start -->
These emulators have a fork of their own, patched for headless, low-overhead
streaming: a shared-memory framebuffer instead of a window, a control socket for
paced input with an absolute mouse, savestates that actually restore, and the
device models the guests needed. The patches to the other emulators are files in
this repository.

| Fork | Machines | What we patched | ≈ our diff |
|---|---|---|---|
| [Wnt/mame](https://github.com/Wnt/mame) (`irix`, `mpf2`) | Microprofessor II, and the SGI Indy before it moved to Iris | R4600 DRC cache, GIO64/Newport shared-memory framebuffer, a control-socket OSD module for headless input, PS/2 mouse and DMA/RTC fixes | 3.5k lines, 16 commits |
| [Wnt/qemu](https://github.com/Wnt/qemu) (`museum`, `kernel-hive`) | Rhapsody, Mac OS 7.5.3 to X, A/UX, AIX 4.3.3, HP-UX 10.20, SunOS 4.1.4, BeOS and more | dbus console fast-poll, a low-latency `gallery-hid` input device, Cirrus VGA vmstate and ROP fixes, PPC timebase migration, absolute pointer by writing guest RAM, closed-loop 1:1 pointer over the hardware cursor; a Matrox MGA model for AIX, beside Hervé Poussineau's S3 Trio and Artyom Tarasenko's AIX fixes | 7.0k lines, 30 commits |
| [Wnt/vice](https://github.com/Wnt/vice) (`kernel-hive/integrated`) | C64, C128, CBM-II, PET, Plus/4, VIC-20 | headless control-socket input with keymap, shared-memory framebuffer, CRTC restore fixes, raw-PCM audio FIFO, in-process save/load state via a CPU trap, a GEOS pointer, printers, drive lamps | 5.5k lines, 25 commits |
| [Wnt/es40](https://github.com/Wnt/es40) (`main`) | Windows 2000 Alpha, Tru64 UNIX | JIT chain-exit and compile fixes, working savestate and instant resume, paced absolute pointer with per-guest gain, live checkpoint verb, host-freeze absorption | 1.9k lines, 24 commits |
| [Wnt/fs-uae](https://github.com/Wnt/fs-uae) (`kernel-hive/integrated`) | Amiga 1000, Amiga 3000, AmigaOS 3.5, Amiga UNIX | headless native entry (no window, GL or X), shared-memory framebuffer, control socket with mousehack re-arm after restore, 48 kHz PCM FIFO, clean SIGTERM, bounds checks on what the guest sends | 2.4k lines, 18 commits |
| [Wnt/previous](https://github.com/Wnt/previous) (`kernel-hive`) | NeXTSTEP | shared-memory framebuffer, control-socket input paced to the keyboard floor, framebuffer republish and network down/up around checkpoints, raw-PCM audio FIFO | 1.9k lines, 12 commits |
| [Wnt/iris](https://github.com/Wnt/iris) (`kernel-hive`, and `onyx2` for the Onyx2) | SGI Onyx2, O2, Octane, Fuel, Indigo2, Indy | absolute pointer over every graphics board, an idle guest that lets the host rest, snapshots with sound, O2 start and network fixes, a timer fix for the Indigo2 | 4.5k lines, 27 commits |
| [Wnt/EKA2L1](https://github.com/Wnt/EKA2L1) (`s80-integration`) | Nokia 9300 Communicator | Series 80: window server, keyboard, command buttons and fonts, the phone's own ROM servers, opening documents, printing, a kiosk front end | 25.5k lines, 179 commits |

Line counts are additions plus deletions in our own commits, merges left out,
measured on 2026-12-28. Code by others that we only brought in is not counted:
the S3 Trio card, and the newer libslirp in FS-UAE. Design notes: [`docs/lab/ES40-FORK-BRIEF.md`](docs/lab/ES40-FORK-BRIEF.md),
[`docs/lab/FSUAE-NATIVE-BRIEF.md`](docs/lab/FSUAE-NATIVE-BRIEF.md),
the [`irix` branch README](https://github.com/Wnt/mame/tree/irix),
[`streamhost/qemu-patches/`](streamhost/qemu-patches/).
<!-- forks:end -->

## This week at the museum

The museum keeps a written account of every week. The latest one:

<!-- release-notes:start -->
### Week 21 · A museum you can walk through · 2026-12-20 09:00 – 2026-12-27 09:00

#### Screenshots

<table>
<tr>
<td><a href="https://kernelhive.fi/os/pdp1"><img src="spa/public/posters/pdp1/desktop.webp" width="200" alt="DEC PDP-1"></a><br><sub>DEC PDP-1</sub></td>
<td><a href="https://kernelhive.fi/os/cdc6600"><img src="spa/public/posters/cdc6600/desktop.webp" width="200" alt="CDC 6600"></a><br><sub>CDC 6600</sub></td>
<td><a href="https://kernelhive.fi/os/besm6"><img src="spa/public/posters/besm6/desktop.webp" width="200" alt="BESM-6"></a><br><sub>BESM-6</sub></td>
<td><a href="https://kernelhive.fi/os/craystation"><img src="spa/public/posters/craystation/desktop.webp" width="200" alt="Cray X-MP operator station"></a><br><sub>Cray X-MP operator station</sub></td>
</tr>
<tr>
<td><a href="https://kernelhive.fi/os/trs80m3"><img src="spa/public/posters/trs80m3/desktop.webp" width="200" alt="TRS-80 Model III"></a><br><sub>TRS-80 Model III</sub></td>
<td><a href="https://kernelhive.fi/os/datarover"><img src="spa/public/posters/datarover/desktop.webp" width="200" alt="General Magic DataRover 840"></a><br><sub>General Magic DataRover 840</sub></td>
<td><a href="https://kernelhive.fi/os/star"><img src="spa/public/posters/star/desktop.webp" width="200" alt="Xerox Star 8010"></a><br><sub>Xerox Star 8010</sub></td>
<td><a href="https://kernelhive.fi/os/olo"><img src="spa/public/posters/olo/desktop.webp" width="200" alt="Olo 2026.12.20"></a><br><sub>Olo 2026.12.20</sub></td>
</tr>
</table>

Four of the new machines are from the *1960s*. The [PDP-1](https://kernelhive.fi/os/pdp1) plays **Spacewar!** on its round screen, the [PDP-7](https://kernelhive.fi/os/pdp7) runs the Unix of *1969* and prints everything on paper, and the Soviet [BESM-6](https://kernelhive.fi/os/besm6) works in Russian. The fourth, the [CDC 6600](https://kernelhive.fi/os/cdc6600), has two round screens. It draws the tracks of particles on one of them and prints them as a photograph. On the [operator's terminal](https://kernelhive.fi/os/craystation) of a *Cray X-MP* you can type SUBMIT,JMANDEL, and a picture of the Mandelbrot set comes out of the printer. The [TRS-80 Model III](https://kernelhive.fi/os/trs80m3) starts with a menu of games. The [DataRover 840](https://kernelhive.fi/os/datarover) by General Magic has the last version of **Magic Cap**. The [PalmPilot](https://kernelhive.fi/os/palmos) now has [a PC beside it](https://kernelhive.fi/os/palmpc), and one button copies your notes and appointments between them. [Olo](https://kernelhive.fi/os/olo) of *2026*, a desktop modelled on BeOS, is the newest system here.

Read [week 21 in full](docs/RELEASE-NOTES.md#week-21), and every earlier week, in the [full archive](docs/RELEASE-NOTES.md).

Every machine named here is live at [kernelhive.fi](https://kernelhive.fi/brief).
<!-- release-notes:end -->

## A reading tour

Five documents worth reading even if you never run any of this.

1. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — the whole system in one
   sitting, including the awkward truth that for a large part of the collection
   the thing being captured is not the machine you came to see, but a bare
   Linux screen with a period emulator filling it edge to edge.
2. [`docs/INPUT-LATENCY.md`](docs/INPUT-LATENCY.md) — where every millisecond
   between a key press and the pixel changing actually goes, stage by stage,
   measured rather than assumed, with what is left to win.
3. [`docs/lab/nt4-cirrus-vmstate-trace-fix.md`](docs/lab/nt4-cirrus-vmstate-trace-fix.md)
   — a detective story: Windows NT 4 cold-boots to a clean desktop but always
   restores a blue-lavender one, and the culprit is a struct being read at the
   wrong offset. The before-and-after screenshots are in
   [`docs/lab/nt4-cirrus-vmstate-proofs/`](docs/lab/nt4-cirrus-vmstate-proofs/).
4. [`docs/lab/RETRONET-BRIEF.md`](docs/lab/RETRONET-BRIEF.md) — the design for
   an internet that only goes backwards: what a 1997 browser needs, why every
   service is offline by construction, and what it costs to put a real machine
   on it without breaking it.
5. [`docs/guests/irix.md`](docs/guests/irix.md) — one machine, at length. An
   SGI Indy with no window, no virtual machine and no display at all, publishing
   frames into shared memory, and the long list of performance angles that were
   measured and closed — including the one closed in error and reopened.

If a word in any of these is unfamiliar,
[`docs/GLOSSARY.md`](docs/GLOSSARY.md) is the whole vocabulary on one page.

---

<details>
<summary><b>Status — a home lab, not a product</b></summary>

<br>

Personal home-lab project. Everything here is built against one specific
machine ("the lab box"), a single Proxmox host. The code is published for
reading, reuse and reference; reproducing the full gallery is real work, and
the docs describe that work rather than hiding it behind an installer.

The public museum is open to everyone at [kernelhive.fi](https://kernelhive.fi/brief),
with no account. Administration is behind a passkey sign-in.

</details>

<details>
<summary><b>Building the pieces</b></summary>

<br>

**SPA** (works on any machine with Node.js and npm):

```sh
cd spa
npm ci
npm run build     # a placeholder src/data/credentials.ts is created
                  # automatically from credentials.example.ts
npm run dev       # local dev server
```

**streamhost** (Linux; links the system libx264):

```sh
sudo apt-get install libx264-dev libopus-dev libclang-dev pkg-config cmake
cd streamhost
cargo build --release
cargo test
```

Everything else — station launchers, seed-image builders, `labctl` — assumes
the Proxmox lab host and its VM inventory. Follow the
[reproduction quickstart](docs/REPRODUCE-QUICKSTART.md) for the required
external inputs and the ordered full-box runbook chain.

</details>

<details>
<summary><b>Hardware and scope</b></summary>

<br>

This assumes a single Linux host (Proxmox VE in production) with enough CPU and
RAM to run the fleet plus a per-station encoder. The kernelhive.fi host
is a 6+ years old Supermicro server with no GPU. There is no cloud deployment path and no installer: the
[reproduction quickstart](docs/REPRODUCE-QUICKSTART.md) separates what builds on
any machine (the SPA, the `streamhost` daemon) from what only makes sense
against the Proxmox host and its VM inventory (station launchers, seed-image
builders, `labctl`).

</details>

<details>
<summary><b>Repository layout</b></summary>

<br>

| Path | What lives there |
| --- | --- |
| `streamhost/` | Rust streaming daemon (WebTransport + in-process libx264/Opus), per-station launchers, in-guest agents, crate docs in `streamhost/docs/` — **GPL-2.0-or-later** |
| `spa/` | The front-end: the 3D museum, the grid and the machine pages. Vite + React + TypeScript, WebCodecs decode |
| `tests/e2e-live/` | Playwright suite that drives the *live* lab box — not run in CI |
| `scripts/` | Ops tooling: `labctl` (unified box CLI), `build-guests/` (per-OS seed-image builders), `serve/` (HTTPS server for the SPA), `dev/` (build-and-deploy loop) — indexed in [`scripts/README.md`](scripts/README.md) |
| `registry/` | The station registry (source of truth for the roster) and per-station poster prose |
| `docs/` | `lab/` runbooks and hardware notes, `guests/` per-OS notes, `catalog/` media and software catalogs, `history/` retired status docs — indexed in [`docs/README.md`](docs/README.md) |
| `.github/workflows/` | CI: Rust fmt/clippy/test, SPA lint/build, shell + Python + workflow lint |

</details>

<details>
<summary><b>Addresses and hostnames in these docs are placeholders</b></summary>

<br>

Every IP, hostname and domain shown in this repository (`192.0.2.10`,
`labhost.lan`, `example.com`, and similar RFC 5737 / `.example` values) is a
stand-in for the operator's real lab box, substituted throughout before this
repo was published. The one deliberate exception is the gallery's own public
address, `kernelhive.fi`.

Placeholders are not wrong values to fix, and they will not resolve —
reproducing the stack means supplying your own via `registry/local.env` (see
`registry/local.env.example` and [`registry/README.md`](registry/README.md)) and
the other gitignored, operator-local files listed in `.gitignore`. A deployment
left on the placeholders builds but is unreachable. Please don't submit patches
that put real addresses, hostnames or credentials back into the repo.

</details>

<details>
<summary><b>Contributing</b></summary>

<br>

See [`CONTRIBUTING.md`](CONTRIBUTING.md): what can be built and verified
without lab hardware, the CI quality gate, and PR expectations.

</details>

<details>
<summary><b>License</b></summary>

<br>

The repository is MIT-licensed (see `LICENSE`), with three exceptions:

- `streamhost/` is **GPL-2.0-or-later** (see `streamhost/LICENSE`) because the
  daemon links the system libx264, which is GPL. The two trees are independent
  — nothing outside `streamhost/` links against it.
- The historical photographs under `spa/public/posters/*/gallery/` are
  third-party works reused under free licenses (public domain, CC0, CC BY,
  CC BY-SA) and remain their authors' property. Every image's author, license
  and source page is listed in [`docs/IMAGE-CREDITS.md`](docs/IMAGE-CREDITS.md);
  the licenses are enforced mechanically against the Wikimedia Commons API by
  `scripts/tools/fetch-poster-gallery.py` (re-check with
  `make poster-gallery-verify`). CC BY-SA images carry share-alike obligations
  on modified redistribution.
- The drive sounds in `spa/src/museum/drives/kits/` are cut from **third-party recordings** under CC0, CC BY,
  CC BY-SA and the GPL, and are not MIT. The maker, source and licence of each, and the texts of the GPL, are beside
  them: [`NOTICE.md`](spa/src/museum/drives/kits/NOTICE.md).
- The printer sounds in `spa/src/museum/printers/kits/` are **third-party recordings** too, under CC0, CC BY and
  CC BY-SA: [`NOTICE.md`](spa/src/museum/printers/kits/NOTICE.md).

</details>
