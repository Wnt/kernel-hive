# beos: facts for release notes

**What changed for visitors:** BeOS R5 is as quick as it was famous for being. Listing every file of the system takes 0.2 seconds
where it took 16. It has sound for the first time, and NetPositive opens Be's own tour of the BeOS.

**Under the hood:** the machine moved from software emulation to KVM. BeOS writes to a register of the first Pentium that KVM
does not have, so QEMU now ignores that write for this machine only. Its disk driver uses DMA only when it finds the
disk already set up for it, in a mode it knows; a cold start now does that before the first instruction. An idle
BeOS takes 4 to 5 % of a processor core instead of 30 %.

The sound had a simple cause: QEMU's AC97 card held its interrupt line up when the guest left one status bit alone, and
BeOS drowned in interrupts at its first note. Eight lines in QEMU mend it.

The pointer now moves with the hand. Until now it stood still and jumped when the hand stopped, and a window dragged by its
tab did the same.

Links: https://kernelhive.madekivi.fi/os/beos
