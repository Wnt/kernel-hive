# netbsd14 guest — NetBSD 1.4.1 i386, XFree86 3.3 desktop

Status: **integrated 2026-09-02** in a parallel wave
([`lab/NETBSD14-WAVE.md`](../lab/NETBSD14-WAVE.md)). The media is sourced,
hashed and staged; the install and golden bake are the golden stream's to
prove and record below.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `netbsd14`
- Archetype: `beige-ibm-pc`
- Release: NetBSD 1.4.1 i386, released 1999-08-26 — custom `KHMIN` kernel
  (GENERIC minus the ISA devices the emulated PC lacks; GENERIC hangs in
  autoconf after `lpt0` on QEMU and 1.4.1 has no userconf), wscons console
  (`wsdisplay0 at vga1`), XFree86 3.3.3.1 (`XF86_SVGA` on the Cirrus GD5446,
  1024x768, depth 8, `Option "no_bitblt"` **and `Option "noaccel"`** — see
  §Known limits).
- Reserved slot / UDP port / VMID: `176` / `54176` / `176`
- Upstream: `archive.netbsd.org/pub/NetBSD-archive/NetBSD-1.4.1/i386/` —
  `installation/floppy/boot.fs` (1 474 560 B) + 13 binary sets under
  `binary/sets/` (`base comp etc games kern man misc text xbase xcomp
  xcontrib xfont xserver`, 62 106 331 B total), all MD5-verified against the
  archive.
- License class: **free/open**, BSD-family license.
- No login prompt on the ready scene; no credentials to carry.

### Media

| property | value |
|---|---|
| Boot floppy | `boot.fs`, 1 474 560 B |
| Binary sets | 13 sets, 62 106 331 B total, MD5-verified against the archive |
| Install CD | `sets.iso`, composed with `genisoimage -R -J`, tree
  `i386/binary/sets/`, attached as the IDE CD-ROM (device `cd0`, sysinst
  dir `/i386/binary/sets`) |
| Staged at | `/data/assets-staging/netbsd14/`, `MANIFEST.sha256` |

## Install log

Installed via `sysinst` from the `boot.fs` floppy, sets supplied on `cd0`
from `sets.iso`. Measured on the smoke boot (framebuffer, 720x400 text):
kernel probes `wd0` (IDE), `cd0`, `ne2` (RTL8029), `pc0` (pccons), `com0`,
`fdc0`; sysinst main menu appears ~25 s after power-on. The INSTALL kernel is
pccons; the installed kernels are wscons. The PS/2 mouse is `opms0 at pckbc0`
(`/dev/pms0`, XFree86 protocol `PS/2`) — the serial-mouse fallback was never
needed. After sysinst the kernel and the X setup are applied from the INSTALL
floppy's ramdisk shell (mount `wd0a` AND `wd0e`, chroot, `build-kernel.sh
KHMIN`, `apply-x.sh` — [`../../scripts/build-guests/tiles/netbsd14/README.md`](../../scripts/build-guests/tiles/netbsd14/README.md)).
Under `KHMIN` the PCI NE2000 is `ne0`, not GENERIC's `ne2`, so both
`/etc/ifconfig.ne0` and `/etc/ifconfig.ne2` are written; `/etc/nsswitch.conf`
is `hosts: files` and `/etc/resolv.conf` names SLIRP's `10.0.2.3`, because the
X server resolves every TCP client and a resolver timeout stalls the handshake.

Guest network is static: `10.0.2.15/24` on the SLIRP NIC, and `/etc/hosts` names
`10.0.2.2 slirphost`. Since the retronet join (below) that interface has **no**
gateway and no resolver of its own — see §Retronet.

Session start: `/etc/rc.local` runs `/etc/kh-xsession` under `xinit` —
`xhost +10.0.2.2`, an xterm over the origin, xclock, xcalc, and a window
manager — **twm** (the 1.4.1 X sets ship no ctwm).

## Device set

- QEMU: `/opt/qemu-beos/bin/qemu-system-x86_64`, machine
  `pc-i440fx-11.0,acpi=off`, KVM, `-cpu host`, 128 MB RAM, 1 vCPU,
  `-vga cirrus`.
- Storage: one IDE `qcow2` (`disk.qcow2`) — the only block device, and it
  carries the golden vmstate.
- NICs: **two** `ne2k_pci`. `ne0` on SLIRP with `restrict=on` and a host loopback
  forward `6076 → 10.0.2.15:6000` for the X pointer route (below); `ne1` on the
  retronet tap `netbsd14rn0` (see §Retronet).
- No audio device.
- **Exec channel:** `labctl exec netbsd14 "<cmd>"`, a root `/bin/sh` on
  `10.99.0.32:7788` (§Exec channel).

## The pointer is absolute, through the guest's X server

Like `sunos414`, this guest has no absolute input device and XFree86 draws
no hardware cursor, so the museum reaches into the guest's own X server
instead of a device:

- **Actuator**: `XWarpPointer` moves the pointer to an absolute root
  coordinate; XFree86 repaints immediately.
- **Sensor**: `XQueryPointer` reads back the guest's own idea of where the
  pointer is — a measurement, not an assertion, which is what earns
  `absolute: true`.

`SH_INPUT_BACKEND=x11warp`, `SH_X11WARP_DISPLAY=127.0.0.1:76`, reaching the
guest's X server over the loopback forward `127.0.0.1:6076 →
10.0.2.15:6000`. Buttons and keys ride the daemon's normal D-Bus PS/2 path;
only pointer motion takes the X route. The golden carries the `xhost +
10.0.2.2` grant baked into `kh-xsession`, and the launcher runs an X
handshake CHECK on start (`x11warp-bootstrap.log`: `ok`, or `STALE GOLDEN`
if the grant or the display is gone — recapture with `checkpoint-guard
recapture netbsd14`, see below).

## Printing to hpm477

NetBSD prints to the museum's HP Color LaserJet M477 (`hpm477`, `10.99.0.50`)
since 2026-12-24, with its own `lpr` and `lpd` (`lpd=YES` in `/etc/rc.conf`).

- `/etc/printcap` has one queue, `lp` (also `hpm477`), with the device
  `/dev/null` and the input filter `/usr/local/bin/hpsend`. The filter sends the
  job to the printer's raw port 9100, so no LPD banner sheet follows the page.
- `hpsend` is `scripts/build-guests/common/hpsend.c`, compiled in the guest.
  PostScript and PCL go through unchanged; plain text gets a carriage return at
  each line feed and a form feed at the end.
- `/usr/local/lib/lynx.cfg` ends with
  `PRINTER:HP Color LaserJet M477:lpr %s:FALSE`, so Lynx lists the printer.

**From the desktop:** with the pointer over Lynx, press Tab to leave the search
field, then `p`; move down to **HP Color LaserJet M477** and press Return. The
page lay in the bin 12 s later. From the xterm, `lpr <file>`.

A typed filter must go through `sh`: root's shell is `csh`, which expands `!`.

## Checkpoint

`golden` in `disk.qcow2` (the only block device), last changed **2026-12-29** (getty stopped, §Known limits); recaptured 2026-12-23 after a
clean cold boot with the pointer repair (below); the device set is that of
**2026-09-03 08:55:46**, on the retronet device set under `/opt/qemu-beos`: VM_SIZE 41.8 MiB,
VM_CLOCK 0000:00:58.659. (The pre-retronet golden was 38.6 MiB / `0000:01:01.205`
at 02:54:27; a second PCI NIC changes the device set, so it had to be **cold**
re-baked, never migrated — rule 6.) Cold boot to the settled scene: 41.6 s.
Restore proven the same minute: `loadvm golden -S` + `cont` shows the scene 5.9 s
after the launcher starts and the X connection-setup handshake on
`127.0.0.1:6076` answers `1` in 1.0 s (`x11warp-bootstrap.log`: `x11warp ok:
the golden carries the X access state`).
The ready scene: SteelBlue root, xterm `NetBSD 1.4.1` 80x28 at the origin with
a root prompt, Calculator at (640,80), xclock top-right, the `ICQ - mICQ` window
80x20 at (0,430) signed in as UIN 17600 with `HiveBot (online)` on its contact
list, the `Web Browser - Lynx` window 80x20 at (510,430) on
`http://search.retronet/`, and the X cursor parked at
(300,300), inside the xterm: twm gives the keyboard to the window under the
pointer, so the demo button types into the xterm before the visitor has moved.

## Operating

- Run commands with `labctl exec netbsd14 "<cmd>"`; `labctl key`, `type` and
  `shot` are for what must happen on the screen.
- Reset: `loadvm golden` (via the station launcher, not hand-rolled QMP).
- Recapture the golden only through
  `ssh lab 'checkpoint-guard recapture netbsd14'` — never hand-roll a
  `savevm` (see [`../lab/checkpoint-guard.md`](../lab/checkpoint-guard.md)).
  Any launcher or `kh-xsession` change (window manager, `xhost` grant,
  geometry) needs a recapture before it reaches the ready scene.

## Retronet

Since **2026-09-03** this guest is on both retronet planes. The as-built record,
including the mICQ/Lynx builds and the traps, is
[`../lab/retronet/STATION-netbsd14.md`](../lab/retronet/STATION-netbsd14.md);
the short version:

- **Link.** A **second** `ne2k_pci` whose backend is the tap `netbsd14rn0` on
  `vmbr-rn`, MAC `RN_NETBSD14_MAC` in gitignored `registry/local.env` (committed placeholder `02:00:00:00:00:20`), created and guarded by
  `streamhost/stations/netbsd14/rn-tapnet.sh up` from the launcher
  (chain `NETBSD14RN-IN`). The guest is **`ne1`, static `10.99.0.32/24`, no
  default route on that link's own config**; `/etc/mygate` is `10.99.0.2`, so the
  retronet gateway is the guest's only default route. The **first** NIC stays
  SLIRP and stays the only x11warp channel — `SH_X11WARP_DISPLAY` is unchanged at
  `127.0.0.1:76` — but the launcher now runs that netdev with **`restrict=on`**,
  so it carries the host-initiated forward and nothing else: no `10.0.2.2`
  gateway, no `10.0.2.3` resolver, no path into the host stack.
- **Resolver.** `/etc/resolv.conf` names `10.99.0.2` and `/etc/nsswitch.conf` is
  `hosts: files dns`. `files` stays first for the reason it always did: X
  reverse-resolves every TCP client and the SLIRP peer must answer from
  `/etc/hosts`.
- **Web.** **Lynx 2.8.2rel.1**, built on the guest, in an xterm titled
  `Web Browser - Lynx` on `http://search.retronet/`. It sends `Host:`, so it uses
  the gateway's `:80` origin door and needs **no proxy**.
- **ICQ.** **mICQ 0.4.12** (OSCAR v8), built on the guest, in an xterm titled
  `ICQ - mICQ`, signed in unattended as UIN **17600** with **HiveBot** on the
  contact list. Config `/root/.micq/micqrc`; the session must export `HOME=/root`
  or mICQ runs its setup wizard instead.
- **Reconnect.** mICQ reconnects unattended: after a restore whose OSCAR session
  the gateway had already reaped, it prints `Scheduling v8 reconnect in 10
  seconds` and is signed on again ~45 s after `cont`. No watchdog needed.
- **Replay.** `scripts/build-guests/tiles/netbsd14/build-im.sh`,
  `build-browser.sh`, `apply-rn.sh`, `micqrc.tmpl`, `kh-xsession`.

## Known limits

- **Custom kernel.** `/netbsd` is `KHMIN`; a GENERIC kernel on this disk hangs
  after `lpt0`. The ruled-out causes and the race that found the route are in
  [`../lab/NETBSD14-WAVE.md`](../lab/NETBSD14-WAVE.md).
- **FIXED 2026-12-23: the buttons.** NetBSD's `opms` driver hands out five-byte
  bus-mouse records; `XF86Config` read them as `"PS/2"`. A press moved the
  pointer 237 px to the left and rarely reached the window under it. The
  protocol is now `"BusMouse"`: xcalc's keys, twm's root menu, iconify and text
  selection were each seen to work on the framebuffer.
- **FIXED 2026-12-23: `xcalc &` froze the desktop.** twm asked for a click to
  place the window and held the X server grabbed meanwhile; the daemon's
  `XQueryPointer` never answered, so the click was never sent. `/root/.twmrc` is
  now `system.twmrc` with `RandomPlacement` and `NoGrabServer` in front
  (`apply-x.sh`).
- **FIXED 2026-12-23: the mode-switch pan.** `Modes` lists `"1024x768"` only, so
  Ctrl+Alt+KP_Plus has nothing to switch to.
- **FIXED 2026-12-29: no window could be dragged.** Two causes. (1) twm grabs the X server
  for a move by outline and for a resize, whatever `NoGrabServer` says (that covers opaque
  moves only), so the warps waited for the release. While a button is down the motion is
  now relative (`SH_X11WARP_GRAB=relative`), exactly 1:1 at acceleration 1/1. (2) With
  Shift down twm answers no click on a title bar, and Command + Shift + 5 on a Mac left
  Shift down in the guest. The page now lets go of a modifier that a later event says is
  up (`spa/src/three/heldKeys.ts`). (3) Shift stuck in the guest because its release was lost (next item).
  The daemon also reads the modifiers at every press and first releases those that no
  visitor holds (`x11_mods.rs`).
- **FIXED 2026-12-29: keys vanished and the whole picture jumped.** `/etc/ttys` had a getty on
  `ttyE0`, the terminal that X reads the keyboard from. getty and then login took 1 to 5 % of the
  scancodes, a lost release left Shift down. When that login ended, init started a new getty: the picture jumped
  sideways and 29 rows up, and the keyboard was dead until the reset. `ttyE0` is now `off`
  (`apply-x.sh`). In the checkpoint the getty of the running session is stopped with
  `kill -STOP`; never end it or send init a HUP, because init then revokes the terminal under X. Measured on a clone:
  0 of 356 letters and 0 of 184 Shifts lost.
- **A checkpoint made in a clone needs the museum's network backends.** With SLIRP on the second
  card too, the vmstate has a second `slirp` section, and QEMU with the tap refuses it. Use
  `-netdev hubport` for that card in the clone.
- **Key pacing is 60/60, not the 40/40 floor** — at 40/40 the guest dropped 3 of
  37 typed characters; demoProgram.perCharMs is 120 to match.
- **FIXED 2026-09-03 — XFree86 repainted a scroll wrong.** Any window that
  scrolled came back with a stale column artifact over every character cell
  (`xrefresh` repaired it, so it was a repaint bug, not content), reproduced in a
  plain `xterm` with `ls -l /usr/bin`. `Option "no_bitblt"` alone leaves the
  driver's accelerated CopyArea path in play and that is the broken one; adding
  **`Option "noaccel"`** makes a 600-line scroll pixel-clean. It only surfaced
  now because the retronet mICQ window is the first thing on this station that
  scrolls.
- **Never type a multi-line config into this guest.** `qmp-type.py` consumes
  backslash escapes, so a typed heredoc or `printf 'a\nb' >file` writes one
  broken line. Config files ride the transfer CD and are `cp`ed by
  `apply-rn.sh`. Editing a config in place with a typed `sed` is worse: a
  truncated `XF86Config` stopped X from starting at all, leaving only the wscons
  console (which eats the first characters after every prompt change — type
  Enter, the line, then Enter).
- **Typing a shifted character latches shift.** `qmp-type.py` sending `|` or `:`
  into this guest leaves shift held, so the rest of the line arrives uppercase and
  digits arrive as symbols. A bare `--keys shift` clears it; the reliable method is
  to type lowercase only and keep real commands in a file on a transfer CD.

## Exec channel

`exec_kind: sh_tcp` ([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)).
`scripts/build-guests/netbsd14/enable-exec.sh` puts it into the live station from a
transfer CD, through the root xterm, and leaves the picture as it was.

- An inetd of its own, `/usr/sbin/inetd /etc/inetd.khexec`, started from
  `/etc/rc.local`. The guest's own inetd is not used: it runs with `-l`, and
  `syslog.conf` sends `*.notice` to every terminal of root, so each call would write
  a line into the visitor's xterm. A HUP to it makes `portmap` write twenty.
- The service line says `nowait.400`: this inetd allows 40 starts a minute without it.
- `/var/run/inetd.pid` names the second inetd, which overwrites it.

## Fax

(408) 555-0114 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`tty00`). efax-gtk as a Linux program: hold the left button on the desktop, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`. `efax` is
built on the machine: it sets a signal that NetBSD's Linux emulation refuses.

root's crontab has no daily and weekly job any more: the checkpoint's clock came to 03:15 some 25
minutes after a reset, and the job's messages went over every window.
