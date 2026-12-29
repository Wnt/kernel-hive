# freebsd411 guest — FreeBSD 4.11-RELEASE i386, KDE 3.3.2 desktop

Status: **integrated 2026-09-02/03** in a parallel wave
([`lab/FREEBSD411-WAVE.md`](../lab/FREEBSD411-WAVE.md)). The media is sourced,
hashed and staged; the install, X/KDE setup and golden bake are the golden
stream's to prove and record.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `freebsd411`
- Archetype: `beige-ibm-pc`
- Release: FreeBSD 4.11-RELEASE, i386, January 2005 — the last release of the
  4.x line. GENERIC kernel, ACPI disabled by the machine (`acpi=off`).
- Reserved slot / UDP port / VMID: `178` / `54178` / `178`
- Upstream: `http://ftp-archive.freebsd.org/pub/FreeBSD-Archive/old-releases/i386/ISO-IMAGES/4.11/`
  (plain http — the https certificate on this host does not match), file
  `4.11-RELEASE-i386-disc1-kde.iso`.
- License class: **free/open**, BSD license.
- Credentials: `root` / `kernelhive` (`credentialsRef: guest/freebsd411`).

### Media

| property | value |
|---|---|
| ISO | `4.11-RELEASE-i386-disc1-kde.iso` |
| Size | 663 328 768 bytes |
| Publisher MD5 | `84921fe6b6b4bfd3f7011788985d34e2` (`CHECKSUM.MD5`, same archive dir) |
| SHA-256 | `45a6094b377b041194d582c12daa8e6c1809872acb502e9c4a0f7c7cf19e7fd7` |
| Contents | base system + XFree86 4.4.0 + KDE 3.3.2 packages, all on the one disc (why `disc1-kde`, not `disc1-gnome` or a miniinst disc) |
| Staged at | `/data/assets-staging/freebsd411/`, `MANIFEST.sha256` |

## Install log

Boots to the Kernel Configuration Menu → Enter (skip) → sysinstall main menu,
proven on the framebuffer at ~15 s after Enter, 720×400 text.

**The install trap (measured this wave):** sysinstall reads the emulated IDE
CD-ROM at roughly 67–77 KB/s under KVM, because FreeBSD 4.x drives ATAPI with
16-bit PIO and every `outw` is a KVM exit. The loader tunable
`hw.ata.atapi_dma=1` did **not** help — the bottleneck is PIO exits, not DMA
availability. The fix was to run the INSTALL itself under `-accel tcg` (PIO is
roughly 20x faster under TCG than trapped through KVM), then boot the
installed disk under KVM and bake the golden under the shipped KVM launcher.
Per rule 6, the golden, the binary and the device set are one combination —
the accel used for the install run is not part of that triple, only the accel
the golden was baked and is served under (KVM) is.

## Device set

- QEMU: `/opt/qemu-beos/bin/qemu-system-x86_64`, machine
  `pc-i440fx-11.0,acpi=off`, KVM, `-cpu host`, 256 MB RAM, 1 vCPU,
  `-vga std` (XFree86 `vesa`), `-rtc base=localtime`, `-display dbus,p2p=on`.
- Storage: one SCSI `qcow2` (`disk.qcow2`) on an emulated LSI 53c895a (`sym`) — the only block device, and it carries the golden vmstate. Not IDE: the 4.11 `ata` driver gets no bus-master DMA on QEMU's PIIX3 and 16-bit PIO under KVM is one exit per word.
- NIC: `ne2k_pci` on SLIRP, with a host loopback forward
  `6078 → 10.0.2.15:6000` for the X pointer route (below).
- No audio device.
- **Exec channel:** `labctl exec freebsd411 "<cmd>"`, a root `/bin/sh` on
  `10.99.0.35:7788` (§Exec channel).

## The pointer is absolute, through the guest's X server

Same route as `netbsd14` and `amix`: no absolute input device and no
hardware cursor from XFree86, so the museum reaches into the guest's own X
server instead of a device.

- Motion: `x11warp` into the guest XFree86 4.4.0 server,
  `SH_X11WARP_DISPLAY=127.0.0.1:78` over the loopback SLIRP forward
  `6078 → 10.0.2.15:6000`. The golden carries `xhost +10.0.2.2` (never
  `xhost +`) so the daemon's connection is allowed; if `startx`/`xinit` ever
  adds `-nolisten tcp` it must be removed, since XFree86 4.3 listens on TCP by
  default and this route depends on that.
- Buttons and keys ride PS/2 over D-Bus (`moused` on `/dev/psm0` →
  `/dev/sysmouse`), not through the X connection.
- Key pacing: fleet floor 40 ms hold / 40 ms gap; not bisected below the
  floor for this station.

## Checkpoint

- `resetMode: loadvm`, snapshot `golden`, carried by `disk.qcow2` — the
  station's only block device.
- Session: console autologin as root into `startkde` (or `kdm` autologin);
  the KDE first-run wizard (kpersonalizer) and Kandalf tips suppressed; a
  root Konsole open; Kicker panel visible.
- Fixture: FreeBSD 4.11 KDE 3.3.2 desktop (XFree86 4.4.0, vesa, 1024×768,
  depth 16) — Kicker panel with the K menu, a root Konsole open, Konqueror,
  Kate, KCalc and kdegames a click away.

- Snapshot `golden` on `disk.qcow2`: **recaptured 2026-12-20 15:16:31** with `checkpoint-guard` (VM_SIZE 136 MiB, VM_CLOCK 0000:25:11.555; restore SSIM 1.0, byte-identical) to carry the hpm477 print queue — see [Printing to hpm477](#printing-to-hpm477). The seed image `/data/gallery-guests/FREEBSD411/freebsd411.qcow2` still holds the 2026-09-03 golden without the queue; it is used only when `disk.qcow2` is missing. The 2026-09-03 golden: VM_SIZE 118 MiB, VM_CLOCK 0000:06:02.670, baked 09:58:56 under the shipped KVM launcher on the **e1000** retronet device set; restore proven by framebuffer — after `-loadvm golden -S` + `cont`, a typed `ping -c 3 10.99.0.2` is answered 3/3 and the guest's own frames are captured leaving tap `freebsd411rn0` (`evidence/retronet-e1000-golden-restore-proof.png`). Two older goldens are kept beside the seed image: `freebsd411.rtl8139-rn.qcow2` (112 MiB, 0000:01:24.239, 09:12:43) and `freebsd411.pre-rn.qcow2` (113 MiB, 0003:07:42.509, 06:28:53).
- **Recaptured 2026-12-23** (`checkpoint-guard`): Lock Session is off
  (`[KDE Action Restrictions][$i] lock_screen=false` in root's `kdeglobals`; it asked
  for a password that no visitor has), and the Konsole sits lower, so the desktop
  icons are visible.
- Autologin route: `/etc/gettytab` `Al|Autologin:al=root:tc=Pc:`, `/etc/ttys` `ttyv0 "/usr/libexec/getty Al" cons25 on secure`, `/root/.login` runs `startx; logout` on ttyv0, `/root/.xinitrc` = `xset s off; xset -dpms; xhost +10.0.2.2; exec startkde`; `startx` patched to `listen_tcp=""` (4.4.0 ships `-nolisten tcp`). Cold boot to the desktop with no input: ~72 s.
- Quiet boot: `sendmail_enable="NONE"`, `blanktime="NO"`, `/etc/hosts` `10.0.2.15 freebsd411.local freebsd411`, static ed0 10.0.2.15/24; KDE: kpersonalizer FirstLogin=false, ktip RunOnStart=false, screensaver off, aRts off, Konsole in `~/.kde/Autostart`. Full file list: `docs/lab/FREEBSD411-WAVE.md` §Golden.

## Operating

For visitors: type into the open root Konsole — `uname -a`,
`ls /usr/local/bin | head`, `kcalc &`. The K menu holds Konqueror, Kate,
KCalc and the kdegames set. The pointer lands where you point (absolute).
Reset restores `disk.qcow2` to the golden checkpoint.

## Known limits

- No audio device declared.
- Shares the X + KDE bring-up tail with the `pcbsd` wave (FreeBSD 6.3, KDE
  3.5.8, display `:79`) — the two waves coordinate on whoever solves a piece
  first.

## Exec channel

`exec_kind: sh_tcp` ([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)).
`scripts/build-guests/freebsd411/enable-exec.sh` puts it into the live station and
leaves the picture as it was. It asks for root's password in `ROOT_PW`.

- An inetd with this one line, `/etc/inetd.khexec`, started from `/etc/rc.local`.
  `rc.conf` keeps `inetd_enable="NO"`, so nothing else comes up.
- The machine has no CD drive: QEMU adds an empty one only when no disk is a
  `scsi-hd`. The script types its two files on the second text console
  (Ctrl-Alt-F2, echo off, some three minutes); the desktop is on the ninth.

## Retronet

`freebsd411` joined the retronet on **2026-09-03** through a **second, bridged
NIC** — `e1000` on tap `freebsd411rn0` on `vmbr-rn`, guest `em0`, DHCP-reserved
**10.99.0.35**, DNS `10.99.0.2`, no default gateway. The station's original slirp
`ne2k_pci` is unchanged and now carries **only** the x11warp pointer forward
(`6078 → 10.0.2.15:6000`), because OSCAR cannot traverse slirp and the NE2000's
16-bit PIO is as slow under KVM as the IDE path this station already avoids.

- **Web plane — proven.** Konqueror 3.3.2 renders `http://search.retronet/` with
  no proxy configured: DHCP hands it the gateway as its resolver, every name
  resolves to `10.99.0.2`, and the gateway's `:80` origin serves the museum
  corpus by `Host`. Frame:
  `/data/vms/streamhost/stations/freebsd411/evidence/retronet-konqueror-search-retronet-20260903.png`.
- **Addressing — proven.** A cold boot of the new launcher set plus
  `ifconfig_em0="DHCP"` in `/etc/rc.conf` takes the **reserved** address:
  `ifconfig em0` → `inet 10.99.0.35 netmask 0xffffff00`. The reservation is keyed
  on the MAC, which the device change did not touch.
- **The NIC is an `e1000`, not an `rtl8139`, and that is load-bearing.** 4.11's
  `rl(4)` never transmits again after a vmstate restore — see the trap section in
  [`STATION-freebsd411.md`](../lab/retronet/STATION-freebsd411.md). `em(4)`
  survives the restore, so the retronet plane only works from a golden on this
  device set.
- **ICQ plane — wired, not signed in.** Kopete 0.9.1 is installed
  (`kdenetwork-3.3.2` from the FreeBSD 4.11 package archive — it is **not** on the
  `disc1-kde` ISO), the gateway account UIN **17800** exists and is open, and its
  server-side SSI roster already carries **HiveBot**. The client's Add-Account
  wizard is filled but not finished, so no login has reached the gateway and the
  roster row stays `onboarded: false`. `~/.kde/share/config/kopeterc` carries the
  account group and `~/.kde/Autostart/kopete.desktop` starts it with the session;
  what is missing is the password, which KWallet must be walked through once.
- **Konqueror launcher.** `~/Desktop/Retronet Web.desktop` opens
  `http://search.retronet/`, and `konquerorrc` sets it as the home page. The icon
  **is** on the desktop and renders (`Web (search.retr…)`, Konqueror icon) — it
  had never appeared in a frame only because the autostarted Konsole covers the
  top-left column where KDE lays desktop icons out; Ctrl+Alt+D (Show Desktop)
  reveals Trash, Home and it. Not yet proven by opening it from the icon.
- The slirp pointer NIC now carries `restrict=on` so it hands the guest no route
  at all; the bridged NIC is the guest's only network.
- Containment is the fleet pattern: `streamhost/stations/freebsd411/rn-tapnet.sh`
  creates the persistent tap and the fail-closed `FREEBSD411RN-IN` chain (scoped
  to both the guest IP and its MAC) on every launcher start.

The new NIC is a **new device set**, so the golden was re-baked by a cold boot on
the new launcher (VM_SIZE 118 MiB, VM_CLOCK 0000:06:02.670, 2026-09-03 09:58:56
UTC) and restore-proven; the rtl8139-era and pre-retronet goldens are kept beside
it as `freebsd411.rtl8139-rn.qcow2` and `freebsd411.pre-rn.qcow2`. Full detail, and the list of what is
still open: [`docs/lab/retronet/STATION-freebsd411.md`](../lab/retronet/STATION-freebsd411.md).

## Printing to hpm477

**Proven 2026-12-20.** `freebsd411` prints to `hpm477`, the emulated HP Color
LaserJet Pro MFP M477fdw at **10.99.0.50** on the retronet. It uses the base
system's BSD `lpd` and a remote queue (LPD, TCP 515), with no CUPS and no
driver. KDE's print dialog (kdeprint, "LPD" print system) reads
`/etc/printcap`, so **Kate's Ctrl+P** lists the queue as `hpm477` and sends
Qt-generated PostScript. `lpr` at the shell prints PostScript or plain text.

**Recipe.** The commands below are typed into the root Konsole and run in `sh`,
not root's `csh`, because csh history-expands `!`. Each line ends in ` # `, so a
stray key from the input plane is harmless. Use `qmp-type.py --gap 0.25 --raw`
on a live station, and verify every file before you recapture:

    mkdir -p /var/spool/output/hpm477 && chown daemon:daemon /var/spool/output/hpm477 && chmod 770 /var/spool/output/hpm477
    echo 'hpm477|lp|HP Color LaserJet Pro MFP M477fdw:rm=10.99.0.50:rp=raw:sd=/var/spool/output/hpm477:lf=/var/log/lpd-errs:sh:mx#0:if=/usr/local/libexec/hpm477-if:' >> /etc/printcap
    echo 'lpd_enable="YES"' >> /etc/rc.conf; touch /var/log/lpd-errs; /usr/sbin/lpd

`/usr/local/libexec/hpm477-if` (mode 755, md5 `b2be1b8fb75046ebd8512384878a8b1d`).
Write it with one `echo '…' >> file` per line, never with `printf`:

    #!/bin/sh
    # lpd input filter for hpm477: PostScript and PCL pass through; plain text gets PCL ESC&k2G (LF = CR+LF)
    t=/tmp/hpm477-if.$$; cat > $t
    case "$(dd if=$t bs=2 count=1 2>/dev/null)" in %!*|"$(printf "\033")"*) ;; *) printf "\033&k2G" ;; esac
    cat $t; rm -f $t; exit 0

- **Why the filter.** Without it, `lpr /etc/motd` reaches the printer as
  LF-only text, and the page staircases: each line starts where the previous
  one ended, so the page holds one and a half lines. Measured on a clone.
  4.11's `lpd` runs `if=` on a remote (`rm=`) queue too. The filter prefixes
  plain text with PCL `ESC&k2G`, which makes the printer treat each LF as
  CR+LF. Jobs that start with `%!` (PostScript) or ESC (PCL/PJL) pass
  through untouched.
- `hpm477` is the queue's first name, so KDE shows it; `lp` is an alias, so
  a bare `lpr` uses the same queue.
- `/root/hpm477-test.ps` is a three-line PostScript page for visitors:
  `lpr hpm477-test.ps`.
- KDE's print dialog shows the queue as **"Idle (rejecting jobs)"**. That is
  kdeprint's LPD module misreading the remote queue's status. `lpc status
  hpm477` says queuing and printing are enabled, and Print works.
- `lpd` retries a refused connection on its own. A busy printer, which the
  whole retronet shares, only delays the job.

**Proof (2026-12-20).** The recipe was worked out on a clone first. The clone
had the same device set as the live station, and its e1000 was on a slirp net
shaped like the retronet: `guestfwd` sent 10.99.0.50:515 to the real printer
through a `socat` sniffer. In the capture the job was a well-formed RFC 1179
stream, and the printer acknowledged every subcommand with `\0`. On the live
station, these jobs printed, and their pages are in hpm477's bin with the right
content:

- `lpr hpm477-test.ps` (PostScript)
- `lpr /etc/motd` (text, CRLF-corrected)
- Kate → Ctrl+P → Print: a 143 KB Qt PostScript job, the page with Kate's
  header and footer

`checkpoint-guard recapture freebsd411` then captured the scene. After
`labctl reset`, `lpc status hpm477` shows the queue enabled with lpd running,
and a fresh `lpr` printed.

**Open (printer side).** In one live run of two jobs queued back to back
(PostScript, then text) in a single LPD connection, the text page ended with
an extra line: the job's own control-file subcommand, `\00277 cfA001freebsd411`.
A tcpdump of a repeat of the same pair shows a correct stream, and that page
came out clean. A labhost probe that sent two jobs in one connection was also
clean. So this is an intermittent fault in hpm477's LPD, not in the guest.

## Fax

(408) 555-0141 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`cuaa0`). efax-gtk as a Linux program: Fax on the desktop. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`.
