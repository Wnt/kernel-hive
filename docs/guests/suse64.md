# suse64 guest — SuSE Linux 6.4, KDE 1.1.2 on kernel 2.2

Status: **integrated 2026-09-02** in a parallel wave
([`lab/SUSE64-WAVE.md`](../lab/SUSE64-WAVE.md)). Media is sourced and hashed;
the disk is built by `scripts/build-guests/tiles/suse64.sh`; the golden and its
bake are the golden stream's to prove and record below.

## What it is

SuSE Linux 6.4 (March 2000) is the last of SuSE's 6.x line, the German-language
Slackware-derived distribution sold as a six-CD retail box with a 444-page
manual. It carries kernel 2.2.14, XFree86 3.3.6 (with 4.0 supplied alongside),
KDE 1.1.2 as the default desktop, GNOME 1.0.x, StarOffice 5.1 and Netscape
Communicator 4.7, installed and administered through SuSE's own **YaST** — text
mode (YaST1) plus, new in this generation, a graphical front end (YaST2) that
runs the first install.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `suse64`
- Display name: **SuSE Linux 6.4**
- Reserved slot / UDP port / VMID label: `180` / `54180` / `180`
- Archetype: `beige-tower-crt`; era year **2000** (`museum.era_year`), lineage
  `SuSE Linux (Slackware-derived, Nuremberg 1992) → SUSE Linux → openSUSE /
  SUSE Linux Enterprise`
- Arch: i386
- Media: archive.org item `suse-linux-6.4`, `suse-linux-6.4-cd1.iso` —
  663 029 760 bytes, sha256
  `5a835e4bba03485f17f31d6b8204881a77c1206571b27e8300c889e8bf721a33`; staged at
  `/data/assets-staging/suse64/` (labhost path) with `MANIFEST.sha256`. Only
  CD1 is used — the install and the default "Default" package set both fit on
  it.
- Credentials: user `gallery`/`gallery`, root password `gallery`
  (`credentialsRef: guest/suse64` — values live in the credential store, never
  in this repo).

## Build and device set

- Builder: `scripts/build-guests/tiles/suse64.sh` (`build.rows` key `suse64`,
  class `heavy`, `~20-30m`, `automation: vision`)
- Canonical output: `suse64.qcow2` (CD1 YaST2 install + KDE 1.1.2 golden),
  staged to `/data/gallery-guests/SUSE64/suse64.qcow2`; the launcher copies it
  to the station dir on first start
- Runtime path: `/data/vms/streamhost/stations/suse64/disk.qcow2` — the ONLY
  block device
- QEMU: `/opt/qemu-beos/bin/qemu-system-x86_64` (QEMU 11.0.2, the same build
  the `beos`/`pcgeos` stations run), `pc-i440fx-11.0,acpi=off`, KVM (the install ran under TCG, see "The wall" in the wave doc; the kernel boots with `noapic`), `-cpu
  host`, 256 MB RAM, 1 vCPU, `-vga cirrus`, one IDE qcow2 (4 GiB), `ne2k_pci`
  on SLIRP with a loopback X forward `127.0.0.1:6080 -> 10.0.2.15:6000`
  carrying the pointer's X connection, no audio device
- Pointer: **absolute**, `x11warp` — motion goes through the guest's own X
  server over that loopback forward (`SH_INPUT_BACKEND=x11warp`,
  `SH_X11WARP_DISPLAY=127.0.0.1:80`); buttons and keys ride PS/2. Single
  injector: nothing else may move this pointer.
- Reset: `loadvm golden`

## Install, measured on the golden stream

CD1 boots straight into the graphical **YaST2** installer at 640x480 under
KVM; the 2.2.14 install kernel sees `hda` (QEMU HARDDISK, 4096 MB), `hdc`
(ATAPI CD) and `fd0`. YaST2 is keyboard-driven throughout — Alt-N for Next,
Alt-Y for Yes/install — the relative mouse does nothing useful inside it.
Auto partitioning of the whole 4 GiB `hda` gives `hda1` `/boot` ext2, `hda2`
swap, `hda3` `/` ext2. The **"Default"** package selection (655 MB, includes
X11 and KDE — "Minimal" excludes X) is what this station installs. LILO is
written to the MBR.

**Trap:** `mke2fs` of the 4 GiB ext2 root took ~17 minutes, because the 2.2
kernel drives the IDE disk in 512-byte PIO writes on a single vCPU under this
device set. A rebuild should create the disk smaller — 1.5–2 GiB — to avoid
paying that cost again.

## Golden, input, and rollback

- Reset mode: `loadvm golden`, snapshot tag `golden`
- Fixture: a KDE 1.1.2 desktop at 1024x768x16 (XFree86 3.3.6 SVGA on Cirrus),
  reached by console autologin into `startx`, with `kpanel` and a `konsole`
  open — see the Checkpoint section below for the bake that produces it
- Pointer/keyboard proof on the rig: the X11 handshake on the loopback forward
  (127.0.0.1:6080) answers `0x01` before `savevm` and after `loadvm`; a QMP
  `--mouse 50 30` moved the cursor (515,390)→(615,450); typing `ls -l /etc` into
  the konsole filled it and `loadvm golden` rewound it. Click/drag/wheel through
  the station daemon: verified at station-up (the operator eyeballs the tile).
- Cold-boot zero-input state: the KDE desktop with one konsole, 80 s after
  power-on with no keystroke (`kde-final.png` in the rig dir); no clip recorded.
- Credentials reference only (never values): `guest/suse64`
- Rollback plan: `git revert` the landing commit and drop the `suse64` row
  from the registry; the golden disk and its staged copy under
  `/data/gallery-guests/SUSE64/` are the only host-side artifacts, and neither
  is shared with another station

## Checkpoint

Measured on the rig (framebuffer): kernel `Linux 2.2.14 #1 Fri Mar 17 2000 i686` — the
UP `k_deflt`, installed by hand over YaST2's `k_smp` (which loses every IDE and keyboard
interrupt on `pc-i440fx-11.0,acpi=off`); `append = "noapic"` kept in lilo.conf, harmless.
`hdparm -d1 /dev/hda` in `/sbin/init.d/boot.local` → `using_dma = 1 (on)`, `hdparm -t`
58.72 MB/s under KVM. XFree86 3.3.6 `XF86_SVGA`, `Chipset "clgd5446"`, `Option
"no_bitblt"`, 1024x768 at depth 16, PS/2 pointer on `/dev/psaux`. Autologin: inittab
`1:123:respawn:/sbin/autologin` where `/sbin/autologin` is `exec </dev/tty1 >/dev/tty1
2>&1; exec /bin/login -f root`, and `/root/.bash_profile` ends with `[ "$(tty)" =
/dev/tty1 ] && exec startx`; xdm's rc3.d links removed. Network: eth0 `ne2k-pci`
10.0.2.15/24, gw 10.0.2.2, dns 10.0.2.3 (rc.config). YaST2 stage 2 skipped (trigger
`/var/lib/YaST2/runme_at_boot` deleted); KDE 1.1.2 installed from the composed `kde.iso`.


The install (YaST2, package set, disk layout, LILO, `mke2fs` timing) above is
proven on the golden stream's smoke boot. The desktop configuration below is
the plan the golden bake follows; it becomes fact once that bake completes and
the coordinator fills in the placeholder line.

`/etc/XF86Config` runs the XFree86 3.3.6 SVGA server on the Cirrus card at
1024x768x16, with the mouse on PS/2 (`/dev/psaux`). `tty1` autologs in as root
(`mingetty --autologin root`) and `.bash_profile` runs `exec startx`.
`.xinitrc` is:

```
xset s off -dpms
xhost +10.0.2.2
konsole &
exec startkde
```

`xhost +10.0.2.2` is what lets the x11warp pointer reach the guest's X server
from the host side of the loopback forward on every restore.

Golden (KDE): `savevm golden` 79.6 MiB, VM_CLOCK 0:01:21, baked 2026-09-03 06:57 under KVM with `/opt/qemu-beos`; staged image 186 MiB on disk (virtual 1.5 GiB). KDE 1.1.2 = kbase-1.1.2-87 + klibs-1.1.2-76 (+ ksupp, kicons, kutils, qtlib-1.45) from `kde.iso`; kbase installed `--nodeps` (it requires SuSE's `susewm` menu generator, absent — KDE runs without it). `~/.xinitrc`: `xset s off -dpms; xhost +10.0.2.2; export KDEDIR=/opt/kde; PATH=/opt/kde/bin:$PATH; konsole -geometry 100x30+40+40 &; exec startkde`. Desktop up 80 s after power-on with no keystroke; the loadvm proof rewinds a dirtied konsole to the clean desktop.

## Host-native capture path

**Tier 1**, direct-QEMU, KVM-accelerated with `noapic` (the install itself ran under TCG: the 2.2 IDE PIO wall makes a KVM install 20x slower). The guest's VGA framebuffer is
captured straight off QEMU's dbus display and input goes straight in through
QMP plus the x11warp loopback — no kiosk, bridge or second VM in the path.

## Printing to hpm477

SuSE prints to the museum's HP Color LaserJet M477 (`hpm477`, `10.99.0.50`)
since 2026-12-24. `lpr` is installed and `lpd` starts at boot.

- `/etc/printcap` has one queue, `lp` (also `hpm477`), with the device
  `/dev/null` and the input filter `/usr/local/bin/hpsend`. The filter sends the
  job to the printer's raw port 9100, so no LPD banner sheet follows the page.
- `hpsend` is `scripts/build-guests/common/hpsend.pl`. PostScript and PCL go
  through unchanged; plain text gets a carriage return at each line feed and a
  form feed at the end.
- The spool directory `/var/spool/lpd/hpm477` is `root.lp`, mode 775, and holds
  an empty `lock` file.

**From the desktop:** raise Netscape from the taskbar, press Alt-P and click
**Print**. The command `lpr` and **Color** are already chosen. From the konsole,
`lpr <file>` prints text or PostScript.

**Typing into this guest:** wait until GtkICQ has signed in after a restore (about
10 s), then click in the konsole. The new ICQ window takes the focus, and what
was being typed goes to it.

## Exec channel

`exec_kind: sh_tcp` on `10.99.0.37:7788`
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)). `/sbin/init.d/boot.local`
starts `/usr/sbin/inetd /etc/kh-exec.conf`, a file with our line only, separate from
the distribution's inetd.

[`enable-exec.sh`](../../scripts/build-guests/suse64/enable-exec.sh) installs it in the
live station: it types one line at text console 2 with the echo and the history off,
logs out, goes back to the desktop and does the rest through the channel. It does not
use the konsole on the desktop.

Rehearsed on a copy, 2026-12-29 (QEMU 11.2, TCG): output, exit codes, stderr,
quoting, a background child, empty stdin, 1,000 characters in, 20 KB out, 60 calls
in 2 s, a wrong token refused, console 2 back at a clean login prompt, the desktop
unchanged, and an answer 23 s after a cold power-on.

## Known gaps / next

- **Not yet measured:** key pacing (fleet floor 40/40 shipped), audio (none
  declared), the kcontrol screensaver page (KDE 1's `kssrc` is empty = no saver,
  and `xset s off -dpms` runs in `.xinitrc`).
- **Network beyond the X forward not evaluated.** `ne2k_pci` is present on
  SLIRP for the pointer's loopback X connection; joining retronet is a
  follow-up, not part of this wave.

## Retronet

suse64 is on both retronet planes since **2026-09-03**
(full bring-up, every trap: [`docs/lab/retronet/STATION-suse64.md`](../lab/retronet/STATION-suse64.md)).

| | |
|---|---|
| Address | `10.99.0.37/24`, **static** (no DHCP client is used), MAC `52:54:00:52:4e:25` |
| Link | tap `suse64rn0` on `vmbr-rn`, guard chain `SUSE64RN-IN` (`streamhost/stations/suse64/rn-tapnet.sh`) |
| Web | Netscape Communicator **4.72** (SuSE CD2 `suse/xap1/netscape.rpm`) through the proxy `10.99.0.2:3128`, home page `http://search.retronet/` |
| ICQ | GtkICQ **0.60** (CD2 `suse/xap1/gtkicq.rpm`), UIN **18000**, server `10.99.0.2:4000`, HiveBot in the contact list |

**The device set changed** and the checkpoint changed with it (rule 6 — golden,
binary and device set are one combination). There are now **two `ne2k_pci`
NICs**: the slirp one stays **first** so it remains `eth0` with `10.0.2.15` and
the x11warp forward, and it now carries **`restrict=on`** — the `hostfwd` to
`:6000` still works, but the guest can no longer reach labhost's own stack
through `10.0.2.2`. The retronet tap is second and becomes `eth1`. The guest's
**default route goes through the tap** (`/etc/route.conf`: `default 10.99.0.2`),
DNS is `10.99.0.2`, and `eth0` keeps its address with no route.

The golden is staged at `/data/gallery-guests/SUSE64/suse64-rn.qcow2` — **a new
file, not a replacement for `suse64.qcow2`**, so the old checkpoint stays
restorable until this one is live. `savevm golden`, VM_SIZE 84.1 MiB, VM_CLOCK
`0000:16:02.407`, 2026-09-03 08:58, restore-proven.

**A restore is not a sign-in.** The gateway reaps a legacy ICQ session after
120 s, and GtkICQ 0.60 neither notices nor exits — after `loadvm golden` it shows
`Ready (Online)` with HiveBot listed while every packet is answered
`NOT_CONNECTED`. The framebuffer cannot show this; the gateway journal is the
only proof. The station therefore runs `/root/bin/icq-session`
(`streamhost/stations/suse64/icq-session`) from `~/.xinitrc` instead of a bare
`gtkicq &`: every 3 s it compares the hardware clock with the system clock, and a
jump of more than 20 s (a restore, an idle pause) restarts the client. Until
2026-12-23 it restarted every 100 s, and each new window took the focus from the
visitor. Each restart re-logs in with no GUI step because `gtkicqrc` keeps the shipped default
`Server "icq.mirabilis.com"` — which the retronet DNS resolves to the gateway —
and carries HiveBot in its `Contacts` section.

**The ICQ client's configuration lives in the running process, not on disk.**
GtkICQ writes `~/.icq/gtkicqrc` on a clean Quit but never persists a server
edited in Options → Network — the file still reads `icq.mirabilis.com` — and a
restart of the client also loses the contact list. So a recapture of this golden
must re-do the Options → Network server edit and re-add HiveBot before `savevm`;
seeding the file does not work.

**Recaptured 2026-12-23** with that script and without a trap: the padlock on the
KDE panel asked for the root password. `/opt/kde/bin/klock` is now a wrapper,
`exec /opt/kde/bin/kmatrix.kss -test`, which shows a saver and ends on a key or
click; the original is `klock.real`.

**Correction to an assumption that was carried for a while:** GtkICQ 0.60 signs
in with the **v4** legacy flow, not v5. That matters because
[`GATEWAY.md`](../lab/retronet/GATEWAY.md)'s cleartext-password log line is a
**v5-only** defect — it never applies to this station.

## Fax

(408) 555-0164 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`ttyS0`). efax-gtk: the K menu, Internet, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`. 

GtkICQ loses its connection at a restore and is started again by `icq-session`. If it stays at
"Connecting to Server" before a recapture, end `gtkicq` and wait until HiveBot is online.
