# ultra40: facts for release notes

**What changed for visitors:** the Sun Ultra 40 of 2006, the sibling of the Ultra 45 with an AMD processor. The same Solaris 10 and Java Desktop System, but
StarOffice opens in about five seconds where the Ultra 45 needs about a minute. The screen is 1920x1200.

**Under the hood:** the museum's common QEMU with KVM. While it was built we found and corrected a fault in our own Solaris pointer driver that
corrupted the kernel's memory.

The same fault froze the Ultra 20 (`solaris`) when a visitor logged out of its desktop. It has the corrected driver since 29 December 2026.
