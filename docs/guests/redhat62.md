# redhat62 guest

Red Hat Linux 6.2 "Zoot" (April 2000), kernel 2.2.14, GNOME 1.0.55 under
Enlightenment 0.16 on XFree86 3.3.6.

## Identity and source

- Public ID / tile directory / SH_STATION: `redhat62`
- Slot / UDP port: `181` / `54181`
- Media: `zoot-i386.iso`, 671881216 bytes, sha256
  `dc8a1c86cc3389768af207101ecdc8f44e61bc8a5044cfb5fe0efb67eeaa9860`, from
  `https://archive.org/download/redhat-6.2_release/zoot-i386.iso`; staged at
  `/data/assets-staging/redhat62/` (labhost path)

## Device set

`redhat62-kickstart-cirrus-slirp`: `qemu-system-x86_64`, `pc-i440fx-11.0`,
`-cpu host`, 256 MB RAM, 1 vCPU, `-vga cirrus` (Cirrus GD5446), one IDE hard
disk (qcow2, 4 GiB), one NIC (`ne2k_pci` on user-mode SLIRP, no default route
beyond the loopback X forward — no retronet tap on this station yet).

## Install route

Unattended kickstart, no manual steps but one: the installer boots with
`text ks=floppy ide=nodma` off a 1.44 M FAT floppy image built with
`mformat -C -f 1440 -i ks.img ::` and `mcopy -i ks.img ks.cfg ::ks.cfg`,
reading `scripts/build-guests/assets/redhat62/ks.cfg`. On a blank disk
anaconda still shows one interactive prompt, "Bad Partition Table →
Initialize" — Enter accepts it. The kickstart partitions with a 1800 MB `/`
and 128 MB swap, installs Base + X Window System + GNOME + KDE + Games +
Graphics Manipulation + Multimedia Support + Mail/WWW/News Tools plus
`XFree86-SVGA`, and its `%post` section:

- creates the `gallery` account (`useradd gallery`, password `gallery` via
  `passwd --stdin`)
- sets `/etc/sysconfig/desktop` to `GNOME`
- writes `/etc/X0.hosts` = `10.0.2.2` and appends `10.0.2.2 slirphost` to
  `/etc/hosts`
- symlinks `/etc/X11/X` to `XF86_SVGA` and writes a full `/etc/X11/XF86Config`
  for the Cirrus GD5446 at 1024x768, depth 16 (with an 8-bit fallback mode),
  PS/2 pointer with 3-button emulation
- flips the default runlevel to 5 and replaces the `x:5:respawn:` line in
  `/etc/inittab` with `su - gallery -c "/usr/X11R6/bin/startx"`, so X respawns
  automatically as the unprivileged gallery user rather than through a
  display manager

## The kernel 2.2.14 IDE PIO wall (measured)

This kernel writes the emulated IDE disk in 512-byte PIO — under KVM that
measures at roughly 53 writes/s (~27 KB/s), one KVM exit per 16-bit `outw` to
port `0x1f0`, ~28 us each (measured with `perf kvm stat` and HMP
`info blockstats`). A tmpfs-backed disk image, `kernel-irqchip=off`,
`-cpu pentium3`, and the `ide0=dma` boot option each made no material
difference to that rate. Under `-accel tcg` the same guest does roughly
1100 writes/s (~550 KB/s) — about 20x faster, because TCG does not pay a KVM
vmexit per port I/O. **The kickstart install therefore ran under TCG.**
The production station runs **KVM**: on the installed uniprocessor kernel,
`hdparm -d1` engages PIIX bus-master DMA and the PIO path is never taken — see
Checkpoint below.

## Pointer and input

x11warp, as on `sunos414` and `amix`: the daemon reaches into the guest's own
X server over the loopback SLIRP hostfwd `127.0.0.1:6081` → `10.0.2.15:6000`
(`SH_X11WARP_DISPLAY=127.0.0.1:81`), moving the pointer with `XWarpPointer`
and reading it back with `XQueryPointer`. Access is granted only by the
golden's `/etc/X0.hosts` entry (`10.0.2.2`) — never `xhost +`. Buttons and
keys go over PS/2 via QEMU, not through the X connection.

## Reset

`loadvm golden` via HMP, never an in-guest channel — see
`streamhost/stations/redhat62/qemu-streamhost.sh`, which refuses to launch if
the qcow2 is missing the internal `golden` snapshot.

## Accounts

- `root` / `redhat62` (kickstart `rootpw`)
- `gallery` / `gallery` (kickstart `%post` — the account the framebuffer runs
  as)

These are private-gallery credentials only, per `ks.cfg`; they are never
exposed to visitors.

## Checkpoint

Baked 2026-09-03 03:18:53Z by the golden stream, under **KVM, `-cpu host`** —
the production launcher's device set. `qemu-img snapshot -l`: ID 1 `golden`,
**VM_SIZE 86.4 MiB, VM_CLOCK 0000:03:39.425**. Disk
`/data/gallery-guests/RedHat62/redhat62.qcow2` (683 MB apparent).

Scene: GNOME 1.0.55 + Enlightenment at 1024x768x16 as `gallery`, the GNOME Help
Browser on "Red Hat Online Help" and gmc on `/home/gallery` (GNOME restored its
saved session). Restore proof: kill, relaunch with `-loadvm golden`, `cont` →
desktop back in 3 s on the framebuffer. x11warp: the X11 handshake from labhost
to `127.0.0.1:6081` answers success with only `/etc/X0.hosts = 10.0.2.2`;
`XWarpPointer` to (100,100), (900,700) and (300,650) each read back exactly by
`XQueryPointer`, cursor seen at every target. Keystrokes reached an X window and
every VT login. Cold power-on → settled desktop: 93 s under KVM.

**Why KVM after all.** The PIO wall above belongs to the **SMP kernel**: anaconda
saw QEMU's MP tables and installed `kernel-smp` as LILO's default `linux` label
even at `-smp 1`, and that kernel loops on `hda: lost interrupt` through the
IO-APIC (forever under TCG, ~30 s stalls under KVM). The uniprocessor kernel
`linux-up` (2.2.14-5.0), now the LILO default in the golden, boots with zero lost
interrupts, and `hdparm -d1 /dev/hda` in `rc.local` engages PIIX DMA:
`using_dma = 1`, `hdparm -t` 62.75 and 69.57 MB/s, `info blockstats` shows 64 MB
in ~1000 ops. `noapic` (suse64's fix for the SMP kernel) was not needed.

Unproven: PS/2 mouse *clicks* were not exercised; `xset s off` in `~/.Xclients`
is on disk but the screensaver was never observed to be off; `%post` running
`/sbin/lilo` assumes anaconda writes `lilo.conf` before `%post` (builder must
confirm on a fresh run).

**Recaptured 2026-12-23** (SSIM 1.0) with two repairs:

- The Netscape shortcuts on the desktop point to pages that the museum web has.
- **Lock screen** in the GNOME menu asked for a password that no visitor knows.
  `/usr/X11R6/bin/xscreensaver-command` is now a wrapper that turns `-lock` into
  `-activate`, so the entry shows the saver and any movement ends it. The original
  is `xscreensaver-command.real`:

  ```sh
  #!/bin/sh
  r=/usr/X11R6/bin/xscreensaver-command.real
  [ "$1" = -lock ] || exec $r "$@"
  $r -version >/dev/null 2>&1 || exit 1    # the panel starts xscreensaver and asks again
  $r -activate >/dev/null 2>&1
  exit 0                                   # else the panel says "Cannot lock screen"
  ```

  The panel leaves the xscreensaver daemon running. End it with
  `xscreensaver-command -exit` before a recapture, or the saver comes on by itself.

HiveBot's chat window opens about 30 s after a sign-on and takes the keyboard
focus. Let it open before you type into a terminal.

## Exec channel

`exec_kind: sh_tcp` on `10.99.0.33:7788`
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)). `/etc/rc.d/rc.local` starts
`/usr/sbin/inetd /etc/kh-exec.conf`, a file with our line only. The distribution's own
`inet` service stays off (`chkconfig inet off`).

[`enable-exec.sh`](../../scripts/build-guests/redhat62/enable-exec.sh) installs it in
the live station: it types one line at text console 2 with the echo and the history
off, logs out, goes back to the desktop and does the rest through the channel (88 s).

Rehearsed on a copy, 2026-12-29 (QEMU 11.2, TCG): output, exit codes, stderr,
quoting, a background child, empty stdin, 1,000 characters in, 20 KB out, 60 calls
in 2 s, a wrong token refused, console 2 back at a clean login prompt, and an answer
59 s after a cold power-on. The cold boot stops at Kudzu for 30 s and goes on alone.

## Open items

- No retronet join yet (no NIC path beyond the loopback X forward).
- No `demoProgram` defined.
- Mouse clicks and the screensaver-off state are unproven (see Checkpoint).

## Printing to hpm477

`redhat62` prints to the retronet printer `hpm477` (10.99.0.50, see
[`hpm477.md`](hpm477.md)) through the stock BSD `lpd` (`lpr-0.50`) with a
remote LPD queue. The guest's second NIC is already on `vmbr-rn`
(10.99.0.33/24), so the printer is on-link; no route or guard change is needed.

Recipe, done once with Red Hat's own tool, then captured into `golden`:

1. In a GNOME terminal, `su -` (root password above), then `DISPLAY=:0 printtool &`.
2. Dismiss the "Samba / ncpfs does not appear to be installed" notices with
   **Ignore** (each is remembered).
3. **Add** → **Remote Unix (lpd) Queue** → OK. Names `lp|hpm477`, Remote Host
   `10.99.0.50`, Remote Queue `lp`, Suppress Headers on.
4. Input Filter **Select** → **PostScript printer**, 600x600, letter → OK, OK.
5. Quit printtool, `/etc/rc.d/init.d/lpd restart`, `exit`.

The result in `/etc/printcap`:

```
lp|hpm477:\
        :sd=/var/spool/lpd/lp:\
        :mx#0:\
        :sh:\
        :rm=10.99.0.50:\
        :rp=lp:\
        :if=/var/spool/lpd/lp/filter:
```

- **Protocol:** LPD (RFC 1179, TCP 515) to queue `lp`; the printer takes any
  queue name. **Driver:** none needed: `rhs-printfilters` "PostScript printer"
  (`*auto*` - PostScript) passes PostScript through untouched and turns text
  into PostScript with `mpage`, so the printer always receives PostScript.
- **From the desktop:** Netscape Communicator's **Print** button opens a dialog
  whose Print Command is `lpr`; Print sends the page (`%%Creator: Mozilla
  (NetScape) HTML->PS`) to `lp`, the default queue. `lpr file` and
  `echo text | lpr` work from a terminal as `gallery`.
- **The printer is shared.** Jobs from other stations queue in front of ours,
  so a page can take a minute or more to reach the bin. In the first minutes
  after the queue was set up, two `lpr /etc/redhat-release` jobs left the
  spool and never reached the bin. Every job sent after that printed, so the
  cause was not found.
- **Proof, 2026-12-20:** first worked out on a sandbox clone, where the
  retronet NIC was a slirp net 10.99.0.0/24 with a `guestfwd` for
  10.99.0.50:515 to an LPD stand-in. The stand-in received valid PostScript
  from `lpr` and from Netscape. The recipe was then applied on the live station.
  An `echo ... | lpr` text page and two Netscape pages, one landscape and one
  portrait, landed in the printer's bin (records serial 16, 28 and 31). The
  station was then recaptured with `checkpoint-guard recapture` (restore-proven,
  SSIM 1.0). A clone booted from the new `golden` shows the queue in
  `/etc/printcap`, and its Netscape Print sent a PostScript job.

## Retronet

Joined **2026-09-03**, both planes (`web` + `icq`), address **10.99.0.33**,
statically configured. A **second** `ne2k_pci` is a real bridge port on
`vmbr-rn` through the persistent tap `redhat62rn0`; the original SLIRP NIC stays
(now with `restrict=on`) because it carries the only path the x11warp pointer
has. There is **no default route on either NIC**, and `eth0` is static
`10.0.2.15/24` so nothing on the SLIRP side offers one. Containment chain
`REDHAT62RN-IN`.

- **Web:** Netscape Communicator 4.72 (already on the GNOME panel) with
  `network.proxy.type 0` — seamless, no proxy: the gateway's wildcard DNS
  resolves every name to `10.99.0.2` and its `:80` origin serves the corpus.
  `browser.startup.homepage_override=false` is what stops Netscape 4 opening its
  first-run SmartUpdate tour instead of the home page.
- **ICQ:** **Gaim 0.59.9** built in the guest (egcs 1.1.2 + GTK+ 1.2.6 from the
  station's own CD) with the tru64 SSI patch, auto-signing in as UIN **18100**;
  the buddy list renders **HiveBot** from the server-side SSI roster. The patch
  needs one C89 declaration-order fix to compile under egcs.

The golden was re-baked on the new device set after a cold boot (2026-09-03
08:52:21 UTC, VM_SIZE 80.5 MiB, VM_CLOCK 0000:02:11.960) and restore-proven.
Full as-built, every measured fact and the traps:
[`docs/lab/retronet/STATION-redhat62.md`](../lab/retronet/STATION-redhat62.md).

## Fax

(408) 555-0162 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`ttyS0`). efax-gtk: the foot menu, Internet, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`.
