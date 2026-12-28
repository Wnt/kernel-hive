#!/usr/bin/env python3
"""Let a TSO session wait for ever: TIME=1440 on the logon procedures of a TK5 tree.

usage: no-wait-limit.py <tk5 dir>    (run where its Hercules runs; no MVS may be using the disks)

SMFPRM00 says JWT=60: a session that waits for an hour is cancelled (S522) and the terminal is
back at the logon screen. The museum stops Hercules when nobody is there, and MVS counts that
time as waiting, so a visitor who came after an hour met the logon screen (2026-12-28).
TIME=1440 on the EXEC card takes the step out of that limit. The cards are changed in place on
the system residence volume: they are 80 columns, and the text goes into their blanks.
"""

import os
import subprocess
import sys
from pathlib import Path

CARDS = ("//ISPFTSO  EXEC PGM=IKJEFT01", "//IKJACCNT EXEC PGM=IKJEFT01")
# The EXEC cards of ISPLOGON, TSOLOGON and IKJACCNT; distribution libraries hold further copies.
AT_LEAST = 3
CARD = 80
OPERAND = ",TIME=1440"


def patch(disk: bytearray) -> int:
    done = 0
    for card in CARDS:
        name = card.encode("cp037")
        at = disk.find(name)
        while at >= 0:
            text = disk[at : at + CARD].decode("cp037").rstrip()
            if OPERAND not in text:
                # Column 72 ends a JCL statement.
                if len(text) + len(OPERAND) > 71:
                    raise SystemExit(f"no room on the card: {text}")
                disk[at : at + CARD] = (text + OPERAND).ljust(CARD).encode("cp037")
            done += 1
            at = disk.find(name, at + CARD)
    return done


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    tk5 = Path(sys.argv[1]).resolve()
    volume = tk5 / "dasd/tk5res.390"
    bin_dir = tk5 / "hercules/linux/64/bin"
    lib = tk5 / "hercules/linux/64/lib"
    env = {**os.environ, "LD_LIBRARY_PATH": f"{lib}:{lib}/hercules"}
    raw, packed = volume.with_suffix(".raw"), volume.with_suffix(".new")

    def convert(tool: str, source: Path, target: Path) -> None:
        target.unlink(missing_ok=True)
        subprocess.run([bin_dir / tool, source, target], env=env, check=True, stdout=subprocess.DEVNULL)

    convert("cckd2ckd", volume, raw)
    disk = bytearray(raw.read_bytes())
    done = patch(disk)
    if done < AT_LEAST:
        raise SystemExit(f"{volume}: {done} logon cards, expected {AT_LEAST} or more")
    raw.write_bytes(disk)
    convert("ckd2cckd", raw, packed)
    raw.unlink()
    packed.chmod(volume.stat().st_mode & 0o777)
    packed.replace(volume)
    print(f"{volume}: TIME=1440 on {done} logon cards")


if __name__ == "__main__":
    main()
