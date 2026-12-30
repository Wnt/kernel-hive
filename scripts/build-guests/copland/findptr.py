"""findptr.py RUNDIR : find the addresses of the pointer after a cold boot.

RUNDIR has four dumps of RAM, q1.bin to q4.bin, each with the pointer in another place, and `mousepos`,
the address of the Mouse low-memory global (y, x as 16-bit words). Writes ptr.addr: the places that hold the
same position as two 16.16 numbers, one per line.
"""

import sys
from pathlib import Path

import numpy as np

run = Path(sys.argv[1])
mouse = int((run / "mousepos").read_text().split()[0], 16)
dumps = [np.fromfile(run / f"q{i}.bin", dtype=np.uint8) for i in (1, 2, 3, 4)]
places = [(int.from_bytes(m[mouse : mouse + 2], "big"), int.from_bytes(m[mouse + 2 : mouse + 4], "big")) for m in dumps]
print(places)
assert len(set(places)) == 4, "the pointer did not move between the dumps"
whole = [m.view(">i4").astype("i8") >> 16 for m in dumps]
ok = np.ones(len(whole[0]) - 1, bool)
for x, p in zip(whole, places, strict=True):
    ok &= (x[:-1] == p[0] + 1) & (x[1:] == p[1] + 1)
found = [hex(int(i) * 4) for i in np.nonzero(ok)[0]]
print(found)
(run / "ptr.addr").write_text("\n".join(found) + "\n")
