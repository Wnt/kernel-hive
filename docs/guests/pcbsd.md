# pcbsd guest — PC-BSD 1.5.1 "Edison"

Status: **LIVE** (Tier 1, host-native, KVM), integrated 2026-09-03 in a parallel
wave ([`lab/PCBSD-WAVE.md`](../lab/PCBSD-WAVE.md)). The media is sourced,
hashed and staged; the disk is composed by an assisted (GUI) install; the
golden and its bake are the golden stream's to prove and record below.

## What it is

PC-BSD 1.5.1 "Edison" (23 April 2008) was the last PC-BSD release before
iXsystems took over the project for the 7.x "Fibonacci" line (September
2008) — desktop FreeBSD, aimed at users who wanted BSD's stability without a
command-line install. It layers KDE 3.5.8 and a graphical installer on top of
**FreeBSD 6.3-RELEASE**, running X.org 7.3 on i386.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `pcbsd`
- Display name: **PC-BSD 1.5.1 "Edison"**
- Reserved slot / UDP port / VMID label: `179` / `54179` / `179`
- Upstream: archive.org item `pcbsd-1.5.1-x-86-cd-1`, file
  `PCBSD1.5.1-x86-CD1.iso`, **688930816 bytes**, SHA-256
  `69aa17171e0afe45735c3bb16a398319fa82b3f30a3e1aa3a5d6f25ac4bee0a3`
  (recorded in `/data/assets-staging/pcbsd/MANIFEST.sha256`, labhost path).
  CD1 alone installs the base system plus KDE; CD2 was optional PBIs and was
  not fetched.

### Media and build

| property | value |
|---|---|
| `PCBSD1.5.1-x86-CD1.iso` | 688930816 bytes, sha256 above |
| Builder | `scripts/build-guests/tiles/pcbsd.sh` — fetches CD1 from archive.org,
  verifies the sha256, stages `pcbsd.iso`, creates an empty `pcbsd.qcow2`
  (8G) and prints the assisted-install instructions. `automation: assisted`
  — the install itself is a GUI wizard and is not scripted. |
| Builder output | `/data/gallery-guests/PCBSD/pcbsd.iso` (pinned CD1) +
  `pcbsd.qcow2` (installed, pristine, no golden yet) |
| Runtime path | `/data/vms/streamhost/stations/pcbsd/disk.qcow2` — the ONLY
  block device at runtime; no cdrom is attached once installed |

## Device set

`pc-i440fx-11.0`, KVM, `-cpu host`, 1024 MB RAM, 1 vCPU, `-vga std`, IDE disk
at index 0 (install: IDE cdrom too, removed after install), AC97 audio on a
dbus audiodev, the pc machine's PS/2 mouse and keyboard, and an `e1000` SLIRP NIC
whose only job is the loopback forward `127.0.0.1:6079 -> 10.0.2.15:6000` for the
x11warp pointer. No USB (a usb-tablet was tried during install and is inert in
FreeBSD 6.3 X). Screen is 1024x768 (X.org 7.3's vesa driver on the Bochs VGA
device `-vga std` exposes).

## Accounts

`root` / `kernelhive`; user `visitor` / `kernelhive`, KDM autologin
(credentialsRef `guest/pcbsd`).

## Input

Pointer MOTION is **absolute through the guest's own X server** (`x11warp`,
phase 2 of the wave): the daemon connects to `SH_X11WARP_DISPLAY=127.0.0.1:79`,
which the launcher forwards to the guest's X on `10.0.2.15:6000`, and moves the
pointer with `XWarpPointer` + `XQueryPointer` readback. For that the golden
carries `xhost +10.0.2.2` (never `xhost +`), KDM starts X without
`-nolisten tcp` (`kdmrc` `[X-:*-Core] ServerArgsLocal=`), and — the PC-BSD-specific
trap — `/etc/pf.conf` carries `pass in quick on em0 proto tcp from 10.0.2.2 to any
port 6000`, because PC-BSD ships pf enabled and it resets inbound :6000 otherwise. Buttons and keys ride the PS/2 path over D-Bus. Nothing else may
move this pointer (single injector), and the sink sends no relative motion, so
drags are warp sequences (see `docs/lab/INPUT-DEBUGGING.md`). History: phase 1
shipped relative PS/2 because a usb-tablet never moves the X pointer on FreeBSD
6.3 (PS/2 moves land with X acceleration, ≈3.5 px per unit under KDE). Konsole is
the focused keyboard surface at golden.

## Reset

`loadvm golden` on `disk.qcow2` — the disk is the only block device, so the
checkpoint travels with it.

## Retronet (web + ICQ)

Joined 2026-09-03 on both planes — as-built in
[`docs/lab/retronet/STATION-pcbsd.md`](../lab/retronet/STATION-pcbsd.md). A second
`e1000` (`em1`) on tap `pcbsdrn0` / bridge `vmbr-rn`, DHCP-reserved 10.99.0.29,
guard chain `PCBSDRN-IN` (`rn-tapnet.sh up` from the launcher). Konqueror 3.5.8
renders `search.retronet` with no proxy; Kopete 0.12.7 (on the CD1 install)
auto-signs in as UIN 17900 and shows HiveBot by name from the server-side roster.
The x11warp slirp NIC runs `restrict=on`, so the guest has no route off the box.
pf carries the two `em1` pass rules; the KWallet wizard must be finished with the
wallet UNCHECKED or Kopete forgets its password.

## Printing to hpm477

PC-BSD prints to the museum's HP Color LaserJet M477 (`hpm477`, `10.99.0.50`)
since 2026-12-24, through the CUPS 1.3.7 that it came with:

```
lpadmin -p hpm477 -E -v socket://10.99.0.50:9100 -D "HP Color LaserJet M477" \
  -P /usr/local/share/ppd/HP/HP_Color_LaserJet_CM1015-ps.ppd.gz -o PageSize=A4
lpadmin -d hpm477
```

- The driver is HP's own PostScript PPD for the CM1015, a small colour printer of
  the same kind. Name the file with `-P`: `lpinfo -m` reads all 14 000 PPDs on
  the disk and does not come back in two minutes.
- `/usr/bin/lp`, `lpr`, `lpq` and `lprm` are links to the CUPS commands in
  `/usr/local/bin`. The BSD originals look for `lpd`, which does not run here;
  they are kept as `*.bsd`.

**From the desktop:** Ctrl-P in Konqueror, KWrite or another KDE program, then
**Print**; the printer is already chosen. The Apple home page came out in colour
in 28 s.

**Before a recapture,** look at the picture. Ctrl-F1 and Ctrl-F2 do not switch
desktops here: they type into the Konsole. HiveBot can open a chat window at any
time. A click on the Konsole's taskbar button repaints a stained window.

## Checkpoint

Re-baked 2026-09-03 (phase 3, retronet) on a sandbox clone with the station
launcher's device set (no cdrom; e1000 SLIRP NIC `restrict=on` with the :6079
forward; e1000 on tap `pcbsdrn0`): `savevm golden` on `disk.qcow2` — VM_SIZE
**305 MiB**, VM_CLOCK 0:11:39; one `loadvm golden` restore proven pixel-identical,
HiveBot online in Kopete's list after the restore, and the X TCP display answers
`XQueryPointer` = (470,690). Scene: Kopete contact list top-left, Konsole focused
(keyboard surface), pointer at (470,690). (Phase 2 golden 296 MiB; phase 1, relative
PS/2, no NIC: 388 MiB.)
**Recaptured 2026-12-23** (`checkpoint-guard`): Konqueror starts on
`http://search.retronet/` (it was `www.pcbsd.org`, which the museum web does not
have); lock, switch user and new session are off through
`[KDE Action Restrictions][$i]` in `/usr/local/share/config/kdeglobals` (the one in
the user's home was not enough); `AutoLoginAgain=true` in `kdmrc`, so Log Out comes
back to the desktop and not to a password.
Fixture: KDE 3.5.8 desktop, user `visitor` autologged in via KDM
(`AutoLoginEnable=true` in `/usr/local/share/config/kdm/kdmrc`), **Konsole focused
with an empty `%` prompt** (keyboard surface, window at 176..846 x 108..608),
pointer parked at (450,680) on clear desktop, KTip and Konsole tips off,
`~/.kde/Autostart/noblank.sh` runs `xset s off -dpms`, `kdesktoprc` ScreenSaver
disabled. Power-on to first desktop: ~5 min including the one-time Display
Settings wizard (vesa 1024x768x24 autodetected; its "Apply" test fails, "Skip"
keeps the working default). Pointer: **relative PS/2 only** — a usb-tablet was tried and FreeBSD 6.3's X
never moves on it, so it is not in the device set; X acceleration
makes 1 unit ≈ 3.5 px under KDE (≈2 px in the installer). Timezone was left at the
installer default (America/Los_Angeles); NTP and usage statistics unchecked.

## Exec channel

`labctl exec pcbsd "<cmd>"`: a root `/bin/sh` on `10.99.0.29:7788`, `exec_kind: sh_tcp`
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)).
`scripts/build-guests/pcbsd/enable-exec.sh` puts it into the live station from a
transfer CD and leaves the picture as it was. It asks for root's password in `ROOT_PW`.

- An inetd with this one line, `/etc/inetd.khexec`, started from `/etc/rc.local`.
  PC-BSD's own `inetd.conf` stays off.
- pf needs no new rule: the retronet pair on `em1` already lets it in.
- The Konsole belongs to `visitor`, so root logs in on the second text console
  (Ctrl-Alt-F2). The desktop is on the **fifth** (Alt-F5), not the ninth.
- KDE asks what to do with any CD it sees. The script stops `hald-addon-storage`
  while the CD is in.
- A cold boot answers on the channel some minutes before the desktop is up.

## Fax

(408) 555-0108 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`cuad0`). efax-gtk as a Linux program: the menu, Internet, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`.
