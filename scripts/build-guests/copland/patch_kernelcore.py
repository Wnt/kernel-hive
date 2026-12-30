#!/usr/bin/env python3
"""patch_kernelcore.py IMG : in-place patches to D11E4 KernelCore and _eSysError (file size, catalog and dates untouched).

nub   InitLLNubExceptionHandling turns the low-level debugger nub on, so any
      unhandled exception in an application stops the whole machine, waiting
      for a second Mac on the modem port. Start with it off: the kernel then
      terminates the crashed application, as documented for "no debugger".
idle  IdleTask is a busy counter loop. Use the 604e's own power-saving mode
      (MSR[POW]) so that an idle guest lets the host CPU sleep.
"""
import struct, sys
W = lambda *w: struct.pack('>%dI' % len(w), *w)
P = {
 'nub': (W(0x8062f47c, 0x38800001, 0x98830000), W(0x8062f47c, 0x38800000, 0x98830000)),
 # ConfigureLowLevelNub (KernelDebugUtil 'LNUB'): drivers switch it back on during boot
 'nubcfg': (W(0x7c641910, 0x80a2f47c, 0x98650000), W(0x38600000, 0x80a2f47c, 0x98650000)),
 # _eSysError (own library): prints "not yet implemented" and loops for ever, which
 # hangs every cooperative application. Trap instead: the application is closed.
 'syserror': (W(0x48000139, 0x80410014, 0x4bffffec, 0x38210040), W(0x48000139, 0x80410014, 0x00000000, 0x38210040)),
 'idle': (W(0x90610018, 0x8062fb34, 0x80830000, 0x38840001, 0x90830000, 0x4bfffff0, 0x4e800020),
          # lis r3,4 / mfmsr r4 / 1: or r4,r4,r3 / sync / mtmsr r4 / isync / b 1b
          W(0x3c600004, 0x7c8000a6, 0x7c841b78, 0x7c0004ac, 0x7c800124, 0x4c00012c, 0x4bfffff0)),
 # Resources, OpenApplicationResourceFork: an application without the multi-launch flag gets its
 # own file with exclusive access (0x65). D11E4 never gives that back when the application quits, so
 # the second launch cannot open it and dies in _LoadSeg with SysError 15. Always share (0x64).
 'appfork': (W(0x54a503df, 0x41820010, 0x38c00064, 0x90c100d0), W(0x54a503df, 0x60000000, 0x38c00064, 0x90c100d0)),
}
f = open(sys.argv[1], 'r+b'); d = f.read()
only = sys.argv[2:] or list(P)
for n in only:
    a, b = P[n]
    c, k = d.count(a), d.count(b)
    if c == 1:
        f.seek(d.index(a)); f.write(b); print(n, 'patched at', hex(d.index(a)))
    else:
        print(n, 'original x', c, 'patched x', k)
        if c != 0 or k != 1: sys.exit(1)
