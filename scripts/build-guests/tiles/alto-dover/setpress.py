"""setpress.py PACK ADDRESS: name the printer in the pack's User.Cm, in place and at the same length.

Bravo reads the address only when it is started once as `bravo/i`.
"""

import sys

from altofs import Pack

EMPTY = b"Name-of-your-Black-and-White-Printer"


def main():
    path, address = sys.argv[1:]
    pack = Pack(path)
    pages = next(p for p in pack.files() if pack.name(p).lower() == "user.cm")
    old = pack.text(pages)
    if old.count(EMPTY) < 1:
        sys.exit("User.Cm already names a printer")
    new = old.replace(EMPTY, address.encode()).ljust(len(old), b"\r")
    done = 0
    for number in sorted(n for n in pages if n):
        at, length = pages[number]
        pack.write(at, new[done : done + length] + pack.sector(at)[1][length:])
        done += length
    with open(path, "wb") as f:
        f.write(pack.bytes)


if __name__ == "__main__":
    main()
