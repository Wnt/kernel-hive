# Compaq ProLiant DL380 (`proliant380`)

Windows 2000 Server SP4 as a domain controller, `ALDDC01` of `aldermoor.local`, with the invented company Aldermoor
Instruments in Active Directory: 67 people in eight departments, groups, 36 computer accounts and an empty folder, Visitors.
Slot 253, UDP 54253. **Hidden** (`listing.state`): it streams at `/os/proliant380` and is in no list.

QEMU emulates a generic PC (i440FX, Pentium III, 512 MB, IDE, Cirrus 5446, rtl8139), **not** the DL380: no Smart Array, no
ATI Rage, no Remote Insight. The poster says so.

## Source

| File | From | SHA-256 |
|---|---|---|
| `2003-08_X09-76804_X09-64523_ZRMSSEL_EN.7z`, 449 058 304 bytes | archive.org, item `X09-76804` | `b7b3473f57ca372c86459ea3efb6d98008abf081bdc13eac01f76b7eaebeee4e` |
| the ISO made of its raw image | `tiles/proliant380.sh` | `73bca3a1da6fad9940900f9ff87586c56af963b4611cfbb1658cc8c7a9a71cb5` |

A volume licence disc: Setup asked for no product key. The licence is the operator's matter. Nothing of it is in the repo.
Recipe: `scripts/build-guests/tiles/proliant380.sh`, with `assets/proliant380/`; the header says what is by hand.

## Network: the retronet

Since 27 December 2026 the machine is on the retronet at `10.99.0.210`: the museum's web in Internet Explorer, the printer `hpm477` and ICQ.
It has its own DNS for `aldermoor.local` and asks the gateway for every other name, and an IPsec policy lets it talk to the gateway and the printer
only: [`STATION-proliant380.md`](../lab/retronet/STATION-proliant380.md). DHCP Server is not installed.

Signing in from the station `win2000` would still need a hole in that policy, DNS for `aldermoor.local`, a computer account,
clocks less than five minutes apart and a new checkpoint of `win2000`. Not done.

## Clock

`-rtc base=2001-03-16T10:00:00,clock=vm`. The clock is part of the checkpoint and stands still while the station is paused, so the
directory, the Kerberos tickets and the clock always agree. Do not change it to `base=localtime`: Windows would then jump by decades and passwords and tickets expire.

## Checkpoint

(The checkpoint before the retronet. The new one is made as in `STATION-proliant380.md`.) Captured on 26 December 2026 on labhost, KVM, `/opt/qemu-station` 11.0.2, with the station's own launcher. Cold boot, then
`PREP.CMD` from a CD (deletes `C:\KHIVE`, which held the rendered password, sets the dates of the sample files, removes the dialler
icon), disc out, console maximised, tree opened at *People*, columns widened, pointer parked at 700,560, `savevm golden`.

Recapture with `checkpoint-guard recapture proliant380`. For a cold boot, take the `-loadvm` out of a sandbox copy of the launcher: the
sign-in is automatic and the console opens by itself.

| Measured on labhost | |
|---|---|
| Disk with the checkpoint | 601 MB (4 GB virtual); the memory part is 146 MB |
| Cold boot to the open console | less than 84 s |
| `savevm` / `loadvm` | 0.7 s / 0.4 to 0.5 s |
| Resident memory | 590 MB |
| CPU, idle with the console open | 4.5 % of one core |

Proven on the framebuffer: right-click on *Visitors* in the tree and double-click on a row of the list hit their targets; the user Vera
Visitor was made with the wizard and its properties opened; after `loadvm golden` *Visitors* was empty. After a restore a new user signed
in to `\\alddc01.aldermoor.local\Public` with its full name; the security log says `Authentication Package: Kerberos` (events 672, 673, 540).

## Event log and restarts

During the installation, on another computer without KVM, the machine restarted a few times by itself; the cause was not found. The
finished system's log has no event 6008 (unexpected shutdown), and there is no memory dump. A watch of 49 minutes on the
installing computer (QEMU 11.2, no KVM) and runs of 16 and 8 minutes on labhost showed no restart. No longer test was made.

Known and harmless in the log: w32time 62 (no outside time source), Netlogon 5781 and DNS 4004 while the directory starts,
Disk 34 and NTDS 1094 (a domain controller turns the write cache off). "At least one service failed" is silenced by
`NoPopupsOnBoot`; the one Service Control Manager error in the log is Messenger 2119, once, before the promotion.

`assets/proliant380/EVENTS.VBS` prints every error and warning: put it on a CD with `guest-cd.py` in a clone and run
`cscript //nologo D:\EVENTS.VBS` with the exec channel. Take the disc out before a recapture.

## Exec

`labctl exec proliant380 "<cmd>"` runs one `cmd.exe` line as Administrator and returns its output and code. The guest's network is
closed to labhost on purpose, so the agent is on the serial line: `C:\WINNT\WARPCOM1.EXE`, which is
[`warpnet.c`](../../streamhost/guest-agents/win9x/warpnet.c) built with `make win9x-exec-com`, holds COM1, whose host end is `com1.sock`.
It starts with every sign-in (`HKLM\...\Run`, `WarpCom`). Nothing else can open COM1 while it runs. Output is cut at 16 KB.

[`enable-exec.sh`](../../scripts/build-guests/proliant380-exec/enable-exec.sh) puts it into a clone. In a clone without a server the
messenger leaves a notice in the tray within seconds if its connection is refused: drop its packets to port 5190 instead
of refusing them, and save the checkpoint as soon as the script is done.
