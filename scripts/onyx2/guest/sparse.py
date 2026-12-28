#!/usr/bin/env python3
"""sparse.py OUT : write stdin to OUT, leaving 64 KB blocks of zeros as holes."""

import sys

n, b = 0, 65536
zero = bytes(b)
with open(sys.argv[1], "wb") as f:
    while True:
        d = sys.stdin.buffer.read(b)
        if not d:
            break
        if d == zero[: len(d)]:
            f.seek(len(d), 1)
        else:
            f.write(d)
        n += len(d)
    f.truncate(n)
