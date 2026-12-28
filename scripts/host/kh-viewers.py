#!/usr/bin/env python3
"""kh-viewers [station ...]: is anybody using it? Read-only.

One line a station: "free <station>", or "BUSY <station>: <why>". Busy is also a visitor
who left less than ten minutes ago, and a station nothing is known about. With no names it
looks at every running station and prints the busy ones. A script asks
    [ "$(kh-viewers win95)" = "free win95" ]
The code is scripts/labctl.d/viewers.py.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
LIB = os.path.join(HERE, "..", "labctl.d")
sys.path.insert(0, LIB if os.path.isdir(LIB) else "/usr/local/lib/labctl")

import viewers  # noqa: E402


def running():
    argv = ["systemctl", "list-units", "streamhost@*", "--state=active", "--no-legend", "--plain"]
    units = subprocess.run(argv, capture_output=True, text=True, check=True).stdout.split("\n")
    names = [u.split()[0][len("streamhost@") : -len(".service")] for u in units if u.strip()]
    return [n for n in names if "@" not in n]


def main(args):
    if any(a.startswith("-") for a in args):
        print(__doc__)
        return 2
    for line in viewers.verdicts(args or running()):
        if args or line.startswith("BUSY"):
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
