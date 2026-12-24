#!/usr/bin/env python3
"""The museum's phone book, in the form each fax program reads.

    phonebook.py --station os2warp OUTDIR

One source, exchange.json: every line with a `title` is in the book, except the station
that gets the file. The files:

    FAX.PBK     FaxWorks for OS/2 (its phone book is this text file)
    MUSEUM.CSV  Windows Address Book: File, Import, Other Address Book, Text File
    MUSEUM.TXT  for a person to read and to type from
"""

from __future__ import annotations

import argparse
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = "Kernel Hive museum"


def entries(cfg: dict, station: str) -> list[tuple[str, str]]:
    """(title, local number) of every other machine, the printer first."""
    lines = [cfg["printer"], *sorted(cfg["modems"], key=lambda m: m.get("title", ""))]
    return [
        (ln["title"], "-".join(ln["number"].split()[-2:]))
        for ln in lines
        if ln.get("title") and ln["station"] != station
    ]


def write(book: list[tuple[str, str]], out: str) -> None:
    def table(name: str, rows: list[list[str]]) -> None:
        with open(os.path.join(out, name), "w", encoding="ascii", newline="") as f:
            csv.writer(f, lineterminator="\r\n").writerows(rows)

    # FaxWorks: last name, company, fax, notes, first name, voice.
    table("FAX.PBK", [[title, NOTE, number, "", "", ""] for title, number in book])
    table("MUSEUM.CSV", [["Name", "Business Fax", "Company"], *([t, n, NOTE] for t, n in book)])
    with open(os.path.join(out, "MUSEUM.TXT"), "w", encoding="ascii", newline="\r\n") as f:
        f.writelines(f"{title:<16}{number}\n" for title, number in book)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=os.path.join(HERE, "exchange.json"))
    ap.add_argument("--station", required=True)
    ap.add_argument("out")
    args = ap.parse_args()
    with open(args.config, encoding="utf-8") as f:
        write(entries(json.load(f), args.station), args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
