# Atari TT030 with Atari System V (`ataritt`)

Atari's Unix System V Release 4 on the TT030, on the large black and white screen, 1280x960. Slot 156, UDP 54156, TCG.

## Emulator

LEMU's `ataritt`, a 68030 with 64 MB, TOS 3.06 (`tos306us.img`) and a Riebl network card at `0x10000`. `asv.nvram` keeps the memory of the TT's clock chip.

The branch `museum` needs the patch *hw/m68k/atari: MFP: no timer for a channel that is pending*. Unix leaves an interrupt of the MFP's timer D pending and masked, and QEMU set the timer again and again for it: 40 % of a core idle on Linux, 1.5 % with the patch.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/ataritt/ataritt-base.qcow2` | 916 062 208 | `740aae3d9cc03d7761aae2bbe6b28bd215485432ac89702bd86d34f15c7eeb1a` |
| `stations/ataritt/disk.qcow2`, an overlay with the checkpoint | | changes in use |

Atari System V UE12, already installed: archive.org item `atari_system_v_ue12_hatari`, a package for the emulator Hatari made from a disk of Tenox's site. Not in the repo and not ours to pass on.

Changed on it: the password of root, and the kernel, built again with the driver of the network card (`buildsys`). `rc.inet` gives the address as a number, since a name waits for a resolver that is not up yet.

## Checkpoint

Log in as `root`; `mwm`, the WISh2 desktop, a terminal, `xclock` and `xcalc` are started. It was taken on the development Mac without a network back end of QEMU's own (`slirp`) in the machine: a checkpoint with one refuses to load where the station has a tap, and `netdev_del` does not remove it. The Mac ran the network in a second QEMU, joined over a UDP socket.

## Network

Address `10.99.0.48/24`, static, no default route, resolver `10.99.0.2`. Tap `atarittrn0` on `vmbr-rn`, made and guarded by `rn-tapnet.sh up` from the launcher.
The real MAC is box-local, `RN_ATARITT_MAC` in `registry/local.env`; it is in the checkpoint. The station is on the retronet for its
commands only: no browser, ICQ client or print queue is in the checkpoint yet, so the registry names no plane. ICQ number 15600 is reserved for it.

## Commands

`labctl exec ataritt "<cmd>"` is a root `/bin/sh` behind the guest's inetd, [`sh_tcp`](../lab/EXEC-CHANNEL-SPEC.md), port 7788.

## Things to know

* When the screen says `Boot:`, type `hd(0,0)unix`.
* The clock is two years ahead.
* Mosaic 2.7 is in `/usr/local/bin`, not started and not tried on the retronet.

## Dragging

mwm grabs the X server for a move, so a drag is relative (`SH_X11WARP_GRAB=relative`). The launcher has
`seamless=off`: with the IKBD's absolute pointer present QEMU's D-Bus refuses relative motion. The checkpoint
loads with either value.

## Measured

On labhost in the museum network with /opt/qemu-museum-6, one core and nice 19, 2026-12-29: restore, three of three pointer targets exact, pointer 25 to 93 ms on the screen, idle 10 % of a core. In a Linux container on the development Mac: 40 % idle before the emulator was corrected, 1.4 to 1.9 % after.
