# g4cube guest

A Power Mac G4 Cube with Mac OS X 10.1 (5G64) on QEMU `mac99` under TCG.

- Slot / UDP: `235` / `54235`
- Machine: `-M mac99,via=cuda -cpu g4 -m 512`, 1024x768x32, `sungem` network card on the retronet ([STATION-g4cube](../lab/retronet/STATION-g4cube.md))
- Input: ADB keyboard; absolute pointer through `kh-ramabs` (`layout=point16be`)
- Sound: `screamer` (qemu-patches 0022) to the D-Bus display
- Reset: `loadvm golden`; checkpoint in `disk.qcow2`
- Binary: `/opt/qemu-museum-13` ([MUSEUM-QEMU](../lab/MUSEUM-QEMU.md)), firmware from `/opt/qemu-g4cube-24`
- Account: `Visitor`, no password (`guest/g4cube`)
- State: open to visitors since 27 December 2026, `/os/g4cube`. `/posters/g4cube/desktop.webp` is the picture of
  the screen, `machine.webp` that of the whole machine

## Sound chip and firmware

The checkpoint holds the state of the `screamer` sound chip and the size of the ROM, so `-L` stays on
`/opt/qemu-g4cube-24/share/qemu`, whose `openbios-ppc` (mcayland/qemu `screamer-v10.2.0`) tells the guest about the chip.

## Why via=cuda

`macos9` and `macosx` run `via=pmu` with a USB mouse or tablet. Mac OS X 10.1 moved the arrow with neither; it takes
keyboard and mouse from the ADB of the CUDA.

## The pointer address is bound to the checkpoint

IOHIDSystem keeps the arrow as two big-endian int16 (x, y). In this checkpoint they are at guest-physical
`0x016734f0` (`0x016724f0` before the network card was added); the launcher holds the address. **A new checkpoint needs a new search**: place the arrow at several known
points, `pmemsave` the memory each time and keep the addresses that hold the point every time. Several addresses
follow the arrow and are only copies, among them the constant `0x1a8b4a4`: writing there moves nothing. Test each one with
`kh-ramabs`, which verifies it at connect.

## The checkpoint

Installed from the retail CD, build 5G64, with the drivers and languages that are not needed left out. Set by hand:
automatic login, Sleep and screen saver Never, software update manual, the Dock's programs, one Finder window on
Applications in icon view, a synthesised prelude in iTunes. Internet Explorer and Fire were put first in the Dock when the
network came. The prelude is an AIFF file:
iTunes decodes an MP3 ahead as fast as it can, which held a whole core of labhost. The guest clock runs on virtual time, so it stands still
while the station is paused.

## Commands: `labctl exec g4cube "<cmd>"`

`sh_tcp` on port 7788, for labhost only and behind the station's token (`EXEC_TOKEN_G4CUBE`). It runs `/bin/sh` as
`visitor`; there is no root channel. The agent is one perl process that lives in the checkpoint and is on no disk, so a cold
boot loses it. To put it into a new checkpoint, on a clone that has its address:
`QMP=… PTR=… scripts/build-guests/g4cube-exec/enable-exec.sh 10.99.0.211` in the clone's network namespace, then cut the
link (`set_link rn0 off`) and `savevm golden`. The clone needs something that answers DHCP. The memory stays that of the
same boot, so the pointer address stays too.

## What does not work

- No 3D acceleration, so nothing that needs OpenGL hardware.
- iMovie opens its start panel only: there is no camera and no footage.
- A CD changed at runtime goes unnoticed; the guest must be started again.
- A warm restart from the guest is not trusted on `mac99`; use Restore.

## Sound and load as a station

The audiodev carries `nsamples=960,timer-period=2500`, as in [FreeDOS](freedos.md). With the D-Bus
default the song ran at half speed: after 45 s iTunes showed 0:20, and a visitor's browser got 22 s of
sound with a hole after almost every packet. With these values 60 s of playing gave 59 s of sound and no
hole between packets.

Measured on 2026-12-27 with one viewer, at a host load of 4 to 7, in per cent of one core: desktop 12 to
15, the song 53 to 64, a program opening or the iTunes visualizer about 108. The visualizer draws 3 to 4
pictures a second by iTunes' own counter, and the song keeps time beside it. Without a viewer the station
pauses after about 65 s and takes nothing; a song goes on from the same place when the next viewer comes.
