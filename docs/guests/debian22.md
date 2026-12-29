# debian22 guest — Debian GNU/Linux 2.2 "potato"

Status: **Tier 1**, host-native, KVM, on the retronet and not on the real internet. Integrated
2026-09-03 in a parallel wave ([`lab/DEBIAN22-WAVE.md`](../lab/DEBIAN22-WAVE.md)).

## What it is

Debian GNU/Linux 2.2 "potato", released 2000-08-14: kernel 2.2.17 on the CD (2.2.19 in later point releases), XFree86
3.3.6, GNOME 1.0. i386. Installed from the archived boot-floppies `dbootstrap`
installer, the same generation of Debian install experience as the contemporary
`bootos`/`pcgeos` FreeDOS-era stations are to DOS. The station boots straight
onto the GNOME 1.0 desktop. It is on the retronet only.

## Media and provenance

Staged at `/data/assets-staging/debian22/`:

| file | size (bytes) | sha256 |
|---|---|---|
| `debian-2.2-i386-cd1.iso` | 659271680 | `2b1d2b18a14ea1f62302aeb98caf1a7b9191a87c3591a42d8bbf0fe5ef1abf1f` |
| `base2_2.tgz` | 15915492 | `2f53ecb6a1508be95d5351e468b0197e8dca2a58ecf24c8fc1e07765b9817585` |
| `linux-installer-kernel` (`linux`) | 1001341 | — |

`debian-2.2-i386-cd1.iso` is archive.org item `Debian-GNULinux-2.2-arch-i386-CD`,
file `…-1of3.iso` — the 2.2 r0 "Official i386 Binary-1" disc, rescue floppy
2.2.16, kernel-image 2.2.17pre6-1 on the boot disk. `base2_2.tgz` and the
installer kernel come from `archive.debian.org
dists/potato/main/disks-i386/current/`.

## Device set

`streamhost/stations/debian22/qemu-streamhost.sh`, deployed **verbatim**:

| property | value |
|---|---|
| machine | `pc-i440fx-11.0` |
| accel | KVM |
| CPU | `-cpu host` |
| RAM | 256 MB |
| vCPU | 1 |
| disk | IDE index 0, `disk.qcow2` (carries the `golden` vmstate) |
| CD | IDE index 2, CD1 stays attached |
| display | `-vga cirrus` |
| pointer | absolute, `x11warp` over the ne2k_pci (step 7); buttons over PS/2. XFree86 3.3.6 has no tablet protocol |
| keyboard | PS/2 |
| network | `ne2k_pci` on slirp, `restrict=on`, for the pointer alone; `rtl8139` on the retronet |
| flags | `-nodefaults`, no USB, no audio |

Screen: 1024x768 16bpp on the Cirrus GD5446 via `XF86_SVGA` — XFree86 3.3.6
has no VESA server, so the era-correct Cirrus driver is the display path
(compare `redstar2`, whose later 2.6 kernel forced a `-vga std`/`vesa` swap;
potato's XFree86 3.3.6 stays on the Cirrus-native driver at install time).

## Install recipe (host-composed; the CD installer is not viable)

Measured 2026-09-03 by three waves independently: a Linux 2.2 kernel writes an
emulated IDE disk in 16-bit PIO under KVM, one VM exit per `outw`, ~27 KB/s.
dbootstrap's `mke2fs` on a 2 GiB disk had not finished after 13 minutes, and
cfdisk refuses the blank qcow2 ("Bad signature") in the first place. Under
`-accel tcg` the same `mke2fs` takes 47 s, but TCG would change the device set,
so the disk is composed on the host instead:
`scripts/build-guests/tiles/debian22.sh` (root on labhost).

1. `qemu-nbd` the 2 GiB qcow2; partition table made once with `fdisk` from the
   rescue shell (hda1 cyl 1–483 bootable Linux, hda2 cyl 484–520 swap; CHS
   520/128/63). `mke2fs -t ext2 -O none -I 128` — 2.2 rejects 256-byte inodes.
2. `base2_2.tgz` (the potato base system) untarred, then the Depends closure of
   `gnome-core gnome-panel gnome-terminal gmc gnome-session xserver-svga
   xbase-clients xfonts-base xfonts-75dpi xterm wmaker` from CD1's `Packages.gz`
   (`tiles/debian22/closure.py`, 62 .debs) unpacked with `dpkg-deb -x`, control
   files into `/var/lib/dpkg/info`, a `Status: install ok unpacked` stanza per
   package so the guest's dpkg agrees.
3. The eight X traps, each framebuffer-proven: `fonts.alias` assembled from
   `/etc/X11/fonts/<dir>/*.alias` + `mkfontdir` (the xfonts postinst never ran,
   so the `fixed` alias did not exist); `chmod -R a+rX` on the X tree (host umask
   left `fonts.dir`/`XF86Config` 0600 and X dies silently); `XF86_SVGA` setuid
   root (no Xwrapper on potato); `/usr/X11R6/lib` in `ld.so.conf` with `ldconfig`
   run at the END of rcS (at the top `/` is still read-only and the cache write
   fails silently: `libXmu.so.6: cannot open`); `/etc/hosts`; `/tmp/.X11-unix`
   recreated root-owned 1777 after bootmisc cleans `/tmp` (X aborts on a
   gallery-owned socket dir); `Chipset "clgd5446"`, `VideoRam 4096`,
   `Option "no_bitblt"` (without it xterm/gnome-terminal paint no text), 1024x768
   at depth 16 (`tiles/debian22/XF86Config`); `unix.o` insmod'd in rcS (AF_UNIX
   is a module in the 2.2.17 kernel-image).
4. `kernel-image-2.2.17` unpacked for its modules; `unconfigured.sh` (forces a
   reboot loop), modutils/kerneld/makedev init scripts, gdm/xdm/pcmcia/ppp/inetd
   links removed. Root and gallery accounts (passwords in the gitignored
   `registry/local.env`, key `guest/debian22`). `~/.xsession`: `xset s off;
   xset -dpms; wmaker & … gnome-terminal & exec gnome-session`.
5. Boot on the launcher device set with `-boot order=d`; at the CD's `boot:`
   prompt type `linux root=/dev/hda1` (no boot loader on the disk; the golden
   vmstate carries the running kernel). inittab `x1:2345:respawn:/bin/su -
   gallery -c /usr/bin/X11/startx` starts X by itself — two traps: the line
   must carry NO shell redirection (init passes it verbatim, `>/dev/null 2>&1`
   became `su` arguments and startx never ran) and `/etc/X11/Xserver` must say
   `Anybody` (`Console` refuses an init-spawned session: "user not authorized to
   run the X server"). Window Maker + the GNOME panel are up ~75 s after power-on
   with DMA. Bake: warp the pointer onto the terminal (`tiles/debian22/xwarp.py
   127.0.0.1 6082 800,600`), one PS/2 click, `clear`, warp to 512,384, HMP
   `savevm golden`.
6. Disk DMA: `hdparm_3.6-1.deb` (not on CD1; archive.debian.org potato/admin,
   sha256 `3e0551105e370f916354c6685f848988a664f01a2ba31ab842512ee33b1b20a9`)
   unpacked into the tree, `hdparm -d1 /dev/hda` at the end of rcS:
   `using_dma = 1`, 66.67 MB/s buffered reads (was ~27 KB/s PIO).
7. Pointer (x11warp): `8390.o` + `ne2k-pci.o` insmod'd in rcS, `eth0 10.0.2.15`,
   `/etc/X0.hosts` = `10.0.2.2` (never `xhost +`), `/etc/hosts` names
   `slirphost`. The launcher forwards `127.0.0.1:6082 -> 10.0.2.15:6000`
   (loopback only); the daemon warps through the guest X server and reads back
   with XQueryPointer; buttons and keys ride the PS/2 path.

## Writing and drawing programs (2026-12-26)

The GNOME panel has launchers for **GIMP 1.0.4**, **gnotepad+ 1.2.1** and **Gnumeric 0.47**,
installed in the running guest from the potato CD that is in its drive: `su -`, mount
`/dev/hdc` on `/cdrom`, then `dpkg --force-depends -i` (the composed system's status file
does not satisfy every dependency by name) with these packages from
`dists/potato/main/binary-i386`:

- `libs/`: aalib1, libmpeg1, libgimp1, libglade0, libglade-gnome0, libxml1, libgtkxmhtml1
- `base/slang1`, `admin/gnome-print`, `text/gsfonts`
- `editors/gnotepad+`, `math/gnumeric`, `graphics/gimp_1.0.4`

Then `ldconfig`. GIMP has no menu entry of its own there: `/usr/share/gnome/apps/Applications/gimp.desktop`
was written by hand. GIMP's first-run questions are answered. A right click on an entry of
the foot menu puts it on the panel ("Add this launcher to panel").

## Operator notes

- **Exec channel**: `labctl exec debian22 "<cmd>"`, see *Exec channel*.
- **Reset**: `resetMode: loadvm`, checkpoint `golden`.
- **Credentials**: root and `gallery` passwords live in the box's gitignored
  `registry/local.env` as `DEBIAN22_ROOT_PASS` / `DEBIAN22_GALLERY_PASS`, never in
  git. (The golden stream never wrote them; they were recovered against the
  builder's crypt hashes on 2026-12-20.)

## Exec channel

`exec_kind: sh_tcp` on `10.99.0.36:7788`
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)). The last line of
`/etc/init.d/rcS` starts `/usr/sbin/inetd /etc/kh-exec.conf`, a file with our line
only. The distribution's own inetd has no link in `rc2.d` and stays off.

[`enable-exec.sh`](../../scripts/build-guests/debian22/enable-exec.sh) installs it in
the live station: it types one line at text console 3 with the echo and the history
off, logs out, goes back to the desktop and does the rest through the channel.
Console 2 has no getty (the desktop has its inittab line), and X was on console 2, not 7,
in the rehearsal.

Rehearsed on a copy, 2026-12-29 (QEMU 11.2, TCG): output, exit codes, stderr,
quoting, a background child, empty stdin, 1,000 characters in, 20 KB out, 60 calls
in 2 s, a wrong token refused, the desktop unchanged, and an answer 17 s after the
CD's `boot:` prompt on a cold boot.

## Retronet (web + ICQ + print planes; web/ICQ LIVE 2026-09-03)

Wiring, packages, prefs and the seven traps: [`docs/lab/retronet/STATION-debian22.md`](../lab/retronet/STATION-debian22.md).
Second NIC = rtl8139 (a different driver from the slirp ne2k_pci, so eth0/eth1
numbering is deterministic under Linux 2.2) on tap `debian22rn0` / `vmbr-rn`,
10.99.0.36 static, default route + DNS 10.99.0.2, guard chain `DEBIAN22RN-IN`
(`rn-tapnet.sh up` from the launcher). The slirp NIC runs `restrict=on`: only the
loopback x11warp forward passes. Web: Netscape Navigator 4.77 — four packages from
three archive sections (`navigator-smotif-477`/`navigator-base-477`/`netscape-base-477`
non-free, `netscape-base-4` contrib for the wrapper, `libstdc++2.9-glibc2.1` from
main/oldlibs), licence + first-run page dismissed inside the golden. ICQ: GnomeICU
0.90b (CD1), ICQ v5/UDP on the legacy gateway door `10.99.0.2:4000`, UIN 18200;
a v5 client is not SSI-aware, so `ssi-seed` cannot list HiveBot. The contact is
client-local: `[NewContacts]` with `10000=HiveBot` in `~/.gnome/GnomeICU`, added
while GnomeICU is stopped (a clean ICQ → Exit writes the file).
**HiveBot must be on that list.** A message from an unknown sender makes 0.90b ask
for the sender's details, and the answer crashes it: until 2026-12-23 a visitor got
"gnomeicu has crashed" 30 s after the sign-on. The v5 session reads offline for ~90 s after a
restore and returns by itself.

## Printing to hpm477

`debian22` prints to the retronet printer `hpm477` (10.99.0.50, see
[`hpm477.md`](hpm477.md)) with potato's BSD `lpr` 0.48 to the printer's own LPD
(port 515, queue `raw`). eth1 is already on `vmbr-rn` (10.99.0.36/24), so the
printer is on-link; no route or guard change. The base system has no spooler, so
the recipe installs one from CD1, which is still attached as `/dev/hdc`. It is
typed into the golden's gnome-terminal over QMP (there was no exec channel yet), then captured
into `golden`:

```sh
su -        # root password: DEBIAN22_ROOT_PASS in the box's registry/local.env
mkdir -p /cdrom; mount -t iso9660 -r /dev/hdc /cdrom && \
  dpkg --force-depends -i /cdrom/dists/potato/main/binary-i386/net/lpr_0.48-1.deb; umount /cdrom
echo '#!/usr/bin/perl' > /usr/local/sbin/hpm477-if
echo 'undef $/; $_ = <STDIN>; s/\r?\n/\r\n/g unless /^(%!|\033)/; print;' >> /usr/local/sbin/hpm477-if
chmod 755 /usr/local/sbin/hpm477-if
echo 'lp|hpm477|HP Color LaserJet Pro MFP M477 on the retronet:rm=10.99.0.50:rp=raw:sd=/var/spool/lpd/lp:if=/usr/local/sbin/hpm477-if:mx#0:sh:' > /etc/printcap
/etc/init.d/lpd restart; exit
```

- **Protocol:** LPD (RFC 1179) to 10.99.0.50:515, remote queue `raw` (the
  printer takes any queue name). **Driver:** none. The printer reads PostScript
  and plain text itself, so `lp` is the system default queue and needs no
  magicfilter, apsfilter or gs. None of those three is on CD1 anyway.
- **`--force-depends`:** the host-composed root leaves every base package
  `unpacked`, not `configured`, so dpkg refuses `libc6 (>= 2.1.2)`. Without the
  flag, lpr stays unconfigured and its conffiles (`/etc/init.d/lpd`) stay
  `.dpkg-new`.
- **The `if=` filter turns LF into CRLF for plain text.** Without it, `lpr
  file.txt` prints the classic staircase, because the printer treats a bare LF
  as a line feed with no carriage return. PostScript (`%!`) and PCL (`ESC`)
  pass through untouched. Potato's lpd runs `if=` for a remote (`rm=`) queue
  too: the bytes captured on the wire carried `0d 0a`.
- **From the desktop:** Netscape 4.77's File > Print (or the toolbar Print
  button) opens with `Print Command: lpr` already filled in. Print sends the page
  as colour PostScript (`%!PS-Adobe-3.0`). `lpr`, `lpq` and `lprm` work as
  `gallery` from the terminal. `lpc` is in `/usr/sbin`, which is not on
  gallery's PATH.
- **Proof, 2026-12-20:** worked out first on a sandbox clone with the same
  device set. The rtl8139 sat on a slirp 10.99.0.0/24 whose 10.99.0.50:515 was a
  `guestfwd=…-cmd:` socat to the real printer: one process per connection. The
  plain `-tcp:` guestfwd form connects once at QEMU start and then refuses
  every later job. Then applied to the live station. Netscape's AltaVista page
  printed (record serial 32, four colour planes), and an `lpr` text page printed
  with straight lines (serial 33). `checkpoint-guard recapture debian22`
  finished with SSIM 0.999973. After `labctl reset debian22`, the restored
  guest's printcap was intact, and its `lpr` job landed in the bin (serial 36).

## Checkpoint

**Recaptured 2026-12-20** (`checkpoint-guard recapture`, SSIM 0.999973) with the
hpm477 print queue installed and lpd running. The scene is unchanged: the
terminal is cleared and the pointer is at 512,384. The original `golden` was baked 2026-09-03 09:14 on the rn rig (`/data/vms/sandbox/debian22-rn/rig`)
against the exact launcher device set (slirp `restrict=on` + rtl8139 tap); VM_SIZE
**61.9 MiB**. Scene: Netscape 4.77 on `http://search.retronet/search`, gnome-terminal,
GnomeICU applet green (signed in as 18200). Restore proof on a fresh launch with
`-boot order=c -loadvm golden -S` + `cont`: scene back; `XWarpPointer` (512,384) and
(700,250) read back exactly; typed `RESTORE-KEY-OK` reached the terminal and
`ping 10.99.0.2` 2/2 through the restriction; a second HMP `loadvm golden` returned
the scene with the typed line reverted (`rig/g2v.png`, `g3v.png`, `g5v.png`).
Earlier goldens: 06:33 relative pointer (46.5 MiB), 07:47 x11warp + DMA (44.9 MiB).

**Recaptured 2026-12-23** (SSIM 1.0): HiveBot is in the GnomeICU contact list and
answers; the Netscape launchers open `http://search.retronet/` instead of an empty
URL that gave an error dialog; entries of the GNOME menu and the Window Maker menu
whose program is not installed are gone (original: `/etc/X11/WindowMaker/menu.orig`);
`/usr/bin/x-terminal-emulator` links to `xterm`, which the dock needs.

**Recaptured 2026-12-26** with the three launchers on the panel.

Follow-ups: a GNOME
1.0 type-in demo beyond the shell one-liners; the clock applet stays (as pcgeos).

## Fax

(408) 555-0122 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`ttyS0`). efax-gtk: the foot menu, Applications, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`. `serial` is a module there, loaded by `/etc/init.d/rcS`.
