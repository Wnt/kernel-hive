# os2warp: facts for release notes

**What changed for visitors:** OS/2 Warp answers faster. A full listing of the disk takes about a second where it took eight.
Its browser now opens IBM's own front page of May 1998.

**Under the hood:** the machine moved from software emulation to KVM. Our notes had said for months that OS/2 does not
run on KVM. The emulator handed KVM the timer's interrupt line in the wrong state, so the clock of a restored machine never
ticked. One patch to QEMU mends it.

Links: https://kernelhive.madekivi.fi/os/os2warp
