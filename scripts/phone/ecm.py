"""A page to the printer goes in error correction mode (T.30 Annex A, T.4 Annex A), whatever the caller speaks.

The printer's own fax program has a clock that restarts the whole printer when its modem has done
nothing for a minute. Every way to send and receive winds that clock while the page goes on, except
one: a page without error correction. Its longest page is therefore about 60 s, 70 KB at 9600 bit/s,
and a page of pictures takes three minutes (2026-12-28, found on a printer of its own: the count
runs from the page's first byte, whatever is in it). The fax programs of the museum's machines send
without error correction, all of them.

So the exchange speaks for the caller. The caller's DCS gets the bit "error correction", its page is
cut into frames of 256 bytes and blocks of 25 s, and the exchange itself asks after each block "did
you get it". Only the last question of a page is the caller's own, and so is its answer. The
bytes of the page are the caller's, one for one.
"""

from __future__ import annotations

from paging import LATE_NS, NS, PIECE_S, SHORT_S, Page

FRAME = 256  # bytes of the page in a frame
BLOCK = 256  # the most frames a block may have
#: The most seconds a block takes. The printer's clock is wound when a block ends, not in it, and a
#: full one is 59 s at 9600 bit/s: the count was seen at 11 of its 12.
BLOCK_S = 25
COMMAND = b"\xff\x13"
#: Facsimile control fields as a byte of the line, first bit lowest; the caller's have that bit set.
DIS, DCS = 0x80, 0x83
NULL, MPS, EOP, EOM, PPS, RR = 0x00, 0x4F, 0x2F, 0x8F, 0xBF, 0x6F
MCF, RNR, PPR = 0x8C, 0xEC, 0xBC
FCD, RCP = b"\xff\x03\x06", b"\xff\x03\x86"
GAP_NS = 100_000_000  # from the end of one side's signal to the beginning of the other's
T4_NS = 4 * NS  # no answer: say it again
TRIES = 6
BUSY_NS = 120 * NS  # the printer may say "wait" for so long
DRY_NS = 3 * NS  # the caller gives nothing: that long before the block is asked about, as it may be the last


def _bit(fields: bytes, n: int) -> int:
    """T.30's bit n, from 1."""
    i = (n - 1) // 8
    return fields[i] >> (n - 1) % 8 & 1 if i < len(fields) else 0


def offered(frame: bytes) -> bool:
    """Whether this is a DIS that offers error correction."""
    return frame[2:3] == bytes([DIS]) and bool(_bit(frame[3:], 27))


def corrected(frame: bytes) -> bytes | None:
    """The DCS with error correction in it; None if it is no DCS, or has it already."""
    if frame[:3] != COMMAND + bytes([DCS]) or _bit(frame[3:], 27):
        return None
    fields = bytearray(frame[3:].ljust(4, b"\0"))
    # 21 to 23: no shortest line, as the mode wants. 24: another byte follows. 28 stays 0: 256 bytes a frame.
    for n in (21, 22, 23, 24, 27):
        fields[(n - 1) // 8] |= 1 << (n - 1) % 8
    return frame[:3] + bytes(fields)


class EcmPage(Page):
    """A page on the line, as Page is one, with the questions between its blocks."""

    def __init__(self, tx: dict, number: int) -> None:
        super().__init__(tx)
        self.number = number  # of this page in the call
        self.most = min(BLOCK, int(BLOCK_S * self.rate) // (FRAME + 8))  # frames in a block
        self.block = 0
        self.frames: list[bytes] = []  # of the block on the line
        self.todo: list[int] = []  # of those, the ones that still go out
        self.whole = False  # no frame comes to this block any more
        self.carrier = False  # the page's signal is up
        self.closed = False  # and has said that it ends
        self.question: bytes | None = None  # what the printer owes an answer to
        self.last = False  # it is the caller's own, about the page
        self.said: bytes | None = None  # what we said last, to say again
        self.tries = 0
        self.until = 0  # when an answer is late
        self.busy_until = 0
        self.failed = False
        self.burst = 0  # how many frames went out again, the last time
        self.again = 0  # frames sent twice

    def over(self) -> bool:
        return self.failed or (self._all() and not self.out)

    def last_piece(self) -> bool:
        return self._all() and self.out == 1

    def _all(self) -> bool:
        """The whole page is on the line, but for the caller's question."""
        return self.ended and not self.data and self.closed and not self.question

    def next(self, now: int) -> str | None:
        if self.waits or self.failed:
            return None
        if self.said and self.question:
            return self._say(self.said, now) if not self.out and now >= self.until else None
        if self.question:
            return None  # the caller put it, and puts it again
        if not self.closed:
            return self._piece(now)
        if self.out or (self._all() and not self.last):
            return None
        if not self.last and not self.data and now < self.end + DRY_NS:
            return None
        self.question = self.ask(self.kind if self.last else NULL)
        self.tries = 0
        return self._say(self.question, now)

    # -- a block -----------------------------------------------------------------------------------
    def _piece(self, now: int) -> str | None:
        size = int(PIECE_S * self.rate) // (FRAME + 8)
        late = self.carrier and self.end - now < LATE_NS
        if not self.whole:
            self._cut_frames(size, late)
        part, self.todo = self.todo[:size], self.todo[size:]
        self.whole = self.whole or self._ends(late and not part)
        text = [(FCD + bytes([n]) + self.frames[n]).hex() for n in part]
        if self.whole and not self.todo:
            text += [RCP.hex()] * 3
            self.closed = True
        if not text:
            return None
        if self.carrier:
            how = " train=0 pre=0"
            self.gaps += self.end < now
        else:
            how = " short" if self.short or (self.sent and self.mod.startswith("v17")) else ""
            if self.sent:
                self.end = max(self.end, now) + GAP_NS
        self.sent += len(part) * FRAME
        self.carrier, self.out, self.waits = not self.closed, self.out + 1, True
        return f"hs {self.mod} hdlc{how} {'/'.join(text)}"

    def _cut_frames(self, size: int, late: bool) -> None:
        """What the machine has given since, as frames; a short one only at the page's end."""
        most = min(size, self.most - len(self.frames))
        n = min(len(self.data) // FRAME, most)
        if self.ended and len(self.data) <= most * FRAME:
            if not self.data and not self.frames:
                self.data += b"\0"  # the page had ended with the block before
            n = -(-len(self.data) // FRAME)
        elif n < min(most, SHORT_S * self.rate / FRAME) and not late:
            return
        for _ in range(n):
            self.todo.append(len(self.frames))
            self.frames.append(bytes(self.data[:FRAME]).ljust(FRAME, b"\0"))
            del self.data[:FRAME]

    def _ends(self, dry: bool) -> bool:
        """A block ends when it is full, with the page, or when the machine gives nothing: the
        question then leaves it some seconds more."""
        return len(self.frames) == self.most or (self.ended and not self.data) or dry

    # -- between two blocks ------------------------------------------------------------------------
    def ask(self, kind: int) -> bytes:
        """The question about this block; `kind` is what follows it."""
        self.kind = kind
        return COMMAND + bytes([PPS, kind, self.number & 255, self.block & 255, (self.burst or len(self.frames)) - 1])

    def ask_last(self, kind: int) -> bytes:
        """The caller's "another page follows" or "that was the last", as this mode puts it."""
        self.last, self.said, self.question = True, None, self.ask(kind)
        return self.question

    def _say(self, frame: bytes, now: int) -> str | None:
        self.tries += 1
        if self.tries > TRIES:
            self.failed = True
            return None
        self.said, self.until = frame, 1 << 62  # until it is out
        self.end = max(self.end, now) + GAP_NS
        self.out, self.waits = self.out + 1, True
        return f"v21 {frame.hex()}"

    def started(self, end: int) -> None:
        super().started(end)
        self.until = end + T4_NS

    def answered(self, frame: bytes, now: int) -> str | None:
        """The printer's word on the question. What to say to that; if there is nothing and
        `question` still stands, the word is for the caller."""
        kind = frame[2] & 0xFE if len(frame) > 2 else 0
        self.end, self.tries = max(self.end, now), 0
        if kind == RNR:
            self.busy_until = self.busy_until or now + BUSY_NS
            if now < self.busy_until:
                return self._say(COMMAND + bytes([RR]), now)
        self.busy_until = 0
        if kind == PPR:
            wanted = frame[3:35]
            self.todo = [n for n in range(len(self.frames)) if n // 8 < len(wanted) and wanted[n // 8] >> n % 8 & 1]
            self.burst = len(self.todo)
            self.again += self.burst
            self.question, self.said, self.closed = None, None, False
        elif kind == MCF and not self.last:
            self.question, self.said, self.frames, self.burst = None, None, [], 0
            self.whole = self.closed = False
            self.block += 1
        elif not self.last:
            self.failed = True
        return None
