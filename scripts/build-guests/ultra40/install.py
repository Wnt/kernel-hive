#!/usr/bin/env python3
"""install.py <dir>: take Sun's DVD from GRUB to the end of the installation.

The rig is running (rig.sh); its serial log is serial.log."""

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from labqmp import QMPClient  # noqa: E402

sys.path.insert(0, str(HERE))
from ser import Serial  # noqa: E402


def main() -> int:
    rig = sys.argv[1]
    serial = Serial(rig)
    qmp = QMPClient(rig + "/qmp.sock")
    time.sleep(12)  # GRUB waits 60 s
    for key in ("down", "e", "e"):  # "Solaris Serial Console ttya", its kernel line
        qmp.sendkey(key)
        time.sleep(1)
    qmp.type(",atapi-cd-dma-enabled=1,ata-dma-enabled=1")
    for key in ("ret", "b"):
        qmp.sendkey(key)
        time.sleep(1)
    serial.talk(until="Enter the number of your choice", timeout=240)
    serial.talk("2\n", until="Beginning Solaris software installation", timeout=400)  # Custom JumpStart
    serial.talk(until="syncing file systems|rebooting", timeout=4800)
    time.sleep(5)
    qmp.execute("quit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
