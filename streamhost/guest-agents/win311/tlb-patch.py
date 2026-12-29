#!/usr/bin/env python3
"""tlb-patch.py <WIN386.EXE> [--write]: make Windows for Workgroups 3.11 flush the TLB.

_PageAllocate in the kernel resets page table entries that may still be present, and never
flushes the TLB. The 64 entries of a Pentium hid that; a present-day CPU keeps the stale entry.
The page fault handler then "touches" a page to have it made present, the touch succeeds through
the stale entry, and the handler copies frame number 0. A program's stack lands on physical page 0,
over the interrupt vectors, the BIOS data and DOS. Word 6 hit it 9 times out of 10 under KVM: the
keyboard died or Word hung on its title picture. patcher9x repairs the same routine of Windows 98;
it has no patch for 3.11.

The patch keeps the length and moves nothing that a fixup points at: shorter forms of four
instructions make room for a CR3 reload after each entry that is written.
"""

import sys

OLD = bytes.fromhex(
    "c7460c00000000"  # mov dword [esi+0xc],0
    "895608"  # mov [esi+8],edx
    "8b45f4"  # mov eax,[ebp-0xc]
    "8906"  # mov [esi],eax
    "c7460400000000"  # mov dword [esi+4],0
    "a801"  # test al,1
    "7426"  # jz store
    "8bc2"  # mov eax,edx
    "0d80000000"  # or eax,0x80
    "2588000000"  # and eax,0x88
    "e8"  # call ...            store: stosd
)
NEW = bytes.fromhex(
    "83660c00"  # and dword [esi+0xc],0
    "895608"
    "8b45f4"
    "8906"
    "83660400"  # and dword [esi+4],0
    "a801"
    "7509"  # jnz present
    "ab"  # stosd
    "0f20d8"  # mov eax,cr3
    "0f22d8"  # mov cr3,eax
    "eb24"  # jmp next
    "8bc2"  # present: mov eax,edx
    "0c80"  # or al,0x80
    "2588000000"
    "e8"
)


def main() -> int:
    assert len(OLD) == len(NEW)
    path = sys.argv[1]
    with open(path, "rb") as f:
        data = f.read()
    if data.count(NEW) == 1:
        print("already patched")
        return 0
    if data.count(OLD) != 1:
        print(f"the routine occurs {data.count(OLD)} times, expected 1", file=sys.stderr)
        return 1
    print(f"found at {data.find(OLD):#x}")
    if "--write" in sys.argv[2:]:
        with open(path, "wb") as f:
            f.write(data.replace(OLD, NEW))
        print("patched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
