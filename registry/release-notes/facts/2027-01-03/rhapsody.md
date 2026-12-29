# rhapsody: facts for release notes

**What changed for visitors:** Rhapsody, Apple's 1998 preview of what became Mac OS X, is much quicker. TextEdit opens in
1.3 seconds where it took 9.5. The start state is the same: OmniWeb on Apple's page of May 1998.

**Under the hood:** the machine moved from software emulation to KVM, and its disk to DMA. A calculation loop went from
2.38 s to 0.19 s and 20 MB from the disk from 9.64 s to 0.26 s, on two copies side by side. Two things had stood in the way.
KVM's own interrupt controller loses the disk's interrupts with this kernel, so QEMU's patched one is used. And Apple's disk
driver uses DMA only when the BIOS has set the controller's bus-master bit, which QEMU's BIOS leaves clear.

Links: https://kernelhive.madekivi.fi/os/rhapsody
