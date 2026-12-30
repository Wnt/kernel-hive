#!/usr/bin/env python3
"""patch_kernelcore.py IMG : in-place patches to D11E4 KernelCore, _eSysError and SoundLib.

File size, catalog and dates stay as they are.

nub   InitLLNubExceptionHandling turns the low-level debugger nub on, so any
      unhandled exception in an application stops the whole machine, waiting
      for a second Mac on the modem port. Start with it off: the kernel then
      terminates the crashed application, as documented for "no debugger".
idle  IdleTask is a busy counter loop. Use the 604e's own power-saving mode
      (MSR[POW]) so that an idle guest lets the host CPU sleep.
"""

import struct
import sys


def W(*w):
    return struct.pack(f">{len(w)}I", *w)


P = {
    "nub": (W(0x8062F47C, 0x38800001, 0x98830000), W(0x8062F47C, 0x38800000, 0x98830000)),
    # ConfigureLowLevelNub (KernelDebugUtil 'LNUB'): drivers switch it back on during boot
    "nubcfg": (W(0x7C641910, 0x80A2F47C, 0x98650000), W(0x38600000, 0x80A2F47C, 0x98650000)),
    # _eSysError (own library): prints "not yet implemented" and loops for ever, which
    # hangs every cooperative application. Trap instead: the application is closed.
    "syserror": (W(0x48000139, 0x80410014, 0x4BFFFFEC, 0x38210040), W(0x48000139, 0x80410014, 0x00000000, 0x38210040)),
    "idle": (
        W(0x90610018, 0x8062FB34, 0x80830000, 0x38840001, 0x90830000, 0x4BFFFFF0, 0x4E800020),
        # lis r3,4 / mfmsr r4 / 1: or r4,r4,r3 / sync / mtmsr r4 / isync / b 1b
        W(0x3C600004, 0x7C8000A6, 0x7C841B78, 0x7C0004AC, 0x7C800124, 0x4C00012C, 0x4BFFFFF0),
    ),
    # Resources, OpenApplicationResourceFork: an application without the multi-launch flag gets its
    # own file with exclusive access (0x65). D11E4 never gives that back when the application quits, so
    # the second launch cannot open it and dies in _LoadSeg with SysError 15. Always share (0x64).
    "appfork": (W(0x54A503DF, 0x41820010, 0x38C00064, 0x90C100D0), W(0x54A503DF, 0x60000000, 0x38C00064, 0x90C100D0)),
    # SoundLib, PEF loader header: name the library's own SndAppDead (transition vector at data+0x8d0) as its
    # termination routine. It gives back the sound channels of an application that quits, but nothing in D11E4
    # calls it: after Gerbils! the sound output stays with a dead process, the next program's sound never gets
    # any further, and SndPlay waits for it for ever, and the whole desktop with it.
    "sndappdead": (
        W(0xFFFFFFFF, 0, 1, 0x410, 0xFFFFFFFF, 0, 0x1A),
        W(0xFFFFFFFF, 0, 1, 0x410, 1, 0x8D0, 0x1A),
    ),
    # Device Manager, Io_Common (read, write, control, status, killIO): a request with ioRefNum 0 went to the
    # search by driver name that only Open may use, with whatever ioNamePtr held. The Finder asks "device 0" for the
    # drive's name when it draws Get Info for a disk: it read a wild pointer, the Finder died of it, and the kernel
    # with it. Answer badUnitErr (-21), as Mac OS does.
    "refnum0": (
        W(
            0x8061007C,
            0x80810078,
            0xB0640006,
            0x80610078,
            0x38810038,
            0x4BFFED5D,
            0x60000000,
            0xB061003C,
            0xA881003C,
            0x2C040000,
            0x40820258,
        ),
        W(
            0xB0830006,
            0x38A0FFEB,
            0xB0A1003C,
            0xA8A30018,
            0x2C050000,
            0x4182026C,
            0x38810038,
            0x4BFFED55,
            0x2C030000,
            0xB061003C,
            0x40820258,
        ),
    ),
}
with open(sys.argv[1], "r+b") as f:
    d = f.read()
    for n in sys.argv[2:] or list(P):
        a, b = P[n]
        c, k = d.count(a), d.count(b)
        if c == 1:
            f.seek(d.index(a))
            f.write(b)
            print(n, "patched at", hex(d.index(a)))
        else:
            print(n, "original x", c, "patched x", k)
            if c != 0 or k != 1:
                sys.exit(1)
