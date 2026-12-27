#!/usr/bin/env python3
"""The museum's phone book, in the form each fax program reads.

    phonebook.py --station os2warp OUTDIR
    phonebook.py --printer http://ADDRESS     (the hpm477 station's launcher runs this)

One source, exchange.json: every line with a `title` is in the book, except the station
that gets the file. The files:

    FAX.PBK     FaxWorks for OS/2 (its phone book is this text file)
    MUSEUM.CSV  Windows Address Book: File, Import, Other Address Book, Text File
    EFAXGTK     efax-gtk and fax-ask on the UNIX machines (~/.efax-gtk_addressbook)
    MUSEUM.TXT  for a person to read and to type from

The printer's own book is written through its web page, once per launch: its seed and its
checkpoint stay as they left the factory, and a new machine needs no new checkpoint. The
same run marks its fax set-up as done, with a name and the number, so that Fax on the
panel opens the number pad and not HP's set-up wizard.
"""

from __future__ import annotations

import argparse
import csv
import http.client
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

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
    with open(os.path.join(out, "EFAXGTK"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{title}\x03{number}\n" for title, number in book)
    with open(os.path.join(out, "MUSEUM.TXT"), "w", encoding="ascii", newline="\r\n") as f:
        f.writelines(f"{title:<16}{number}\n" for title, number in book)


FAX_SETUP = """<?xml version="1.0" encoding="UTF-8"?>
<c:FaxConfigDyn xmlns:c="http://www.hp.com/schemas/imaging/con/ledm/faxconfigdyn/2009/03/03"
 xmlns:dd="http://www.hp.com/schemas/imaging/con/dictionaries/1.0/"
 xmlns:fax="http://www.hp.com/schemas/imaging/con/fax/2008/06/13"><c:SystemSettings>
<dd:CompanyName>{name}</dd:CompanyName><dd:PhoneNumber>{number}</dd:PhoneNumber>
<fax:SystemSetupComplete>true</fax:SystemSetupComplete></c:SystemSettings></c:FaxConfigDyn>
"""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """The printer's pages are at the printer's address: an answer that names another is an error."""

    def redirect_request(self, *args):
        return None


def set_up_fax(web: urllib.request.OpenerDirector, url: str, number: str) -> bool:
    """What the panel's fax set-up wizard asks: the name and number in a fax's top line."""
    page = url.rstrip("/") + "/DevMgmt/FaxConfigDyn.xml"
    body = FAX_SETUP.format(name=NOTE, number=number).encode()
    ask = urllib.request.Request(page, body, {"Content-Type": "text/xml"}, method="PUT")
    web.open(ask, timeout=20).close()
    with web.open(page, timeout=20) as r:
        shown = r.read()
    return b"SystemSetupComplete>true<" in shown and f">{number}<".encode() in shown


def fill_printer(book: list[tuple[str, str]], number: str, url: str, timeout: float) -> bool:
    """The fax set-up, then Add/Edit on the Fax, Phone Book page, until the page shows every name.

    The entry number is the place in the book, so doing it twice changes nothing. A
    printer that is still starting refuses, or takes the form and forgets it.
    """
    web = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    page = url.rstrip("/") + "/hp/device/set_config_faxPhonebook.html"
    end = time.monotonic() + timeout
    while True:
        try:
            ready = set_up_fax(web, url, number)
            for n, (title, other) in enumerate(book, 1):
                form = {
                    "Entry_Num": n,
                    "Contact_Name": title,
                    "Fax_Number": other.replace("-", ""),
                    "Add_Button": "Add/Edit",
                }
                data = urllib.parse.urlencode(form).encode()
                try:
                    web.open(f"{page}/AddEntry", data, timeout=20).close()
                except urllib.error.HTTPError as e:
                    if e.code != 303:  # how the printer says "taken, now look at the page"
                        raise
            with web.open(f"{page}?tab=Fax&menu=FaxPB", timeout=20) as r:
                try:
                    shown = r.read()
                except http.client.IncompleteRead as e:  # its web server often cuts this page short
                    shown = e.partial
            if ready and all(other.replace("-", "").encode() in shown for _, other in book):
                return True
        except (OSError, http.client.HTTPException):
            pass
        if time.monotonic() > end:
            return False
        time.sleep(3)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=os.path.join(HERE, "exchange.json"))
    ap.add_argument("--station")
    ap.add_argument("--printer", metavar="URL")
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("out", nargs="?")
    args = ap.parse_args()
    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    if args.printer:
        book = entries(cfg, cfg["printer"]["station"])
        number = "".join(cfg["printer"]["number"].split())
        ok = fill_printer(book, number, args.printer, args.timeout)
        print(f"fax set up, {len(book)} names in the printer's phone book" if ok else "gave up", flush=True)
        return 0 if ok else 1
    if not (args.station and args.out):
        ap.error("--station and OUTDIR, or --printer URL")
    write(entries(cfg, args.station), args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
