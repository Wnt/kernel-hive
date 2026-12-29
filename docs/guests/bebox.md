# BeBox with BeOS 1.1d7 (`bebox`)

The two-processor BeBox with an early developers' release of its system, at 1024x768. Slot 158, UDP 54158, TCG.

## Emulator

LEMU's `bebox`, two PowerPC 603 and 32 MB, a Cirrus GD5434 and an NE2000. `slice=1000` is how long one processor runs before the other gets its turn. The boot flash is read-only. The branch `museum` halts the machine in the idle loop of BeOS, a branch to itself.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/bebox/bebox-base.qcow2` | 32 440 320 | `493fb3c0cd8c3bf6661bfbed284759fb2e9c7ee0ab6a0238ad7cbb04f4be609d` |
| `stations/bebox/disk.qcow2`, an overlay with the checkpoint | | changes in use |

Our own installation from the CD, archive.org item `be-os-1-1d-7`. Not in the repo and not ours to pass on. Changed on it: the screen mode, Mouse Speed at *Slow* (one count is one pixel there, exactly), the address, and `/system/khserial`, started by the `UserBootscript`: a root shell on the first serial line.

## Checkpoint

From the bare desktop: the folder `apps`, `Mandelbrot`, `Clock` and `Pulse`, whose window is called *CPU Monitor*. That window is active, or the first click on its buttons would only raise it. It was taken on the development Mac without a network back end of QEMU's own (`slirp`) in the machine: a checkpoint with one refuses to load where the station has a tap, and `netdev_del` does not remove it. The Mac ran the network in a second QEMU, joined over a UDP socket.

## Network

Address `10.99.0.3/24`, static, no default route, resolver `10.99.0.2`. Tap `beboxrn0` on `vmbr-rn`, made and guarded by `rn-tapnet.sh up` from the launcher.
The real MAC is box-local, `RN_BEBOX_MAC` in `registry/local.env`; it is in the checkpoint. The station is on the retronet for its
commands only: no browser, ICQ client or print queue is in the checkpoint yet, so the registry names no plane. ICQ number 15800 is reserved for it.

## Commands

A root shell is on `serial.sock`, for one user at a time. The serial device of BeOS can be opened only once. Output sometimes arrives in the wrong order, in pieces of 16 characters: write to a file, send it and compare its `cksum`. `labctl exec` has no kind for this shell yet.

## Things to know

* `kh-ptr` runs with `move-step=80`. A motion of 86 has the byte `0xAA` in it, which is what a PS/2 mouse says when it has just been plugged in, and BeOS drops the packet.
* The buttons 1 and 2 of the CPU Monitor switch the processors off. With both off the machine stops, as the real one did; a reset brings it back.

## Measured

On labhost in the museum network, 2026-12-29: restore, eight of eight pointer targets exact, pointer 17 to 118 ms on the screen, idle 42 to 57 % of a core with the CPU Monitor open.

Paused it takes 1 %. That needs `/opt/qemu-museum-7` or later: before it the timer that switches between the two processors went on waking a stopped machine 4,000 times a second.

The checkpoint needs `/opt/qemu-museum-8`. Earlier builds did not save the colours of the Cirrus board's pointer, and the white hand came back black.
