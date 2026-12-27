# g4cube guest

A Power Mac G4 Cube with Mac OS X 10.1 (5G64) on QEMU `mac99` under TCG.

- Slot / UDP: `235` / `54235`
- Machine: `-M mac99,via=cuda -cpu g4 -m 512`, 1024x768x32, no network card
- Input: ADB keyboard; absolute pointer through `kh-ramabs` (`layout=point16be`)
- Sound: `screamer` (qemu-patches 0022) to the D-Bus display
- Reset: `loadvm golden`; checkpoint in `disk.qcow2`
- Binary: `/opt/qemu-g4cube`; builder `scripts/build-guests/tiles/g4cube.sh`
- Account: `Visitor`, no password (`guest/g4cube`)
- State: hidden, `/os/g4cube`. To open it, remove `listing` from the registry row and make the screen picture
  (`aqua.webp`) the poster's `desktop.webp`

## Why its own binary

`/opt/qemu-ppc-fast` (`macosx`, `macos9`) has no `screamer`, and the checkpoint holds the state of that device.
Neither binary restores the other's checkpoint. Patches: `0007`, `0013`, `0015` to `0020`, `0022`, `0023`, and
`openbios-ppc` of mcayland/qemu `screamer-v10.2.0`, which tells the guest about the sound chip.

## Why via=cuda

`macos9` and `macosx` run `via=pmu` with a USB mouse or tablet. Mac OS X 10.1 moved the arrow with neither; it takes
keyboard and mouse from the ADB of the CUDA.

## The pointer address is bound to the checkpoint

IOHIDSystem keeps the arrow as two big-endian int16 (x, y). In this checkpoint they are at guest-physical
`0x016724f0`; the launcher holds the address. **A new checkpoint needs a new search**: place the arrow at several known
points, `pmemsave` the memory each time and keep the addresses that hold the point every time. Several addresses
follow the arrow and are only copies, among them the constant `0x1a8b4a4`: writing there moves nothing. Test each one with
`kh-ramabs`, which verifies it at connect.

## The checkpoint

Installed from the retail CD, build 5G64, with the drivers and languages that are not needed left out. Set by hand:
automatic login, Sleep and screen saver Never, software update manual, the Dock's programs, one Finder window on
Applications in icon view, a synthesised prelude in iTunes. The prelude is an AIFF file:
iTunes decodes an MP3 ahead as fast as it can, which held a whole core of labhost. The guest clock runs on virtual time, so it stands still
while the station is paused.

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

Measured on 2026-12-27 with one viewer, at a host load of 5 to 7, in per cent of one core: desktop 12 to
15, the song 53 to 64, a program opening about 107.
