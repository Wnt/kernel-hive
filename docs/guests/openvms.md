# OpenVMS x86-64 9.2 DECwindows

Status: DECwindows production recipe. Public ID `openvms`, slot 84, UDP
54084, binding order 37, bring-up order 33.

## Media and provenance

The OpenVMS guest is VSI OpenVMS x86-64 V9.2-3 from the 2026 Community
Package. The source archive is private lab media and is never committed or
served:

- `/data/gallery-guests/OpenVMS/community_2026.zip`
- SHA-256
  `ceae51ded68e96861e7211b30ef837e8d101eb5d3a3ddb78c13d5d7619ddfb83`
- builder: `scripts/build-guests/tiles/openvms.sh`
- output: `openvms-community.qcow2` plus snapshot-capable
  `OVMF_VARS.qcow2`

Credentials are referenced only as `guest/openvms`; their values do not belong
in Git, screenshots, serial logs, or build output.

The X server guest is an overlay on the pinned Debian bridge seed:

```sh
scripts/build-guests/lib/bridge-base.sh
scripts/build-guests/stages/openvms-decwindows-bridge.sh
```

The second builder installs only Xorg/Xinit and X11 utilities, installs the
tracked `bridge-launch.sh` and `bridge-xserverrc`, proves that TCP X11 listens,
and emits
`/data/gallery-guests/OpenVMS/openvms-decwindows-bridge.qcow2`. The backing
file `/data/vms/bridge/bridge-base.qcow2` remains frozen. The OpenVMS builder
invokes this bridge builder as its final stage, so the normal `build-all.sh`
OpenVMS row produces the complete three-disk station.

## Two-VM display architecture

One station is intentionally two independent QEMU processes:

1. The captured bridge is Debian, 768 MiB, one vCPU, standard VGA, QEMU D-Bus
   display, E1000, and `usb-tablet`. Its root client only disables blanking,
   paints a background, and sleeps. It runs no Linux window manager or display
   manager.
2. OpenVMS is the X client, using the proven vendor device set: q35, KVM,
   8 GiB, two vCPUs, OVMF, ICH9/AHCI DKA0, E1000, and COM1. Its VGA device is
   not captured.

The bridge starts Xorg as:

```sh
/usr/lib/xorg/Xorg -listen tcp -ac
```

QEMU exposes bridge TCP 6000 only as
`tcp:127.0.0.1:6610-:6000`. OpenVMS has a separate SLIRP network and reaches
the host loopback listener at `10.0.2.2:6610`. There is no tap, socket LAN, or
relay. `-ac` is safe only behind this host-loopback NAT boundary and must never
be exposed on a public address.

Streamhost captures the bridge's 1024x768 D-Bus scanout. Keyboard and
absolute coordinates enter that QEMU; the bridge's USB tablet gives identity
mapping with scale 1 and zero offsets.

## DECwindows fixture and pre-connect capture

`streamhost/stations/openvms/DECW_FIXTURE.COM` is copied into the OpenVMS system
disk during the clone-only capture. It creates display 610:

```text
SET DISPLAY/CREATE/NODE=10.0.2.2/TRANSPORT=TCPIP/SERVER=610/SCREEN=0
```

X11 adds 6000 to the server number, producing destination port 6610. That
address and port is the only thing the OpenVMS guest can dial: its user-mode
network ends in a namespace with nothing but a loopback, whose port 6610 is
`kh-emu-run --reach 6610`, the way to the bridge's Xorg. The
procedure launches OpenVMS's `DECW$MWM`, `VUE$MASTER`, Calculator, Clock,
Notepad (an empty page to type on) and a positioned DECterm. VUE supplies the visible
FileView desktop; its Utilities menu has the Bitmap editor. DECpaint cannot run here: it
wants an 8-bit PseudoColor display and says "Visual Not Supported" on the bridge's 24-bit one.

The image contains the byte-identical procedure under its original
lab name, `SYS$MANAGER:LEANX_FIXTURE.COM`; `DECW_FIXTURE.COM` is the stable repository and
future-capture name.

The snapshot `leanx-preconnect` must be taken while:

- OpenVMS is booted and logged in;
- DECwindows base services are available;
- the tracked command procedure exists and is executing its initial `WAIT`;
- `SET DISPLAY` has not run and no live X socket exists.

A reproducible capture uses copies of both OpenVMS qcow2 files in a guarded
`/data/vms/sandbox/openvms-<unique>/` namespace:

1. Boot the exact OpenVMS device set from its existing logged-in checkpoint.
2. Create `SYS$LOGIN:DECW_FIXTURE.COM` from the tracked file without printing
   credentials or command history into host logs.
3. Start it in the foreground and pause in its initial wait.
4. Save `leanx-preconnect` across the system disk and writable OVMF varstore.
5. Fully stop that clone and verify the snapshot with a fresh QEMU process,
   never a warm `loadvm`.

Both qcow2 files are required because VMState spans the system disk and OVMF
varstore. The production launcher refuses to start if `leanx-preconnect` is
absent.

To change the procedure without a new boot (done 2026-12-26 for Notepad): copy both files,
start only the OpenVMS QEMU from the old snapshot, without the bridge. The session waits on
the **VGA console**, not on the serial port, so type with `qmp-type.py`: Ctrl-Y stops the
procedure, `CREATE` writes the new one, `@` starts it. Stop the machine about one second
later, inside the first `WAIT`, and `savevm leanx-preconnect`. Backups of the older pair:
`*.bak-20261226-era-apps` in the station directory.

## Launch and reset

`streamhost/stations/openvms/qemu-streamhost.sh` is the production dual-VM
launcher. A pidfile-owned supervisor starts the bridge, gates on the private
X11 listener, restores a fresh OpenVMS QEMU from `leanx-preconnect`, and owns
both child QEMUs. Terminating the recorded supervisor reaps both children.
The captured bridge QMP socket remains the conventional station path
`qmp.sock`; OpenVMS control uses `openvms-qmp.sock`.

Warm `loadvm` is unusable after the desktop has connected: it restores dead
X sockets and stale SLIRP state. The only supported visitor reset is:

```sh
systemctl restart streamhost@openvms
```

`SH_RESET_MODE=restart` is emitted into `station.env`. `labctl gen` records that
observed mode and `labctl reset openvms` maps it to the same cold service
restart. The restart creates a fresh bridge Xorg process, a fresh OpenVMS
SLIRP process, restores the pre-connect snapshot, and replays every fixture
connection.

## Idle pause

streamhost stops an unwatched station through `qmp.sock`, and that is the bridge alone. Until 2026-12-30
the OpenVMS QEMU therefore ran day and night, at about 16 % of a core. Now
[`pause-follow.py`](../../streamhost/stations/openvms/pause-follow.py), started by the supervisor, has its own
monitor on the bridge (`bridge-events.sock`) and stops and continues OpenVMS with it, 2-3 ms later. It
follows `labctl` too. Every 5 s it compares the two machines and repairs a difference; when it ends, it leaves
OpenVMS running, and the supervisor starts it again.

Both machines must stop together: the X connections run between them, and with both clocks standing neither
side sees a timeout. The guest's clock stands for the length of the pause and goes on from there. It is wrong
anyway: every start restores 28 July 2026. Do not set it to today's date. The community licences end on
31 January 2027 by the guest's clock.

## Exec

`labctl exec openvms '<DCL command>'` (`exec_kind` `ssh_vms`) runs one DCL command as SYSTEM over the guest's own
sshd, `127.0.0.1:17705` on labhost, with labhost's guest key. That sshd returns 0 for every command, so
`SYS$MANAGER:KH_EXEC.COM` prints `$STATUS` after the output and
[`vmsexec.py`](../../scripts/labctl.d/vmsexec.py) makes the exit code of it: an odd status is a success, 0; an even one gives its low
byte, and stderr has the whole status. `LOGOUT` ends the session, which is a channel fault (125).

Two things about that sshd: it drops output that is on its way when the client's input ends, so the client keeps its input
open; and a subshell of `PIPE` ends the output, so the command's output goes to a file first.

[`enable-exec.sh`](../../scripts/build-guests/openvms-exec/enable-exec.sh) puts both files into a copy of the two disks and
leaves the machine stopped inside the procedure's first `WAIT`, ready for `savevm leanx-preconnect`. Do not
send anything to `serial.sock` meanwhile: the VGA console stopped answering after that, the one time it was tried.

## Acceptance and rollback

Promotion is gated in a unique production-mirror clone before any live file is
changed. Framebuffer acceptance requires:

- DECterm at a DCL `$` prompt plus Clock, Calculator, Notepad and FileView;
- keyboard echo visible in DECterm;
- cursor-local changes at 20%, 50%, and 80% of both axes;
- a dirty marker removed by a cold restart, with all apps remapped;
- a browser-decoded UI frame matching the captured bridge QMP frame.

Save PPM and PNG evidence beneath the clone's `evidence/` directory. After a
green clone, back up the whole live station directory and
`registry/stations/openvms.json` to a timestamped rollback directory before
installing the three qcow2 artifacts and generated runtime files.

If any live framebuffer, keyboard, pointer, or reset check fails, stop only
`streamhost@openvms`, restore that backup, regenerate the registry and labctl
matrix, and restart the old service. No other station shares the disks, sockets,
ports, or processes.
