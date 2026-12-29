"""A page goes on the line while its machine is still giving it to the modem.

The library takes a page whole, up to its <DLE><ETX>, and only then starts the carrier. A page of
pictures takes a machine 20 s to give; the receiver hears nothing meanwhile and hangs up (NT 4.0
to the printer, 2026-12-28: 204 KB, and a T.30 receiver waits 6 to 12 s). A real modem starts the
carrier at once, holds a second or two of the page, and stops the machine when it holds more.

The line has no command for "more of the same page", but it needs none: a transmission without
training (`train=0`) that starts at the very moment the one before it ends is one carrier to who
hears it. When that moment is, the line says when a transmission starts (`far MOD on end=NS`),
so the next piece is laid behind one that has started, never behind one that still waits.
"""

from __future__ import annotations

NS = 1_000_000_000
PIECE_S = 2.5  # the longest piece, and as much waits here before the machine is stopped
SHORT_S = 1.0  # no shorter piece while there is time
WAIT_S = 1.2  # after so long the carrier starts with less: efax listens for it for 3 s
LEAST_S = 0.4  # but with this much, and only if a line's end is in the first bytes
LATE_NS = 700_000_000  # the line runs dry: whatever there is goes out now


def rate_of(mod: str) -> int:
    """Bytes a second."""
    return int(mod.rsplit("-", 1)[1]) // 8


class Page:
    def __init__(self, tx: dict) -> None:
        self.mod, self.short = tx["mod"], tx["short"]
        self.rate = rate_of(self.mod)
        self.data = tx["data"]  # what the machine gave and the line has not
        self.ended = False  # the machine said that was all
        self.out = 0  # pieces on the line that have not ended
        self.waits = False  # the last of them has not started yet
        self.end = 0  # when the last of them ends
        self.sent = self.fill = self.gaps = 0
        self.last = -1  # the last byte sent

    @staticmethod
    def ready(tx: dict, waited: float = 0.0) -> bool:
        """Enough of it is here to begin. A white page comes slowly from a slow machine (the Power
        Mac G5 gives 900 bytes a second); it is filled up with zeros on the way."""
        # Error correction begins with flags: whether that is a page takes more bytes to tell.
        early = waited >= WAIT_S and 0 in tx["data"][:32]
        return len(tx["data"]) >= (LEAST_S if early else PIECE_S) * rate_of(tx["mod"])

    def full(self) -> bool:
        return not self.ended and len(self.data) >= PIECE_S * self.rate

    def over(self) -> bool:
        return self.ended and not self.data and not self.out

    def last_piece(self) -> bool:
        return self.ended and not self.data and self.out == 1

    def next(self, now: int) -> str | None:
        """The next piece, for `self.end`: the line's command. None while there is nothing to do."""
        if self.waits:
            return None
        late = not self.sent or self.end - now < LATE_NS
        if not self.data and (self.ended or not late):
            return None
        least = int(SHORT_S * self.rate)
        if len(self.data) < least and not (late or self.ended):
            return None
        # A machine that gives less than the line takes: the line is kept busy with zeros, or each
        # little piece would be a carrier of its own and the receiver would hear only the first.
        # Between two lines of a page they are allowed (T.4, fill), and only there.
        thin = len(self.data) < least and not self.ended
        if thin and self.last == 0 and 0 not in self.data:
            piece = b""  # half a line: it waits for its end
        elif self.data:
            piece = self._cut()
        else:
            return None
        if thin and (piece or b"\0")[-1] == 0:
            self.fill += least - len(piece)
            piece += bytes(least - len(piece))
        if self.sent and self.end < now:
            self.gaps += 1
        first = not self.sent
        self.sent += len(piece)
        self.last = piece[-1]
        self.out, self.waits = self.out + 1, True
        how = (" short" if self.short else "") if first else " train=0"
        return f"hs {self.mod}{how} {piece.hex()}"

    def _cut(self) -> bytes:
        n = min(len(self.data), int(PIECE_S * self.rate))
        if not (self.ended and n == len(self.data)):
            # Behind a zero byte, which is in an end of line, there could be fill.
            zero = self.data.rfind(0, n // 2 if n >= SHORT_S * self.rate else 0, n)
            n = zero + 1 if zero >= 0 else n
        piece = bytes(self.data[:n])
        del self.data[:n]
        return piece

    def started(self, end: int) -> None:
        self.waits, self.end = False, end

    def stopped(self) -> None:
        self.out = max(0, self.out - 1)
