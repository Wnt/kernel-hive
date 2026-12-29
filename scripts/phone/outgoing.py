"""The faxes the printer sends: the exchange takes them with error correction, and then calls the machine.

The printer's modem drops a few rows of a page now and then when its clock and the wall's drift
apart: 100 bytes of 41000, in four calls of eight (2026-12-29). With error correction the printer
sends the lost frames again, but efax, on nine of the museum's machines, does not have it. It says
"received, but not well", and the printer does not try again.

So `Pickup` answers the printer in the machine's name and gets the page whole, and `Delivery`
calls the machine (patch.py), where nothing is lost on the way. A page that the machine rejects is sent
again, three times in a call, and the call is made four times. A fax that still did not go through is
in the log as FAX DROPPED. As with the faxes to the printer (memory.py), they outlive a restart.
"""

from __future__ import annotations

from ecm import COMMAND, EOM, FCD, MCF, NULL, PPR, PPS, RCP, _bit
from farend import NS, FarEnd
from faxend import Fax, Page, Receiver, dcs_mod, says
from memory import Giver

CTC, CTR, EOR, RR = 0x12, 0xC4, 0xCE, 0x6E  # as faxend's words, the caller's bit masked
#: What every fax program here can take, and error correction: V.17, fine lines, one-dimensional coding.
DIS_ECM = bytes.fromhex("ff1380006ef804")


def plain(dcs: bytes) -> bytes:
    """The same DCS without error correction, as the page goes on to the machine."""
    return dcs[:5] + bytes((dcs[5] & 0x7F,)) if len(dcs) > 5 else dcs


class EcmReceiver(Receiver):
    """Receiver, for a caller that may use error correction (T.30 Annex A)."""

    def __init__(self, *args) -> None:
        self._ecm, self._size = False, 256
        self._frames: dict[int, bytes] = {}  # of the block on the line
        self._count = 0  # how many frames it has
        self._whole = bytearray()  # the page's blocks before it
        self._last: tuple[bytes, bytes] | None = None  # the question answered last, and the answer
        self.again = 0  # frames asked for again
        super().__init__(*args)

    def _tell(self, frame: bytes) -> None:
        self.out.frames([frame])
        self._quiet, self._repeat = None, False

    def frame(self, f: bytes) -> None:
        if f[:3] in (FCD, RCP):
            if f[:3] == FCD and len(f) == 4 + self._size:  # a short one has lost something
                self._frames[f[3]] = f[4:]
            self._heard, self._repeat = self.clock(), False
        elif dcs_mod(f):
            self._ecm, self._size = bool(_bit(f[3:], 27)), 64 if _bit(f[3:], 28) else 256
            self._frames, self._count, self._whole = {}, 0, bytearray()
            super().frame(plain(f) if self._ecm else f)
        elif not self._ecm:
            super().frame(f)
        elif says(f, PPS & 0xFE) and len(f) > 6:
            self._heard, self._repeat = self.clock(), False
            self._block(f)
        elif says(f, RR) and self._last:
            self._tell(self._last[1])
        elif says(f, CTC):  # it goes on with the block, slower
            self._tell(COMMAND + bytes([CTR]))
        elif says(f, EOR):  # it gives the block up: this page never comes whole
            self.over = True
            self.out.hangup()
        else:
            super().frame(f)

    def _block(self, f: bytes) -> None:
        """ "Did you get this block", with what follows it."""
        received = COMMAND + bytes([MCF])
        if self._last == (f, received) and not self._frames:  # it did not hear the answer
            self._tell(received)
            return
        # Behind frames that came again the printer gives the number of those only.
        kind, self._count = f[3], max(self._count, f[6] + 1)
        missing = [n for n in range(self._count) if n not in self._frames]
        if missing:
            wanted = bytearray(32)
            for n in missing:
                wanted[n // 8] |= 1 << n % 8
            self.again += len(missing)
            self._last = (f, COMMAND + bytes([PPR]) + bytes(wanted))
            self._tell(self._last[1])
            return
        self._whole += b"".join(self._frames[n] for n in range(self._count))
        self._frames, self._count, self._last = {}, 0, (f, received)
        if kind != NULL:
            self.fax.pages.append(Page(self._dcs, bytes(self._whole)))
            self._whole = bytearray()
        self._tell(received)
        if kind == EOM:  # it wants to be greeted anew
            self._trained, self._repeat = False, True


class Pickup(FarEnd):
    """Answers the printer in the name of the machine it dialled; the exchange sets `number`."""

    def __init__(self, delivery: Delivery, **kw) -> None:
        super().__init__("", **kw)
        self.dis, self.delivery = DIS_ECM, delivery

    def waiting(self) -> int:
        return len(self.delivery.outbox)

    def _receiver(self) -> Receiver:
        self.taking = EcmReceiver(self.voice, lambda: self.now / NS, self.dis, self.number)
        return self.taking

    def _keep(self, fax: Fax) -> None:
        self._note("fax from the printer", to=self.number, again=self.taking.again)
        self.delivery.take(fax, self.number)


class Delivery(Giver):
    """Calls the machines with what the Pickup took. One that does not answer is called four times
    and not for an hour, as the printer is: a visitor may sit there."""

    ecm = False  # nothing is lost between two modems in here
    patient = False

    def __init__(self, directory: str | None = None, **kw) -> None:
        super().__init__("", directory, **kw)

    def _hopeless(self, fax: Fax) -> bool:
        return FarEnd._hopeless(self, fax)

    def _result(self, word: str) -> None:
        self._note("refused", word=word)
        self._later(self.outbox, busy=True)  # a machine that is off may only be starting again

    def _tick(self) -> None:
        if self.call is None:  # one machine that is busy does not hold up the others
            due = next((n for n, fax in enumerate(self.outbox) if fax.again <= self.clock()), 0)
            if due:
                self.outbox.insert(0, self.outbox.pop(due))
        super()._tick()
