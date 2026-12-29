# The exec channel: what every station's `labctl exec` must do

The contract for running a command inside a guest without its keyboard, mouse or
screen. [`LABCTL.md`](LABCTL.md) says how to use the channel; this page says what a new
one must satisfy, how to choose it, and when a station goes without. Rule 16 of
[`AGENTS.md`](../../AGENTS.md) is the reason it exists.

## 1. Behaviour

| | Requirement |
|---|---|
| B1 | `labctl exec <station> "<cmd>"` prints the command's output and exits with the **guest's** exit code. stderr is captured too where the guest's shell can (COMMAND.COM cannot). |
| B2 | A fault of the channel is never mistaken for a result: `124` = no exit in time, `125` = the command did not run or its result is unknown, with the reason on stderr. |
| B3 | Calls are independent. A bare `exit 3`, a `cd`, a syntax error or a child left in the background affects neither the next call nor the end of this one. stdin is empty. |
| B4 | It runs as the guest's administrator, unless the station's notes say why not. |
| B5 | Quotes and `$` arrive as written. At least 1,000 characters in, 16 KB out. |
| B6 | It is invisible: no window, no focus change, no line on a console, no login record a visitor sees. The picture before and after is the same. |
| B7 | It works after `labctl reset`, after the idle pause, and after a cold boot, with no hand step. The listener is running inside the checkpoint **and** in the guest's own startup. |
| B8 | It takes nothing from the exhibit: not the device set, not the serial line of the telephone exchange, not the pointer agent's connection, not a visitor's memory or CPU while idle. |

## 2. Safety

The museum is public and a visitor may be root in the machine next door.

| | Requirement |
|---|---|
| S1 | **Only labhost can open it.** Allowed ways in, best first: a unix socket (serial line, QEMU guest agent); a loopback `hostfwd=tcp:127.0.0.1:…` on a `restrict=on` SLIRP card; the guest's own retronet address. |
| S2 | On the retronet the port is `22`, `23`, `7777` or `7788`, and `retronet-fw` closes them between stations (nft bridge table `kh_exec`); a station does not start without the rule. A channel on any other port must first be added there. |
| S3 | The channel gives the guest no new way **out**: no default route, no new card, no hole in the station's `RN-IN` chain. labhost dials; the guest replies. |
| S4 | A secret per station, root-only inside the guest, and in the box-side `registry/local.env` (`EXEC_TOKEN_<ID>`). Never in the repository, a log or a picture. It is the second lock: a visitor who is root in the guest can read it, so S1 and S2 may not depend on it. |
| S5 | Nothing in the website, the serving plane or the daemon can reach it. `labctl` on labhost, as root, is the only client. |
| S6 | Do not turn on a guest's other services to get this one. |
| S7 | A walk-in clone gets no forward and no address on the retronet bridge from it. |

A command runs in the machine a visitor may be using. Look first (`labctl who`,
`labctl health`), and never leave files, windows or settings behind.

## 3. Choosing the kind

| Guest | Kind | Guest side |
|---|---|---|
| UNIX with inetd and a network card | `sh_tcp` | [`kh-exec.sh`](../../streamhost/guest-agents/unix-inetd/README.md) on port 7788. The default for new work. |
| Windows NT, 2000, XP, 9x | `warpd_e` | [`warpnet.c`](retronet/EXEC-CHANNEL.md) on port 7788 |
| The same, with its network closed to labhost | `warpd_com` | the same agent built for COM1, whose host end is `<dir>/com1.sock` (`proliant380`) |
| Guest with QEMU's guest agent | `qga` | virtio-serial, no network |
| Guest with a current sshd | `ssh` | the shared guest key |
| OpenVMS | `ssh_vms` | the same, and `KH_EXEC.COM` for `$STATUS` ([`vmsexec.py`](../../scripts/labctl.d/vmsexec.py)) |
| IRIX in Iris | `iris_serial` | IRIX's own getty on the console line, which Iris serves in the container's network namespace ([`irisexec.py`](../../scripts/labctl.d/irisexec.py)) |
| A login on QEMU's serial line, no password | `serial_login` | the same client on `<dir>/serial.sock` (HP-UX, `c3700`) |
| No network, but a free serial line | `serial_sh` | a root `/bin/sh` that the guest's startup keeps on COM1; `-serial unix:<dir>/serial.sock` in the launcher ([`serialsh.py`](../../scripts/labctl.d/serialsh.py)) |
| A simulator's terminal multiplexer | `dz_sh` | a login on a second line, from inside the container's network namespace ([`dzsh.py`](../../scripts/labctl.d/dzsh.py)) |
| The same, where a login is wanted | `serial_getty`, `serialcon_e` | a getty |
| `telnet_*`, `serial_*` already in service | leave as is | a working channel is not converted |

A station with a live `/dev/tty` emulator host (`ssh` with `bridge_key`) reaches the
Linux **around** the emulator, not the exhibit. Its notes must say so.

## 4. Acceptance

The installation runs in a **clone**, never on the station that visitors see:

1. A copy of the disk, the live command line and device set, and the guest's own address in a
   network namespace of its own, where labhost's address answers and the retronet's servers
   are silent. The tap has the bridge's MAC: the checkpoint's ARP cache knows it by that.
2. Install, compare the picture with the one before, capture with the **network cards' links
   up**. A guest that was captured with a link down has a dead card after every restore.
3. A new process on the new disk: the channel answers after at least five restores, at
   different times after the restore, the picture is the old one, and
   `scripts/dev/pointer-delay.py` is no worse than it was before the installation.
4. A cold boot (B7), once.

Then the finished disk goes to the museum in one short swap, when `kh-viewers` says `free`,
with the old disk kept beside it. `scripts/dev/exec-accept.sh <station>` is the last look, on
the live station: B1 to B3, B5 and B6, the same after a reset (B7), that another address on
the bridge cannot connect (S1, S2), and the pointer. The registry declares `exec_kind` only
for a station that passed.

## 5. When a station goes without

Any one of these is enough. Write the reason in the station's `notes`.

- The system has no command interpreter that returns text (Mac OS 9, Palm OS, GEOS).
- It runs one program at a time, so an agent would replace the exhibit (MS-DOS, CP/M,
  the home computers).
- The only way in needs a new device, and the cold boot it forces costs more than the
  channel gives.
- The exhibit is a terminal or a simulator with its own operator console.

A note that starts with `No exec because` is a decision. `Exec: prepared` and `Exec: not built yet` are
open work.
