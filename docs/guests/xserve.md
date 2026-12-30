# xserve guest

An Apple Xserve G4 with Mac OS X Server 10.5 Leopard (9A581) on QEMU `mac99` under TCG.

- Slot / UDP: `243` / `54243`
- Machine: `-machine mac99,via=pmu -cpu 7455 -m 1536`, 1680x1050x32, renamed `RackMac1,2` by the `boot-command`
- Input: USB keyboard of the machine; `usb-tablet`, absolute, corrected by the daemon
- Network: a `sungem` card on the retronet; web, iChat and printing, and what may pass: [`STATION-xserve.md`](../lab/retronet/STATION-xserve.md)
- Sound: none
- Reset: `loadvm golden`; checkpoint in `disk.qcow2`
- Binary: `/opt/qemu-g4cube`, the package of [g4cube](g4cube.md)
- Account: `guest/xserve`; visitors need no password

In the 3D hall it is an Xserve G4 with an Xserve RAID on it, model `xserveg4`. The lamps of the RAID show the machine's own load:
[`HQ-LIVE-PARTS.md`](../lab/HQ-LIVE-PARTS.md). The Intel Xserve beside it is [xserve2008](xserve2008.md).

## Why the machine is renamed

QEMU calls its Mac `PowerMac3,1` at 450 MHz. The installer of 10.5 wants 867 MHz and a model on its list. The `boot-command` writes
`RackMac1,2` into the device tree before it starts the system. It matters only for a cold boot; the checkpoint has it already.

## The pointer

Leopard maps the middle 85 per cent of the tablet onto the whole screen. The daemon sends `0.85 x + 126` and `0.85 y + 79`
(`SH_CURSOR_SCALE`, `SH_CURSOR_OFF_X`, `SH_CURSOR_OFF_Y`).

## The disk

Installed by hand from the retail DVD in the Standard configuration, without the network. **The disk is licensed software and is
private to the box.** The station folder is `0700` and the disk `0600`, both root's. Never copy it to a sandbox, a media store or
another station.

Riverside Print Studio is invented: four people and the groups design, office, pressroom and workgroup. Server Admin
and Workgroup Manager are signed in as `operator`, who may administer AFP, SMB and iChat, watch iCal, Open Directory and Web, and
edit the four people. The desktop belongs to the administrator, but `sudo`, `su` and the setuid bit of ARDAgent are off.
**Never sign a program in as the administrator in a checkpoint**: Workgroup Manager would let a visitor change that password.
Server Preferences works only for the administrator, so it is not in the Dock.

The disk carries one local change to the server administration module. A disk built anew needs it before it is opened to visitors:
see `LOCAL-CHANGES.md` in the station folder.

## What does not work

- iCal Server does not start; the reason was not looked for. Group wikis are off.
- Stopping or starting AFP works, but Server Admin times out with error -1 and the light follows minutes later.
- In Workgroup Manager the list of groups takes about 2 minutes, and choosing a group took about 8.
- New User in Workgroup Manager is refused to the operator.
- A warm restart from the guest hangs on `mac99`; use Restore.
- `hwmond` is unloaded: it found no sensors and crashed in a loop.
- The guest clock stands still while the station is paused.

## Speed

These figures are of the earlier checkpoint at 1024x768, measured on the box on 2026-12-27 at a host load of 8 to 10, in per cent of one core: opening scene 31 to 44 once settled, one core in full
for the first minutes of use. Memory 0.6 to 1.1 GB. Restore under 2 s. Safari and Terminal run without a window in the checkpoint, because their
first start takes 30 s and more. Choosing a person in Workgroup Manager takes 30 to 60 s.

Server Admin shows a busy wheel that never stops, and drawing it costs about a quarter of a core. So Workgroup Manager covers it in the
checkpoint. The checkpoint is taken after 03:20 guest time, past the nightly maintenance of 03:15.

On an Apple silicon Mac, one run each, at 1680x1050: idle 16 per cent of a core with the wheel covered, 23 with it in view. At 1024x768 it was
19 with the wheel in view. A restore takes 0.5 s.
