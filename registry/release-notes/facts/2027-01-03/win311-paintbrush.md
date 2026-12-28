# win311: facts for release notes

**What changed for visitors:** one can draw in Paintbrush on Windows for Workgroups 3.11. Before, a whole stroke left only two dots. The pointer
also follows the hand better everywhere else, and a click no longer waits for it.

**Under the hood:** the pointer was moved by a small program, and Windows 3.11 runs a program only when the one in front lets it. Paintbrush does not
while the button is down. Now a mouse driver of 944 bytes, written for the museum, reads QEMU's VMware mouse from the mouse interrupt.
