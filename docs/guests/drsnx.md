# ICL DRS/NX 7 (`drsnx`)

ICL's Unix System V Release 4.2 for its Intel servers, with ICL's own desktop. Slot 155, UDP 54155, KVM.

## Emulator

LEMU's `isapc` with a Pentium, an ET4000 and a WD8003, from `/opt/qemu-museum-14`, with `-accel kvm,lenient-msrs=on`. The disk needs `cmd-during-drq=on` and its own geometry, 1015/16/63.

## Disk

| File | Bytes | SHA-256 |
|---|---|---|
| `assets/drsnx/drsnx-base.qcow2` | 292 159 488 | `8ead7b1f3a8a238aadde8b7ddf467b9ec062df0fc8ec94c1967347fb58818507` |
| `stations/drsnx/disk.qcow2`, an overlay with the checkpoint | | changes in use |

The installed disk of tenox.pdp-11.ru, which Jonni fetched by hand: that site and its mirrors refuse automatic downloads. Not in the repo and not ours to pass on.

Changed on it:

* The idle loop of the kernel spun. At `d00bd512` in memory `74 d3` became `74 07`, and `d00bd528` in the padding holds `f4 eb c9`: halt, then back into the loop. Two places on the disk. 100 % of a core became 6.5 %.
* `/etc/hosts` has `10.99.0.1 gateway`, and `.olinitrc` of the user `owner` runs `xhost +gateway`. Without the name the X server hangs in a reverse lookup when the pointer connects.
* The keyboard is American: five lines of `/usr/lib/keyboard/keys` (the British ones are in `keys.uk-museum`) for the console, and `.Xmodmap-us`, run by `.olinitrc`, for the X server.
* `.olinitrc` also puts the wave of ICL's login screen, `/usr/X/lib/pixmaps/usl128.xpm`, on the desktop.

## Checkpoint

Log in as `owner`: the name, Enter, the password, Enter; Tab does not go to the password. Then as `owner`: `xtetris -geometry +20+300`, `oclock -geometry 140x140+850+570`, `xv -geometry +350+100 /usr/lib/X11/images/tallship.gif`. It was taken on the development Mac without a network back end of QEMU's own (`slirp`) in the machine: a checkpoint with one refuses to load where the station has a tap, and `netdev_del` does not remove it. The Mac ran the network in a second QEMU, joined over a UDP socket.

Empty the ARP table before saving: `arp -d 10.99.0.1; arp -d 10.99.0.2` in the background, some seconds after the last command. `arp -a` hangs in a name lookup. One checkpoint kept the Mac's address for `10.99.0.1`: after a reset the answers went to nobody, the daemon's connections to the X server broke off half made, and the X server then ran in a circle, deaf to mouse and keys until the station was started anew.

## Network

Address `10.99.0.47/24`, static, no default route, resolver `10.99.0.2`. Tap `drsnxrn0` on `vmbr-rn`, made and guarded by `rn-tapnet.sh up` from the launcher.
The real MAC is box-local, `RN_DRSNX_MAC` in `registry/local.env`; it is in the checkpoint. The station is on the retronet for its
commands only: no browser, ICQ client or print queue is in the checkpoint yet, so the registry names no plane. ICQ number 15500 is reserved for it.

## Commands

`labctl exec drsnx "<cmd>"` is a root `/bin/sh` behind the guest's inetd, [`sh_tcp`](../lab/EXEC-CHANNEL-SPEC.md), port 7788.

## Things to know

* The Adaptec card is left out of the machine: QEMU cannot save it.
* The pointer is moved by the X server (`x11warp`), the buttons go through the PS/2 mouse.
* While a button is down the motion is relative (`SH_X11WARP_GRAB=relative`): the window manager grabs the X server for the length of a drag, and warps wait until it ends. The mouse is exactly 1:1 at acceleration 1/1.

## Measured

On labhost in the museum network, one core and nice 19, 2026-12-29: restore into a new process, pointer 20 to 70 ms on the screen, idle 4 to 5 % of a core, under 1 % when paused. `exec-accept.sh drsnx` passed. Ten resets out of ten with the mouse and keys in use: commands, pointer and keys came back. The X server accepts labhost because the session runs `xhost +gateway`, and `gateway` is 10.99.0.1 in the guest's `/etc/hosts`.

KVM took over from TCG on 2026-12-29 with the same checkpoint. On clones, TCG then KVM: a counting loop in `awk` 3.60 s and 0.16 s,
`cat` of many files 20.7 s and 15.1 s, 12.8 MB raw from the disk 5.8 s and 3.4 s, idle 3 to 4 % and 1.8 %. `xtetris` plays at the same speed.

An X server moves the ET4000's 64K segment every few lines, some 1000 times for a newly raised window. Under KVM each move was a
change of KVM's memory slots, which also drops the mappings of all guest memory. `/opt/qemu-museum-14` keeps one fixed slot on a
second mapping of the video memory and moves only that mapping. `x11perf`, version 13 then 14, ms: 100x100 rectangle 3.3 and 0.21,
500x500 rectangle 15.5 and 1.1, scroll 100x100 22.7 and 0.52, scroll 500x500 46 and 3.6, a character 0.0148 and 0.0036. The
picture stays the same as the X server's own dump of it. Before, a background window dragged by its title for less than 1.5 s was
raised but not moved, because mwm saw the press only after the release. Now 0.6 s is enough. A drag of 0.3 s still only raises
it, as it did under TCG.

## A connection given up makes the X server deaf

A connection request reaches the X server while the machine stands still (paused, or in a restore), and the caller has given up by
the time the machine goes on: the X server then stops listening on port 6000 for good and takes a whole core. The picture stands
still, mouse and keys do nothing, the commands time out. Only a reset or a new start helps. On a clone this happened in 5 of 11
stops of five seconds with a daemon that gave up after one second.

`streamhost` since `296fec54c` waits ten seconds of the machine's running time, and without a limit while it knows the machine is
paused: 0 of 19. So `labctl reset` is safe also when the pointer has no connection, for example after a visitor has shut the machine
down from the desktop. On 2026-12-30 such a reset had frozen the station for half an hour.

The launcher starts the machine without `-S`, because the daemon did not know of that pause. Anything else that connects to port
6000 has to wait out a pause, too. The Atari TT's UNIX (`ataritt`) does not have the fault: four of four given-up requests did no harm.
