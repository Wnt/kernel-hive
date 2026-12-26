"""EDIT/CMD, the last line of EDITOR/JCL. The LED editor needs LDOS's type-ahead keyboard driver, which can
be installed at command level only, that is by a JCL job, and LED refuses to start while a job runs. So this
ends the job (bit 5 of SFLAG$, 442BH) and leaves for LED (@CMNDI, 4299H)."""

import struct
import sys
from pathlib import Path

ORG = 0x9000
head = b"\x21\x2b\x44\xcb\xae\x21" + struct.pack("<H", ORG + 11) + b"\xc3\x99\x42"
body = head + b"LED:1 NOTE/TXT:1\r"
load = bytes([1, len(body) + 2]) + struct.pack("<H", ORG) + body + b"\x02\x02" + struct.pack("<H", ORG)
Path(sys.argv[1]).write_bytes(load)
