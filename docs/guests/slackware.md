# slackware guest — Slackware 3.4, the fvwm95 desktop

Status: **LIVE** (Tier 1, host-native, KVM), integrated 2026-09-03 in a
speed-record wave ([`lab/SLACKWARE-WAVE.md`](../lab/SLACKWARE-WAVE.md)).

## What it is

Slackware 3.4 (October 1997): Linux **2.0.30**, XFree86 **3.3.1**, and the
**fvwm95** window manager — the release that made a Unix workstation look like
Windows 95. Slackware is the distribution that still ships from the same
maintainer today; this station is the 1997 release, not a retro rebuild.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `slackware`
- Display name: **Slackware 3.4** (`museum.displayName`)
- Reserved slot / UDP port / VMID label: `184` / `54184` / `184`
- Archetype: `putty-lcd`; era year **1997** (`museum.year`), lineage
  `Slackware Linux (SLS lineage, Linux 2.0.30)`
- Upstream: `https://mirrors.slackware.com/slackware/slackware-3.4/`
  (mirrorbrain redirector — fetch with `curl -L`); an immutable 1997-10-05
  release
- No login prompt: root, empty password, autostarts to the desktop.
  `credentialsRef: guest/slackware` exists only because the schema requires
  one.

## Composition recipe

The root filesystem is composed **host-side, with no interactive setup and no
floppy-based installer** — `scripts/build-guests/tiles/slackware/compose.sh`,
proven to run on labhost as root in ~12 s. Slackware's `.tgz` packages are
plain tarballs relative to `/`, and each package's `install/doinst.sh` is
written to run with cwd = the install root using **relative paths**, so the
script runs safely under the host's own `sh` with `ldconfig`/`depmod`/`chroot`
neutered to no-ops — no chroot, no interactive prompts, no floppy dance the
1997 installer would otherwise demand.

72 packages across seven series: `a` (base system, ADD+REC, minus `gpm` — it
would grab the mouse away from X — plus scsi/pcmcia/loadlin/umsprogs/ibcs2/
scsimods excluded), `ap` (manpgs, sudo, joe, bc, diff, sc, zsh, ash, jpeg, mc,
vim), `x` (fvwm, fvwmicns, the x331 XFree86 3.3.1 binaries/config/docs/fonts/
lib/man/svga/vg16/fscl set, xlock, xpm), `xap` (fvwm95, libgr, xv, xfm,
xpaint, xgames, **arena**), `y` (bsdgames), `n` (**tcpip**, **lynx**) and `d`
(**binutils, gcc2723, linuxinc, libc, gmake, ncurses** — a real C compiler, and
not for decoration: the station's ICQ client is built by it, see *Retronet*).

Two traps found composing it this way:

- **The soname-link trap.** libc5-era Slackware leaves the shared-library
  soname symlinks (`libc.so.5`, `ld-linux.so.1`, …) for `ldconfig` to create
  at install time — and `ldconfig` is neutered here. Without them init cannot
  even load a dynamically linked binary, and the kernel sits silent after
  "VFS: Mounted root" with no further output. `compose.sh` derives each
  library's SONAME with `readelf -d` (falling back to a filename pattern) and
  symlinks it by hand across `lib`, `usr/lib`, `usr/X11R6/lib`,
  `usr/i486-linux-libc5/lib` and `usr/lib/X11`.
- **`var/adm` is a symlink**, so package records land in `var/log/packages`,
  not the path a casual `install/doinst.sh` reader would expect.

Disk: 400 MiB raw, one bootable partition at sector 63,
`mke2fs -E revision=0,offset=32256 -d` — **rev-0 ext2**, because kernel 2.0
mounts nothing newer — then converted to qcow2 with `qemu-img convert`.

## Device set

`streamhost/stations/slackware/qemu-streamhost.sh` is deployed **verbatim**.
QEMU **11.0.2** (host `pve-qemu-kvm` 11.0.2-1).

```
qemu-system-x86_64 -name streamhost-slackware \
  -enable-kvm -m 32 -smp 1 \
  -machine pc-i440fx-11.0,acpi=off,pcspk-audiodev=snd0 -cpu host \
  -rtc base=localtime \
  -boot d \
  [-loadvm golden -S] \
  -vga cirrus \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16 \
  -device sb16,audiodev=snd0 \
  -chardev msmouse,id=ms0 -serial chardev:ms0 \
  -netdev tap,id=rn0,ifname=slackwarern0,script=no,downscript=no \
  -device ne2k_isa,netdev=rn0,mac="$RN_SLACKWARE_MAC" \
  -drive file=$BASE/disk.qcow2,format=qcow2,if=ide \
  -drive file=$BASE/grub-boot.iso,format=raw,if=ide,index=2,media=cdrom,readonly=on \
  -qmp unix:$BASE/qmp.sock,server=on,wait=off -pidfile $BASE/qemu.pid
```

- **Boot loader.** The stock 1997 LILO on the `bare.i` boot floppy wedges at
  "LI" under SeaBIOS (KVM: `KVM internal error. Suberror: 1`; TCG: same "LI"
  hang), and QEMU's own `-kernel` loader hangs this zImage before
  "Uncompressing Linux". What works: a **GRUB2 rescue ISO**
  (`grub-mkrescue`, `linux16 /zImage root=/dev/hda1 ro`), attached read-only
  as the secondary-master CD, `-boot d`. The kernel boots under KVM
  `-cpu host` and under TCG `-cpu pentium2`; the station ships KVM. The ISO
  is therefore part of the device set — the `golden` vmstate was baked with
  it attached and it must stay attached to restore.
- **`-vga cirrus`** (CL-GD5446, `Chipset "clgd5446"`, VideoRam 4096) at
  1024x768x16. XFree86 3.3.1's `XF86_SVGA` driver did not paint text at all
  until `Option "no_bitblt"` was added (raced 4 configs on clones: depth 8
  accel ✗, depth 16 noaccel ✗ — X never came up, depth 16 no_bitblt ✓, depth
  8 noaccel ✓) — BitBLT emulation on the Cirrus driver drops xterm text.
  `Option "sw_cursor"` is set alongside it. Shared root cause with the
  netbsd14 wave (same symptom, same fix).
- **`disk.qcow2` is the only writable block device** and carries the
  `golden` vmstate; `grub-boot.iso` is read-only.
- **32 MB RAM, 1 vCPU, KVM, `-cpu host`.** Kernel 2.0 is happiest under
  64 MB; the station runs comfortably under half that.
- **Audio**: `sb16` plus the PC speaker (`pcspk-audiodev=snd0`), both routed
  into the dbus audiodev — the desktop only beeps.
- **One NIC, on the retronet bridge.** `ne2k_isa` (the `bare.i` kernel's `ne.o`
  module at `io=0x300`) with a unique MAC, backed by a **tap on `vmbr-rn`** —
  `rn-tapnet.sh up` creates it and installs the fail-closed `SLACKWARERN-IN`
  chain before QEMU starts, and the launcher runs under `set -e`, so an
  uncontained guest is not a reachable state. The MAC lives in the device
  vmstate: changing it needs a cold re-bake, not a warm re-save.
- **Exec channel**: `labctl exec slackware "<cmd>"` is `sh_tcp`: a root shell
  behind the guest's own inetd at `10.99.0.31:7788`, put in by
  [`enable-exec.sh`](../../scripts/build-guests/slackware/enable-exec.sh). See
  *Exec channel* below.

## Host-native capture path

**Tier 1**, direct-QEMU, KVM-accelerated. The guest's VGA framebuffer is
captured straight off QEMU's dbus display and input goes straight in through
QMP — no kiosk, bridge or second VM in the path.

## Ready scene

`museum.notes` / `reset.fixture`: the fvwm95 desktop at 1024x768x16, root
logged in — `xterm` titled "darkstar" with a `bash#` prompt top-left, an
`ICQ - retronet` xterm directly below it **already signed in to the museum
gateway as UIN 18400, with HiveBot and beos online by name**, `xclock`
top-right, the FvwmButtons dock bottom-right (its `web` button opens Arena on
the corpus), Start button and taskbar bottom. `/root/.xinitrc` sets `xset s off`/`-dpms`/`m 1 1`, paints the
background, launches `xterm`, `xclock` and the ICQ client's xterm, then execs `fvwm95-2`; `.fvwm2rc95`
is copied from `/var/X11R6/lib/fvwm95-2/system.fvwm2rc95` (without it fvwm95
runs with a bare builtin look, not the Windows-95-style desktop). `rc.local`
runs `startx` on every boot, so a **cold boot lands on the same desktop** —
root has an empty password in both `passwd` and `shadow`.

## Pointer

**Absolute, through the guest's own X server (x11warp).** XFree86 3.3.1 knows no
absolute input device QEMU can offer, so the streamhost daemon connects to the
guest X server over TCP and moves the pointer with `XWarpPointer`, reading it back
with `XQueryPointer` (`SH_INPUT_BACKEND=x11warp`, `method: x11-warp-absolute`).

Since the retronet join (phase 3, 2026-09-03) that connection goes **straight over
the bridge** — `SH_X11WARP_DISPLAY=10.99.0.31:0`, the guest's own address on
`vmbr-rn`. There is no slirp on this station any more, and no host-side forward to
re-declare on every start. The plumbing composed into the root filesystem:

- the `tcpip` package (n6) for `ifconfig`/`route`; `/etc/rc.d/rc.inet1` sets the
  static retronet address 10.99.0.31/24 with the on-link route and **no default
  gateway** (which is also retronet containment Lock 2);
- `/etc/rc.d/rc.modules` loads `ne` (`io=0x300`) — the kernel's own NE2000 driver
  as a module, matching QEMU's `ne2k_isa` defaults (io 0x300, irq 9);
- `xhost +10.99.0.1` in `.xinitrc` — the bridge address labhost sources from
  (XFree86 3.3 listens on TCP by default). Without that ACL every warp is silently
  refused and the station falls back to relative motion.

Buttons and the relative fallback still travel the Microsoft serial mouse on
`ttyS0` (QEMU `msmouse`; measured 2 px per unit). Proof tool:
`scripts/build-guests/tiles/slackware/xwarp.py` — raw core protocol, because
xdotool segfaults against an XFree86 3.3 server and labhost has no python-xlib.

**A fresh QEMU has a dead mouse; `mousewake` revives it.** QEMU's `msmouse`
ignores every event until the guest raises DTR and RTS, and it does not keep that
fact in the checkpoint. X raises the lines once, at its start, so after
`-loadvm golden` in a new process no button worked, from 3 November to 23 December 2026.
`/usr/local/bin/mousewake` (source `scripts/build-guests/tiles/slackware/mousewake.c`,
started by `.xinitrc`) compares the CMOS clock with the system clock every second. A
jump means a restore: it then stops X, drops and raises the lines, throws away the
mouse's plug-and-play string (X reads it as a click) and lets X go on. Buttons
answer about two seconds after a restore. After any change here, test with
a restart of the unit; `labctl reset` keeps the old QEMU and hides the fault.

**Trap.** An X client holding a pointer grab defeats `XWarpPointer`: the request
returns cleanly and the pointer does not move. Measured with Arena during its own
shutdown — a single `MISMATCH` immediately after closing an app is that, not a
broken route. Re-run it.

## Retronet

The station is on **both** retronet planes since 2026-09-03 — full write-up in
[`docs/lab/retronet/STATION-slackware.md`](../lab/retronet/STATION-slackware.md).
In one paragraph: the one `ne2k_isa` is now a bridge port on `vmbr-rn` (tap
`slackwarern0`, unique MAC, static `10.99.0.31`, no default route); it browses
the museum corpus in **Arena beta-2b** through the gateway's `:3128` proxy door
(Arena predates `Host:` and cannot use the `:80` origin); it is signed in to the
gateway as ICQ UIN **18400** with **micq 0.4.3** over the pre-OSCAR **UDP 4000**
door; and `inetd` + `in.telnetd` behind `tcpd` at `10.99.0.31:23` gave it its first
way in without the desktop.

Two facts about this guest that the retronet work established, and that will
outlive it:

- **libc5 binaries do not run under `chroot` on the trixie host** beyond the
  simplest ones. `/bin/ls` works; `bash` dies with `Out of virtual memory!` and
  `gcc` with `virtual memory exhausted`, on a box with hundreds of GB free —
  libc5's `sbrk` malloc against a modern mmap layout. `setarch linux32 -L`,
  `setarch -R` and `ulimit -s` do not change it; only `/bin/ash` runs. So
  anything that must be *compiled* for this guest is compiled **in** it.
- **`login(1)` refuses root on any tty missing from `/etc/securetty`**, and every
  pty is missing by default. A telnet exec channel therefore needs the 64 pty
  names appended, or telnetd answers, accepts `root`, and silently rejects the
  login — which reads as a broken daemon and is not.

## Printing to hpm477

Slackware prints to the museum's HP Color LaserJet M477 (`hpm477`,
`10.99.0.50`) since 2026-12-24. `lpr` and `lpd` came with the release; `rc.M`
starts the daemon.

- `/etc/printcap` has one queue, `lp` (also `hpm477`). Its device is
  `/dev/null`: the input filter `/usr/local/bin/hpsend` sends the job itself, to
  the printer's raw port 9100. So no LPD banner sheet follows the page.
- `hpsend` is `scripts/build-guests/common/hpsend.c`, compiled in the guest with
  its own gcc. PostScript and PCL go through unchanged; plain text gets a
  carriage return at each line feed and a form feed at the end.
- The spool directory `/var/spool/lpd/hpm477` is `root.lp`, mode 775, and holds
  an empty `lock` file.

**From the desktop:** open `xv`, press Ctrl-P, click **Color**, then **Ok** in the
PostScript window. The command `lpr` is already there. Click the buttons: Return
does nothing in these windows. The page lay in the bin 25 s after the click.
From a shell, `lpr <file>` prints text or PostScript.

**Recapture:** `checkpoint-guard recapture slackware` can refuse with
"framebuffer did not move". Give it a `CPG_DIRTY_CMD` that opens a window, such
as `xv`, and it passes.

## Checkpoint

Baked 2026-09-03 by the golden stream on a sandbox clone of the pristine composed
disk with the exact station launcher (KVM, `-cpu host`, 32 MB, i440fx, cirrus,
msmouse serial, IDE disk + GRUB2 ISO): cold boot settles on the desktop 32 s after
power-on; `savevm golden` at VM_CLOCK 0000:00:42.223, VM_SIZE 16.7 MiB, stored in
`disk.qcow2` (the ISO is attached read-only and is part of the device set).

- **Restore proof**: relaunch → `-loadvm golden -S` → `cont` → the desktop frame,
  not a cold boot (`/data/vms/sandbox/slackware-golden/bake/fb-restore1.png`).
- **Keyboard proof**: `uname -a` typed into the xterm echoes
  `Linux darkstar 2.0.30 #3 Tue Jun 24 03:49:52 CDT 1997 i686 unknown`.
- **Reset is the restore**: `loadvm golden` after typing → the output is gone and
  the clock is back at bake time (`fb-reset.png`).
- **Pointer (phase 2, 2026-09-03)**: golden re-baked with the NE2000 device set
  (VM_CLOCK 0000:00:55, pointer parked at 1020,760). `xwarp.py 127.0.0.1:84
  100 700 900 100` reads back exact and the cursor is visible at both targets on
  the framebuffer, before and after `loadvm golden`; golden and restore frames
  differ by zero pixels (`/data/vms/sandbox/slackware/abs/fb-*.png`).
- **Retronet (phase 3, 2026-09-03)**: golden re-baked **cold** on
  `/data/vms/sandbox/slackware-rn/rig/` with the tap device set and the unique MAC
  (a MAC lives in the device vmstate, so this could not be a warm re-save).
  VM_SIZE 17.1 MiB, VM_CLOCK 0000:01:26.825; scene = the desktop with the ICQ
  window signed in as UIN 18400, HiveBot and beos online by name, pointer parked
  at (1020,760). Cold boot paints the whole scene 16.3 s after power-on. Restore
  frame vs bake frame: **10 pixels out of 786432**, all one 2×5 block that is the
  dock's xload load-graph bar redrawing on its own 5-second timer.
  `xwarp.py 10.99.0.31:0 100 700 900 100` exact after the restore.
  Staged as `disk.qcow2.rn-new` beside the live golden, never over it.

- **Recaptured 2026-12-23** with `mousewake` (SSIM 0.99915), proven after a unit
  restart and after a reset: dock, Start menu, xfm, xcalc, xv, Arena and games open.

## Exec channel

`exec_kind: sh_tcp` on port 7788
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)). One line in
`/etc/inetd.conf` starts `/usr/local/sbin/kh-exec`; `rc.inet2` starts inetd at boot,
so the channel also survives a cold boot. This inetd (netkit) takes
`nowait.400`; with the default it would stop the service after 40 calls in a minute.

[`enable-exec.sh`](../../scripts/build-guests/slackware/enable-exec.sh) installs it in
the live station through the guest's telnetd, with the shell history off. telnetd
itself is not the channel, for three measured reasons: a call takes 25 s, every call
adds its command to `/root/.bash_history` and a login to `last`, and a command that reads
stdin hangs.

Rehearsed on a copy, 2026-12-28 (QEMU 11.2, TCG): output, exit codes, stderr,
quoting, a background child, empty stdin, 1,000 characters in, 20 KB out, 60 calls
in 60 s, a wrong token refused, and an answer 11 s after a cold power-on.

## Known gaps

- ~~Absolute pointer~~ — done in phase 2 (x11warp), see *Pointer* above. The
  `bare.i` kernel's NE2000 module was enough; no kernel swap was needed.
- ~~No exec channel~~ — done, see *Exec channel*. The earlier note that
  "`bare.i` has no NIC driver" was wrong: it ships `ne.o` as a module.
- **a.out libs make `readelf` fail** under `set -o pipefail` in
  `compose.sh` — worked around, not fixed generally.

## Fax

(408) 555-0115 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM2 (`ttyS1`). No GTK: the fax button runs `fax-ask` in an xterm, and `xv` shows a fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`. `rc.local` sets the port with `setserial`.
