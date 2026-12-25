# Emulator isolation

An emulator does not run as labhost's root. It runs as its own numeric
user, without capabilities, in its own view of the file system and its own
network namespace. `kh-emu-run` does that: the launcher (still root) puts it in
front of the emulator's command line, and it turns itself into the confined
emulator. The PID the launcher sees is the emulator's, so pidfiles, idle pause,
`/proc/<pid>/exe` checks and the cgroup work as before.

`make station-registry-check` refuses a station that starts its emulator any
other way. It reads the box-local `registry/local.isolation-pending.txt` for the
stations being moved; that list only shrinks.

## Put a station on it

| Launcher | Change |
|---|---|
| own `qemu-streamhost.sh` | `nohup kh-emu-run <id> -- qemu-system-… \` in front of the unchanged QEMU line |
| generic QEMU emitter | `"--isolated"` right after `--tile <id>` in `runtime.qemu.emitArgs`, then regenerate |
| shared MAME, VICE or FS-UAE launcher | `SH_EMU_ISOLATION=1` in the `station.env.fixture` |
| another emulator | `kh-emu-run --work --export fb.shm --export ctl.sock … <id> -- <emulator> …`; `mame-native/x11-runtime.sh` is the example |
| a criu restore | rights are part of the image: `criu-confine.py` and `nextstep/x11-runtime.sh` ([`nextstep.md`](../guests/nextstep.md)) |
| a whole userland | the systemd-nspawn form with `--private-users` (`medley`, `perq`) |

Then remove the station's line from the box-local list, and on a clone check
screen, keys, pointer, sound, Restore, and the network if it has one.
`kh-emu-run --explain …` prints what the emulator would get, and starts nothing.

## What the emulator gets

* **User:** 400000 + slot (from `SH_PORT=54nnn`, or `--slot` for a clone). No
  capabilities, `no_new_privs`, and a list of allowed system calls.
* **Files:** `/usr` read-only, a private `/tmp`, and what its command line names
  below the media directories (`MEDIA_ROOTS` in `kh_emu/plan.py`): QEMU's disks
  writable, everything else read-only, a qcow2's backing files included (bases kept elsewhere: `BASE_IMAGES` in
  `kh_emu/qcow2.py`). Nothing
  else of `/data`, `/etc` or `/root` exists for it.
* **Owners on disk do not change.** The files are shown through an id-mapped
  mount, so checkpoint-guard, backups and an unconfined start use the same files.
* **Network:** its own namespace with only a loopback. A tap is opened by the
  runner and handed over; `hostfwd=` and TCP monitors on 127.0.0.1 are served by
  a small relay; a forward added later over QMP (`hostfwd_add`) needs its port as
  `--forward PORT`. `--reach PORT` is the other direction: that port of labhost's
  loopback, and nothing else, answers on the emulator's own.
* **A tap opened by name** (MAME, es40): `kh-emu-netns up` before the station's
  `rn-tapnet.sh` makes a namespace with a tap that belongs to the emulator's uid,
  bridged to a veth on labhost; `--netns NAME --dev /dev/net/tun` starts the
  emulator in it. `--netns` alone joins any other named namespace (`amigaos35`).
* **Pseudo-terminals** (`--pty`) are the emulator's own instance. Root's tools
  open them as `/proc/<pid>/root/dev/pts/N`.
* **QEMU's sockets and logs** are opened by the runner under their usual names.
* **Devices:** `/dev/kvm` when the command line asks for KVM; others by `--dev`.

It refuses what cannot be confined: `-virtfs`, a user network without
`restrict=on` (unless `--reach`), `guestfwd=`, a chardev that dials out, disks by URL.

## Cost

None that can be measured, and that is a requirement: measure a change to the
runner against the same clone started without it, in A/B/A order. Two things
that did cost, and must stay as they are:

* A condition on `ioctl` in the system call filter costs each KVM exit about
  1 µs, so a KVM machine's `ioctl` is allowed without one.
* A refused `NETLINK_KOBJECT_UEVENT` socket makes SDL set its joysticks up again
  on every input poll, so that one netlink protocol is allowed.

Starting takes about 0.2 s longer.

## Emulators that write files

`--work` gives the emulator `<station>/emu`, made afresh by the launcher at each
start and seen by it as the station directory. Root's tools keep reading the
station directory: `--export NAME` links the emulator's own `NAME` there.

* `--ro PATH`: also visible, read-only (checkpoints). `--rw FILE`: also writable
  (the sound FIFO). To capture a MAME or VICE checkpoint, start a clone with the
  `sta` directory as `--rw`.
* `--scratch FILE`: the emulator writes to a private copy, new at each start.
* A read-only directory needs one owner, or files readable by all.

## Tools and a confined emulator

* It cannot open a path that a tool names. Hand it the open file over QMP
  (`add-fd`, then `/dev/fdset/N`): `labqmp.screendump`, `fb-wait.py` and
  `guest-cd.py` do that. `screendump /some/path` by hand fails with "Read-only
  file system"; use `labctl shot`.
* The framebuffer file is a new one at each start, so the daemon restarts with
  the emulator. The station's unit does that already.
* A start that fails: read the station's `qemu.log` or `mame.log`. For a system
  call that is missing from the list, start a clone with `KH_EMU_SECCOMP=log`,
  read the number in `journalctl -k`, and add it to `kh_emu/seccomp.py`.

## Going back

Remove the one line or word from the launcher or the registry row, deploy, and
restart the station. Nothing on disk has to be changed back.
