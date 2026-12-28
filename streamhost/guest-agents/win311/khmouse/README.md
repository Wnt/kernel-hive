# khmouse.drv: an absolute mouse for Windows 3.1x under QEMU

A Windows 3.1x mouse driver of about 900 bytes. It takes the place of `MOUSE.DRV`.

- **Interrupt:** the PC's own PS/2 mouse, IRQ 12.
- **Position and buttons:** the VMware mouse at I/O port 5658h, which every QEMU
  PC with `vmport` on already has. No device is added, so the checkpoint's device
  set stays the same.
- **Station side:** `SH_POINTER=abs`. QEMU sends absolute events to the VMware
  mouse from the moment the driver turns it on, and a `loadvm` restores that too.

## Why

The first pointer here was a program, `KHPTR.EXE` (`../agent.c`), which read the
position from COM1 and called `SetCursorPos`. Windows 3.x runs a program only when
the one in front lets go of the processor. Paintbrush follows the button in a loop
of its own, so a whole stroke left two dots. A driver reports from the interrupt,
so the pointer moves whatever Windows is doing. Button and position also come in
one packet now, so no button has to wait for the pointer.

## What to know before a change

- Movements that waited together are told as one, the newest. Telling each cost so
  much time that Paintbrush could not follow 250 movements a second.
- **`SH_ABS_PACE_MS=20` belongs to it.** Under TCG a movement costs this guest several
  milliseconds: three interrupts through the VMM and a redrawn pointer. At 60 a
  second Paintbrush draws a clean circle; at 100 it no longer gets a turn and the
  circle has corners. The daemon keeps the newest position and sends 50 a second.
- The PS/2 commands go through the BIOS (INT 15h, C2xx). It wants a handler before
  it turns the mouse on; ours is a bare `retf`, as interrupt 74h is hooked.
- `option modname=MOUSE`: USER looks the driver up by that name.
- Without a VMware mouse the driver does nothing, and Windows has no pointer.

## Install

    WATCOM=/opt/watcom ./build.sh khmouse.drv      # Open Watcom 1.9

It lies on the disk as `C:\WINDOWS\SYSTEM\MOUSE.DRV`, and Microsoft's as `MOUSE.OLD`
beside it. `scripts/build-guests/tiles/win311.sh` puts it on a new disk. On the
station, `install.py win311 khmouse.drv` leaves Windows, types the file into DEBUG at the DOS prompt and
starts the machine again; then `checkpoint-guard recapture win311`.
