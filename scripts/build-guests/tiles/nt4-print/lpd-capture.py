#!/usr/bin/env python3
"""LPD (RFC 1179) stand-in for an nt4 clone, ONE session per process.

QEMU `guestfwd=tcp:10.99.0.50:515-cmd:python3 lpd-capture.py` is libslirp
exec-forwarding: it forks this per guest connection with the socket on
stdin/stdout, so exiting closes the guest's connection (NT4 lprmon's Add Port
test command waits for that close). Saves cf/df subfiles into jobs/ beside this
script and logs to jobs/lpd-session.log.
"""

import os
import sys
import time

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs")
rd, wr = sys.stdin.buffer, sys.stdout.buffer


def line():
    b = rd.readline()
    return b[:-1] if b.endswith(b"\n") else (b or None)


def ack():
    wr.write(b"\0")
    wr.flush()


def main(log):
    cmd = line()
    log.write(f"{time.strftime('%H:%M:%S')} cmd {cmd!r}\n")
    if cmd is None:
        return
    if cmd[:1] in (b"\x03", b"\x04"):  # queue query: answer, then the exit closes
        wr.write(b"lp: ready\n")
        wr.flush()
        return
    if cmd[:1] != b"\x02":
        return
    ack()
    ts = time.strftime("%Y%m%dT%H%M%S")
    got = set()
    while got != {"cf", "df"}:
        sub = line()
        if sub is None:
            break
        log.write(f"  sub {sub[:80]!r}\n")
        if sub[:1] not in (b"\x02", b"\x03"):
            ack()
            continue
        size, name = sub[1:].split(b" ", 1)
        ack()
        data = rd.read(int(size))
        rd.read(1)
        kind = "cf" if sub[:1] == b"\x02" else "df"
        got.add(kind)
        fn = os.path.join(OUT, f"{ts}-{kind}-{name.decode(errors='replace')}")
        with open(fn, "wb") as f:
            f.write(data)
        log.write(f"  saved {fn} {len(data)} bytes\n")
        ack()
    log.write("  session end\n")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "lpd-session.log"), "a", buffering=1) as lg:
        main(lg)
