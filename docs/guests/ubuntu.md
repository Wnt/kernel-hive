# ubuntu guest — Ubuntu 4.10 Warty Warthog, the first Ubuntu

Status: **LIVE** (Tier 1, host-native, KVM), integrated 2026-09-03 in a parallel
wave ([`lab/UBUNTU-WAVE.md`](../lab/UBUNTU-WAVE.md)).

## What it is

Ubuntu 4.10 "Warty Warthog", released October 2004, is the first Ubuntu — a
Debian snapshot with GNOME 2.8 as its single desktop, shipped as a **live CD**
that also doubled as the installer. This station runs the live session
itself, not an install: there is no persistent filesystem, and every reset
returns to the same instant on the desktop.

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `ubuntu`
- Display name: **Ubuntu 4.10 Warty Warthog**
- Reserved slot / UDP port / VMID label: `183` / `54183` / `183`
- Archetype: `beige-tower-crt`; era year **2004**, lineage Linux (Debian)
- Upstream: `warty-release-live-i386.iso`,
  <http://old-releases.ubuntu.com/releases/4.10/>, **674,152,448 bytes**,
  SHA-256
  `189746859b539c37d978b107589610aa49a7415f7c089d22667867a918591013`
  (recorded in `/data/assets-staging/ubuntu/MANIFEST.sha256`; installed to
  `/data/gallery-guests/Ubuntu/warty-release-live-i386.iso`).

### Media: the live CD is the OS

There is no install step. The builder writes the ISO alongside an otherwise
**empty 1G qcow2** (`ubuntu.qcow2`) that exists purely as the vmstate carrier
for the golden snapshot — the live session's kernel treats it as scratch, not
a boot device. `-boot order=d` boots the ISO every time; the qcow2 only ever
holds a `savevm` snapshot, never guest-written files.

| property | value |
|---|---|
| ISO | `warty-release-live-i386.iso`, 674,152,448 bytes |
| Builder | `scripts/build-guests/tiles/ubuntu.sh` |
| Builder output | `/data/gallery-guests/Ubuntu/warty-release-live-i386.iso` + `/data/gallery-guests/Ubuntu/ubuntu.qcow2` (empty 1G vmstate carrier) |
| Runtime path | `/data/vms/streamhost/stations/ubuntu/` (QMP, reset-hmp, pid); the disk stays under `gallery-guests` like `redstar2` |

## Device set

`streamhost/stations/ubuntu/qemu-streamhost.sh` is deployed **verbatim**:

```
qemu-system-x86_64 -nodefaults -enable-kvm -machine pc-i440fx-11.0,acpi=off \
  -cpu host -m 512 -smp 1 -rtc base=localtime \
  -drive file=ubuntu.qcow2,format=qcow2,if=ide,index=0 \
  -drive file=<ISO>,format=raw,if=ide,index=2,media=cdrom,readonly=on \
  -boot order=d \
  -vga std -usb -device usb-tablet \
  -netdev tap,id=n0,ifname=ubunturn0,script=no,downscript=no \
    -device rtl8139,netdev=n0,mac="$RN_UBUNTU_MAC" \
  -display dbus,p2p=on
```

**One NIC, no audio device.** The audio half is deliberate, not an oversight: raced on
three sandbox rigs, `-device AC97` together with ACPI enabled hangs the
2.6.8 live boot at ~12% of the usplash bar (150 s, no framebuffer change,
reproduced under both `-cpu host` and `-cpu Nehalem,kvm=off`). Dropping the
ACPI+AC97 combination — `acpi=off` and no audio device at all — boots clean
to the desktop in ~90 s. The split (whether AC97 alone or ACPI alone is the
actual culprit) was not tested; not needed to ship.

The station was **air-gapped** (`-nodefaults`, zero NICs) until **2026-09-03**,
when it joined the retronet's web and ICQ planes. It now carries exactly one
`rtl8139` on the persistent tap `ubunturn0`, enslaved to `vmbr-rn` and armed by
`streamhost/stations/ubuntu/rn-tapnet.sh up` (called from the launcher before
QEMU, fail-closed). DHCP-reserved **10.99.0.30/24**, DNS `10.99.0.2`, **no
default route**; guard chain `UBUNTURN-IN`, scoped to the guest IP *and* MAC.
The MAC lives in gitignored `registry/local.env` `RN_UBUNTU_MAC`; the committed
launcher carries the placeholder and reads the real value at boot. Full
as-built: [`../lab/retronet/STATION-ubuntu.md`](../lab/retronet/STATION-ubuntu.md).

- **Pointer**: motion through the guest X server; the `usb-tablet` carries the
  buttons. See *Pointer status* below.
- **Screen**: `-vga std` (Bochs VGA BIOS), XFree86 comes up at **640x480**
  (vesa, no DDC).
- **Exec channel**: `labctl exec ubuntu "<cmd>"`, see *Exec channel* below.

## Host-native capture path

**Tier 1**, direct-QEMU, KVM-accelerated. The guest's framebuffer is captured
straight off QEMU's dbus display and input goes straight in through QMP — no
kiosk, bridge or second VM in the path.

## Checkpoint

The live golden is the **2026-12-23 visitor-check recapture**, taken from the
print golden below. It adds the X forwarder above, kills `xscreensaver` (a
restore moves the clock, and the saver then greeted the visitor with a black
screen; it also makes *Computer > Lock screen* do nothing instead of asking for
a password nobody has), and sets Gaim's `away_when_idle` to 0 (a restore opened
the "Sorry, I ran out for a bit!" window). Its base is the **2026-12-20 print recapture**
(`checkpoint-guard recapture ubuntu`, VM_SIZE 307 MiB, VM_CLOCK
0000:27:11.167): the retronet session below plus the CUPS repair and the `M477`
queue of [Printing to hpm477](#printing-to-hpm477), captured live from the
restored retronet golden, so everything below still holds. The guard's byte
copy of the previous image is
`/data/gallery-guests/Ubuntu/ubuntu.qcow2.cpg-bak-20261220T131210Z`.

The session it descends from is the **retronet** one, baked 2026-09-03 on
`/data/vms/sandbox/ubuntu-rn/bake/` from a **cold** boot (a copy of
`ubuntu.qcow2` with the previous snapshot deleted, so the new NIC's MAC lands in
the device vmstate — `loadvm` would have restored the old, NIC-less machine):

- Reached the GNOME 2.8 desktop unattended in **58.9 s** with the NIC attached
  (`fb-wait.py --settle 15`), and `dhclient` had already leased an address by
  then. Login user is **`warty`**.
- Idle prep: `xset s off`, **`xset m 1 1`** (load-bearing for the pointer — see
  below), `gnome-screensaver-command -d`.
- Scene: the **Gaim 1.0 Buddy List** open and signed in as UIN `18300`, with
  **HiveBot** and the retronet fleet listed by name; **Firefox 0.9 closed**, its
  globe on the top GNOME panel; terminal closed; no dialogs.
- Snapshot `golden`, saved via the HMP socket (`savevm golden`). It was
  **re-baked 2026-09-03 09:49** on `/data/vms/sandbox/ubuntu-recon/bake/` to load
  Gaim's `autorecon` plugin, so a reset re-signs-in by itself
  ([STATION-ubuntu.md §Reset and reconnect](../lab/retronet/STATION-ubuntu.md#reset-and-reconnect)):
  **VM_SIZE = 307 MiB, VM_CLOCK = 0000:14:58.326** (`qemu-img snapshot -l`).
  The pre-autorecon golden (VM_CLOCK 0000:11:25.966) and the air-gapped golden
  were each **retired by the coordinator after their replacement passed its live
  proof** (rule 6); there is no file-level rollback — see
  [STATION-ubuntu.md §Rollback](../lab/retronet/STATION-ubuntu.md#rollback).
- **Restore-proven**: killed the bake clone by pidfile, relaunched with
  `-loadvm golden -S`, QMP `cont`, `fb-wait.py --settle 4 --timeout 60` landed
  on the identical scene in **4.1 s**. Both planes survived the restore with no
  nudge and no re-login: HiveBot **replied in the frame** to a message sent
  after the restore, and Firefox loaded a second corpus page.
- Staged at `/data/gallery-guests/Ubuntu/ubuntu.qcow2`; the air-gapped golden
  (VM_SIZE 255 MiB, VM_CLOCK 0000:05:55.667 — the 2026-09-03 02:19 bake) was
  kept as `ubuntu.qcow2.bak-pre-rn` until the retronet golden's live proof, then
  retired.
- Reset mode: `loadvm`, fixture in `streamhost/stations/ubuntu/station.env.fixture`
  (`SH_RESET_MODE=loadvm`, `SH_GOLDEN_SNAPSHOT=golden`,
  `SH_RESET_MONITOR=.../reset-hmp.sock`).

## Pointer status

**Absolute through the guest's own X server (x11warp), proven on the
framebuffer 2026-12-23.** The usb-tablet cannot aim on this guest: Linux 2.6.8's
`mousedev` turns its positions into deltas that drift away from the client. With
the scale that should cancel the 1024x768 default (`SH_CURSOR_SCALE=0.625`) and
X acceleration off, a glide of 12-pixel steps still ended in the top right
corner. `dbus-rel` is refused by QEMU while a tablet is present. So the daemon
warps the pointer over the retronet bridge (`SH_X11WARP_DISPLAY=10.99.0.30:0`)
and the tablet only carries the buttons.

X runs with `-nolisten tcp`, so the golden carries `~warty/.xfwd.py`
([`xfwd.py`](../../scripts/build-guests/assets/ubuntu/xfwd.py)), which forwards
port 6000 to `/tmp/.X11-unix/X0` for `10.99.0.1` only, and `xhost +local:`.
Start both again before any re-bake from a cold boot:
`xhost +local:; (setsid python .xfwd.py >/dev/null 2>&1 </dev/null &)`.

## Exec channel

`exec_kind: sh_tcp` on `10.99.0.30:7788`
([`EXEC-CHANNEL-SPEC.md`](../lab/EXEC-CHANNEL-SPEC.md)). The live CD has no inetd, so
[`kh-listen.py`](../../streamhost/guest-agents/unix-inetd/kh-listen.py) takes its place:
it answers `10.99.0.1` only and starts one `kh-exec` per call.

**It does not survive a cold boot, and it cannot**: the system is the CD, and
`/usr/local/sbin` is in memory. Like the X forwarder it lives in the checkpoint. After
a cold boot, run
[`enable-exec.sh`](../../scripts/build-guests/ubuntu/enable-exec.sh) again before the
recapture. The script types one line at text console 3, where the live CD keeps a
root shell, and does the rest over the network. The desktop is not touched.

Rehearsed on a clone booted from the ISO, 2026-12-29 (QEMU 11.2, TCG): output, exit
codes, stderr, quoting, a background child, empty stdin, 1,000 characters in, 20 KB out,
60 calls in 3 s, a wrong token refused, and the picture identical. A checkpoint
taken there and restored in a new QEMU answered in 1 s with the same picture.

## Rollback

The launcher, ISO and `ubuntu.qcow2` are one set — a `loadvm` reset or a
recapture must keep them matched, and since 2026-09-03 that set includes the
retronet NIC: restoring a disk without also reverting the launcher leaves a
vmstate whose rtl8139 the device set no longer provides. Backups:

| Backup | What |
|---|---|
| `/data/gallery-guests/Ubuntu/ubuntu.qcow2.bak-pre-golden` | the builder's pristine empty carrier, no snapshot |

## Printing to hpm477

The station prints to [`hpm477`](hpm477.md), the museum's emulated HP Color
LaserJet Pro MFP M477fdw, at **10.99.0.50** on the retronet: queue **`M477`**,
the default printer, **raw socket 9100**
(`socket://10.99.0.50:9100`), driver **HP Color LaserJet 4600
Foomatic/Postscript** from the CD (colour PostScript with a PJL header the
M477 accepts), A4. gedit, Firefox (`lpr`) and `lp` print to it with no further
choice; **System > Printing > M477** shows the queue.

**Why it needs a script.** As shipped, this live CD cannot print at all: every
job to a queue with a driver fails with "Unable to convert file 0 to printable
format". cupsd 1.1.20 reads `/etc/cups` twice (`rewinddir` between `*.types`
and `*.convs`), and on the CD's mini_fo overlay root the second pass returns
nothing, so no conversion rule loads. The repair copies `/etc/cups` to a RAM
disk, bind-mounts the copy over `/etc/cups`, sets `MaxLogSize 0` (this cupsd
cannot rotate its own log and stops logging at 1 MB), restarts cupsd by pid
and adds the queue. Everything lives in the session's RAM, so the queue
**is part of the `golden` checkpoint** — a reset restores it, and a cold boot
of the ISO loses it.

**Recipe** — [`scripts/build-guests/assets/ubuntu/hive-printer.sh`](../../scripts/build-guests/assets/ubuntu/hive-printer.sh)
(from the hw-emu S7 M1 proof). There was no exec channel then and there is no route to labhost, so it
was typed in: Alt+F2 `gnome-terminal`, then a `cat > /tmp/hp.sh <<'KHEOF'`
heredoc of the script with comment lines stripped (the file holds no tab and
no backslash for that reason), then `sh /tmp/hp.sh 10.99.0.50`. Check the
result (`lpstat -v` must name `socket://10.99.0.50:9100`), `rm /tmp/hp.sh`,
`exit` the terminal so the scene is the Buddy List again, then
`ssh lab 'checkpoint-guard recapture ubuntu'`. The script is idempotent (the
repair is skipped when already done, the queue is rewritten).

Typing traps, all seen 2026-12-20:

- **Type into the live station with `scripts/dev/station-drive.py`, not
  `qmp-type.py`.** `qmp-type.py` beside the running daemon lost the Shift on a
  few capitals in 2.3 kB (`$URI` arrived as `$uRI`, `$P` as `$p`): the queue
  came up with an empty device URI while the script still printed OK. The
  daemon's paced pipeline (`station-drive.py ... -- type "..."`) typed every
  later command exactly. On a sandbox clone with no daemon, `qmp-type.py
  --raw` typed the whole heredoc correctly. Check `md5sum /tmp/hp.sh` or
  `lpstat -v` before trusting a typed run.
- **Gaim takes the keyboard focus about a minute after every restore**: its
  auto-away opens a "Slightly less boring default" away dialog (the guest's
  idle clock jumps on `loadvm`), and a Run dialog opened before it loses its
  keys to it. Wait for that dialog, click **I'm Back!**, then type. This
  predates the print plane (seen on the 2026-09-03 golden too).
- **On a slirp clone** there is no ICQ server, so Gaim's `autorecon` keeps
  re-opening its Login window with the same effect: `killall gaim` from Alt+F2
  first. `guestfwd=tcp:10.99.0.50:9100-cmd:nc 10.99.0.50 9100` (with
  `net=10.99.0.0/24`) sends a clone's job to the real printer from labhost.

**Proof, 2026-12-20:** clone — the CUPS test page (`lp
/usr/share/cups/data/testprint.ps`) landed in hpm477's bin, a colour PostScript
Level 3 page naming "HP Color LaserJet MFP M477fdw". Live — the same page from
the live session (bin page 22), then `checkpoint-guard recapture ubuntu`
(new `golden` VM_CLOCK 0000:27:11.167, restore-proven SSIM 1.0); after a
`labctl reset`, System > Printing showed **M477 Ready**, and a test page from
the restored session printed (bin page 35).

## Operator notes

- `kbd`: **Alt+F2** opens GNOME 2.8's Run Application dialog.
- `kbd_reset`: **Escape** closes it.
- `audio_trigger`: none (no audio device on this station).
- **Exec channel**: `sh_tcp`, see *Exec channel*. The station is
  **not** air-gapped any more: it is on the retronet (10.99.0.30) and reaches
  the gateway CT and nothing else. To push a file into it, serve the file from
  CT 951 and `wget` it in the guest; the guard chain blocks every flow toward
  labhost.
- **Gaim 1.0 is configured by file, not by GUI**: `~/.gaim/accounts.xml`,
  protocol `prpl-oscar`, an all-numeric name puts it in ICQ mode. See
  [`../lab/retronet/STATION-ubuntu.md`](../lab/retronet/STATION-ubuntu.md).

## Known gaps / next

- **1024x768 not attempted.** Ships at 640x480; a future stream can resize X
  from a terminal (Alt+F2 → `gnome-terminal`) and restart X
  (Ctrl-Alt-Backspace), which per the ledger should also resolve the pointer
  scale mismatch.
- **Pointer scale is a daemon-side correction** (`SH_CURSOR_SCALE=0.625`), not
  a guest fix — see *Pointer status* above.
- **No audio** by design — AC97 together with ACPI hangs the live boot; not
  revisited since dropping it is sufficient to ship. The network is no longer a
  gap: the station joined the retronet on 2026-09-03.

## Fax

(408) 555-0112 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1 (`ttyS0`). efax-gtk 2: Applications, Internet, Fax. It answers
by itself and opens a fax in a window. Installed with `scripts/phone/kit/` on 2026-12-24; the
settings are in `/etc/museumfax`. 

HiveBot opens a chat window about a minute after a reset, and the window takes the keyboard:
type into a terminal only after that, or the text goes to the chat.

After the checkpoint was moved to a device set with the modem, the rtl8139's receive ring was
stuck. `ifconfig eth0 down; ifconfig eth0 up` in the guest and then `stop` and `cont` on the
monitor cleared it. No default route is right here.
