#!/usr/bin/env python3
"""Print SH_SIMH_PANEL for a station whose guest runs Open SIMH's pdp11 (docs/lab/HQ-LIVE-PARTS.md).

    scripts/dev/simh-panel.py pdp11 /opt/pdp11/bin/pdp11

The value says where the simulator's variables lie in the guest's physical memory. That is settled
by the checkpoint, so run it on the station just after a reset, again after every new golden, and put
the line into station.env.fixture. It only reads; reset the station afterwards all the same.
"""

import base64
import shlex
import subprocess
import sys

NAMES = ("APRFILE", "R", "cm", "wait_state", "MMR0", "MMR3", "sim_is_running")

INSIDE = """
import os, struct, subprocess, sys
program, names = sys.argv[1], sys.argv[2:]
pid = next(p for p in os.listdir("/proc") if p.isdigit() and os.path.realpath(f"/proc/{p}/exe") == program)
nm = (line.split() for line in subprocess.check_output(["nm", program], text=True).splitlines())
offsets = {f[2]: int(f[0], 16) for f in nm if len(f) == 3 and f[2] in names}
with open(f"/proc/{pid}/maps") as maps, open(f"/proc/{pid}/pagemap", "rb") as pages:
    base = int(maps.readline().split("-")[0], 16)
    found = []
    for name in names:
        at = base + offsets[name]
        pages.seek(at // 4096 * 8)
        entry = struct.unpack("<Q", pages.read(8))[0]
        if not entry >> 63:
            sys.exit(f"{name} is not in memory")
        found.append(f"{name}:{(entry & (1 << 55) - 1) * 4096 + at % 4096:#x}")
print("SH_SIMH_PANEL=" + ",".join(found))
"""


def main(station, program):
    script = base64.b64encode(INSIDE.encode()).decode()
    inside = f"echo {script} | base64 -d | python3 - {shlex.join([program, *NAMES])}"
    answer = subprocess.run(
        ["ssh", "-n", "lab", shlex.join(["labctl", "exec", station, inside])],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    print(answer.stdout, end="")
    return answer.returncode


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
