# os2warp: facts for release notes

**What changed for visitors:** OS/2 Warp answers faster. A full listing of the disk takes about a second where it took eight.
The screen is larger, 1280 by 1024 where it was 1024 by 768, and the outline of a window you drag stays with the pointer.
Its browser now opens IBM's own front page of May 1998.

**Under the hood:** the machine moved from software emulation to KVM. Our notes had said for months that OS/2 does not
run on KVM. The emulator handed KVM the timer's interrupt line in the wrong state, so the clock of a restored machine never
ticked. One patch to QEMU mends it.
IBM's display driver has room for 64 screen modes and falls over the 65th. The emulator's graphics card offers 69 with the
memory that the larger screen needs, so this one machine has a card that keeps quiet about seventeen of them.
OS/2 moves the outline of a dragged window when the mouse interrupts it. Here a program inside the machine
sets the pointer, and no mouse was heard, so the outline waited up to half a second. Now the mouse twitches one step right and one
back with every position.

Links: https://kernelhive.madekivi.fi/os/os2warp
