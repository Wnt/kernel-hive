"""The line of a phone that is its own fax modem and hands over whole pages: the Nokia 9300.

The phone's own fax program draws the fax and gives its modem scan lines in T.4 code. The
modem is a model inside the emulator (EKA2L1, services/etel/fax.cpp), and what it says on the
socket is this, in lines of text:

    DIAL <digits>              answered with CONNECT, BUSY or NO CARRIER
    PAGE <fine> <coding> <n>   and n bytes: for each scan line its length, 16 bits little
                               endian, and its code; answered with OK
    END                        after the last page; answered with OK
    DROP                       the caller hung up before that: the fax is not sent

As with the sound line (soundmodem.py) the exchange takes the fax whole and then makes the call;
the calling is farend.py's. The phone only sends: it has no bell, and no number that a
machine could dial.
"""

from __future__ import annotations

from farend import FarEnd, guarded
from faxend import TSI, Fax, Page, name_frame, with_mod

ANSWER_S = 3.0  # the caller hears a ring first
BOX = 5  # faxes waiting for their call; then the line is busy
MOST_BYTES = 8 << 20  # one page: four times what the emulator lets through
SPEED = "v29-9600"
FINE, ANY_LENGTH = 0x40, 0x08  # T.30 table 2, bits 15 and 20
EOL = "000000000001"
TURNED = bytes(int(f"{b:08b}"[::-1], 2) for b in range(256))


def bits_of(code: bytes) -> str:
    return f"{int.from_bytes(code, 'big'):0{8 * len(code)}b}" if code else ""


def t4(lines: list[bytes]) -> bytes:
    """One page as the line carries it: an EOL before each scan line, six at the end, first bit lowest."""
    out = []
    for code in lines:
        bits = bits_of(code)
        at = bits.find("1") + 1  # its own fill and EOL
        out += [EOL, bits[at:] if at >= len(EOL) else bits]
    text = "".join([*out, EOL * 6])
    text += "0" * (-len(text) % 8)
    return int(text, 2).to_bytes(len(text) // 8, "big").translate(TURNED)


def scan_lines(data: bytes) -> list[bytes]:
    out, at = [], 0
    while at + 2 <= len(data):
        n = data[at] | data[at + 1] << 8
        out.append(data[at + 2 : at + 2 + n])
        at += 2 + n
    return out


class PageModem(FarEnd):
    sender = ""  # "defaults" in exchange.json: what the printer writes above the page

    def __init__(self, *args, **kw) -> None:
        super().__init__(*args, **kw)
        self._out = bytearray()
        self._in = bytearray()
        self._want: tuple[bool, int] | None = None  # a page on its way: fine, bytes
        self._fax: Fax | None = None
        self._connect_at: float | None = None

    def take_out(self) -> bytes:
        out, self._out = bytes(self._out), bytearray()
        return out

    def _word(self, word: str) -> None:
        self._out += word.encode("ascii") + b"\n"

    def _drop(self) -> None:
        self._fax = self._want = self._connect_at = None
        self.offhook = False

    def gone(self) -> None:
        """The phone's emulator ended. A fax it has handed over still goes out."""
        self._drop()
        self._in.clear()

    def _fault(self, e: Exception) -> None:
        super()._fault(e)
        self.broken = True  # the exchange is to plug it in again
        self.gone()

    @guarded
    def dte_in(self, data: bytes, now: int) -> None:
        self.now = max(self.now, now)
        self._in += data
        while self._in:
            if self._want is not None:
                fine, n = self._want
                if len(self._in) < n:
                    return
                self._page(fine, bytes(self._in[:n]))
                del self._in[:n]
                self._want = None
                continue
            line, newline, _ = bytes(self._in).partition(b"\n")
            if not newline:
                if len(self._in) > 200:
                    raise ValueError("not the phone's language")
                return
            del self._in[: len(line) + 1]
            self._said(line.decode("ascii", "replace").split())

    def _said(self, words: list[str]) -> None:
        verb = words[0] if words else ""
        if verb == "DIAL":
            self._drop()
            self.offhook = True
            number = words[1] if len(words) > 1 else ""
            self._note("dialled", number=number)
            self._fax = Fax(sender=name_frame(TSI | 1, self.sender), number=number)
            self._cmd("reach " + number)
        elif verb == "DROP":
            self._note("hung up", pages=len(self._fax.pages) if self._fax else 0)
            self._drop()
        elif verb == "PAGE" and self._fax is not None:
            fine, coding, n = (int(w) for w in words[1:4])
            if coding or not 0 < n <= MOST_BYTES:
                raise ValueError(f"a page this line does not take: {words}")
            self._want = (bool(fine), n)
        elif verb == "END" and self._fax is not None:
            self._note("fax kept to send", pages=len(self._fax.pages))
            if self._fax.pages:
                self.outbox.append(self._fax)
            self._drop()
            self._word("OK")
        else:
            raise ValueError(f"unexpected: {' '.join(words)[:60]!r}")

    def _page(self, fine: bool, data: bytes) -> None:
        lines = scan_lines(data)
        dcs = with_mod(bytes((0xFF, 0x13, 0x83, 0, 0x02 | (FINE if fine else 0), ANY_LENGTH, 0)), SPEED)
        self._fax.pages.append(Page(dcs, t4(lines)))
        self._note("page", lines=len(lines), fine=fine)
        self._word("OK")

    @guarded
    def reached(self, yes: bool) -> None:
        if self._fax is None:
            return
        if yes and len(self.outbox) < BOX:
            self._connect_at = self.clock() + ANSWER_S
        else:
            self._word("BUSY" if yes else "NO CARRIER")
            self._drop()

    def drop(self, t: int) -> None:
        """What the phone asked meanwhile still wants its answer (as in soundmodem.py)."""
        self.line_event(t, "call cleared: line lost")
        self._cmds = [c for c in self._cmds if " reach " in c]

    def _tick(self) -> None:
        super()._tick()
        if self._connect_at is not None and self.clock() >= self._connect_at:
            self._connect_at = None
            self._word("CONNECT")


__all__ = ["PageModem"]
