"""The printer's fax memory: the exchange takes a fax for the printer itself, and then calls the printer.

The printer's clock runs at a twentieth of its speed while it draws a page, and a print job of six
pages in colour is two minutes of that. A fax program gives up on "did you get it" after 20 s of
its own time (Windows XP, 2026-12-29: the page was printed, and the sender saw an error). A real
printer keeps a fax in memory while it prints, and so does this one, here: `Taker` answers the caller
in the wall's time, `Giver` calls the printer in the printer's, one fax after another.

"Received" is a promise, so a fax outlives a restart of the exchange: it lies in a directory until
the printer has it. A printer that is away, busy, or does not pick up is called again for an
hour; one that takes the call and breaks it off is called four times.
"""

from __future__ import annotations

import base64
import contextlib
import json
import os
import time

from farend import TRIES, FarEnd
from faxend import Fax, Page, Sender

KEEP_S = 3600.0
HANG_UP_S = 15.0  # the printer needs some seconds to put its receiver down
#: As faxend.ANY_FAX, and V.17: what the printer itself can do without error correction, but for 2-D coding.
PRINTER_DIS = bytes.fromhex("ff1380006e7800")


class Spool:
    """The faxes on disk. Without a directory they are only in memory."""

    def __init__(self, directory: str | None) -> None:
        self.dir = directory
        self.names: dict[int, str] = {}

    def save(self, fax: Fax) -> None:
        if not self.dir:
            return
        name = self.names.setdefault(id(fax), os.path.join(self.dir, f"{time.time_ns()}.json"))
        pages = [[p.dcs.hex(), base64.b64encode(p.data).decode()] for p in fax.pages]
        row = {"to": fax.number, "kept": fax.kept, "tries": fax.tries, "sender": fax.sender.hex(), "pages": pages}
        with open(name + ".new", "w", encoding="utf-8") as f:
            json.dump(row, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name + ".new", name)

    def forget(self, fax: Fax) -> None:
        name = self.names.pop(id(fax), None)
        if name:
            with contextlib.suppress(OSError):
                os.unlink(name)

    def load(self) -> list[Fax]:
        out = []
        for name in sorted(os.listdir(self.dir)) if self.dir and os.path.isdir(self.dir) else []:
            path = os.path.join(self.dir, name)
            try:
                with open(path, encoding="utf-8") as f:
                    row = json.load(f)
                pages = [Page(bytes.fromhex(dcs), base64.b64decode(data)) for dcs, data in row["pages"]]
                fax = Fax(pages, bytes.fromhex(row["sender"]), row.get("to", ""), row["tries"], kept=row["kept"])
            except (OSError, ValueError, KeyError, TypeError):  # cut off, or not ours
                with contextlib.suppress(OSError):
                    os.unlink(path)
                continue
            self.names[id(fax)] = path
            out.append(fax)
        return out


class Taker(FarEnd):
    """Answers in the printer's name."""

    def __init__(self, number: str, giver: Giver, **kw) -> None:
        super().__init__(number, **kw)
        self.dis, self.giver = PRINTER_DIS, giver

    def waiting(self) -> int:
        return len(self.giver.outbox)

    def _keep(self, fax: Fax) -> None:
        self.giver.take(fax)


class Giver(FarEnd):
    """Calls the printer with what the Taker took. The pages go with error correction: ecm.py says why."""

    ecm = True
    patient = True  # nobody picks up: called again until KEEP_S is over

    def __init__(self, number: str, directory: str | None = None, wall=time.time, **kw) -> None:
        super().__init__("", **kw)
        self.to, self.wall, self.spool = number, wall, Spool(directory)
        for fax in self.spool.load():
            fax.number = fax.number or number
            self.outbox.append(fax)
            self._note("a fax from before the restart", pages=len(fax.pages))

    def take(self, fax: Fax, to: str = "") -> None:
        fax.number, fax.kept = to or self.to, self.wall()
        self.outbox.append(fax)
        self._save(fax)

    def _save(self, fax: Fax) -> None:
        try:
            self.spool.save(fax)
        except OSError as e:  # a full disk: it is still in memory
            self._note("fax not on disk", error=str(e))

    def _delivered(self, fax: Fax) -> None:
        super()._delivered(fax)
        self.spool.forget(fax)
        if self.outbox:
            self.outbox[0].again = max(self.outbox[0].again, self.clock() + HANG_UP_S)

    def _later(self, box: list[Fax], end=None, busy: bool = False) -> None:
        fax = box[0]
        super()._later(box, end, busy or (self.patient and not isinstance(end, Sender)))
        if box and box[0] is fax:
            self._save(fax)
        else:
            self.spool.forget(fax)

    def _hopeless(self, fax: Fax) -> bool:
        return fax.tries >= TRIES or self.wall() - fax.kept > KEEP_S
