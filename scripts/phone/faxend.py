"""The two ends of a fax call (T.30 without error correction): Receiver and Sender.

They know nothing of the line. `out` carries what they say: `frames(list)`, `fast(mod, short,
data)`, `expect(mod, short)`, `hangup()`. They are told `frame(f)`, `data(bytes)`, `fast_off()`
and `sent()` (their own signal has ended), and `tick()` often. `clock()` is in seconds.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

DIS, CSI, CFR, FTT, MCF, DCN = 0x80, 0x40, 0x84, 0x44, 0x8C, 0xFA
RTP, RTN = 0xCC, 0x4C  # received, but not well
DCS, TSI, EOP, MPS, EOM = 0x82, 0x42, 0x2E, 0x4E, 0x8E  # all with the caller's bit masked
# V.29 and V.27ter, like the DataRover itself; fine lines; one-dimensional coding; any length;
# no wait between lines.
ANY_FAX = bytes.fromhex("ff1380004e7800")
RATES = {  # DCS bits 11 to 14, first bit highest (T.30 table 2)
    0b0000: "v27-2400",
    0b0100: "v27-4800",
    0b1000: "v29-9600",
    0b1100: "v29-7200",
    0b0001: "v17-14400",
    0b0101: "v17-12000",
    0b1001: "v17-9600",
    0b1101: "v17-7200",
}
SLOWER = ("v17-14400", "v17-12000", "v29-9600", "v29-7200", "v27-4800", "v27-2400")
# DIS bits 21 to 23: milliseconds a line has to last, the longer one where fine lines may go faster.
LINE_MS = (20, 5, 10, 20, 40, 40, 10, 0)
WHITE = "010011011" + "00110101"  # a whole line of 1728 white dots, and it is complete
MS_CODE = {20: 0, 5: 1, 10: 2, 40: 4, 0: 7}
REPEAT_S, GIVE_UP_S = 4.5, 40.0
AGAIN_S = 8.0  # the same question so soon after our answer: it did not hear the answer
TRIES = 3


def says(frame: bytes, *words: int) -> bool:
    return len(frame) > 2 and frame[2] & 0xFE in words


def rate_of(mod: str) -> int:
    return int(mod.rsplit("-", 1)[1])


def dcs_mod(frame: bytes) -> str:
    """The fast modem a DCS announces, or ""."""
    if len(frame) < 5 or not says(frame, DCS):
        return ""
    b = frame[4]  # bits 9 to 16 of the field, bit 9 first on the line, lowest here
    return RATES.get((b >> 2 & 1) << 3 | (b >> 3 & 1) << 2 | (b >> 4 & 1) << 1 | b >> 5 & 1, "")


def with_mod(dcs: bytes, mod: str) -> bytes:
    code = next(k for k, v in RATES.items() if v == mod)
    bits = (code >> 3 & 1) << 2 | (code >> 2 & 1) << 3 | (code >> 1 & 1) << 4 | (code & 1) << 5
    return dcs[:4] + bytes((dcs[4] & ~0x3C | bits,)) + dcs[5:]


def can(dis: bytes, mod: str) -> bool:
    b = dis[4]
    v29, v27, v17 = b >> 2 & 1, b >> 3 & 1, b >> 5 & 1
    if mod.startswith("v17"):
        return bool(v29 and v27 and v17)
    return bool(v29) if mod.startswith("v29") else bool(v27) or mod == "v27-2400"


def line_ms(dis: bytes) -> int:
    return LINE_MS[dis[5] >> 4 & 7]


def with_line_ms(dcs: bytes, ms: int) -> bytes:
    return dcs[:5] + bytes((dcs[5] & 0x8F | MS_CODE[ms] << 4,)) + dcs[6:]


def stretched(data: bytes, mod: str, ms: int) -> bytes:
    """The same page with its short lines filled up: a machine that asks for 20 ms a line loses
    its place when they come faster. The fill is zeros before the end-of-line code (T.4).

    The DataRover leaves stray bits after its last white lines. The printer takes such a line for
    damaged and draws the one above it again, a black bar where that was a frame: they are cut off."""
    need = rate_of(mod) * ms // 1000
    out, at = [], 0
    bits = "".join(f"{b:08b}"[::-1] for b in data)
    for m in re.finditer("0{11,}1", bits):
        line = bits[at : m.start()]
        if line.startswith(WHITE):
            line = WHITE
        fill = need - len(line) - len(m.group()) if line else 0  # an empty line is the end of the page
        out += [line, "0" * max(0, fill), m.group()]
        at = m.end()
    out.append(bits[at:])
    bits = "".join(out)
    bits += "0" * (-len(bits) % 8)
    return bytes(int(bits[i : i + 8][::-1], 2) for i in range(0, len(bits), 8))


def name_frame(kind: int, text: str) -> bytes:
    """CSI or TSI: twenty characters, the last one first."""
    return bytes((0xFF, 0x03, kind)) + text[:20].rjust(20)[::-1].encode("ascii", "replace")


@dataclass
class Page:
    dcs: bytes
    data: bytes


@dataclass
class Fax:
    pages: list[Page] = field(default_factory=list)
    sender: bytes = b""  # its TSI frame
    number: str = ""
    tries: int = 0
    busy: int = 0  # times the other end's line was busy
    again: float = 0.0
    kept: float = 0.0  # when the exchange took it (memory.py), as time.time()


class Receiver:
    """Answers a call and keeps the pages. A page is in `fax` once its "received" is due."""

    def __init__(self, out, clock, dis: bytes, name: str) -> None:
        self.out, self.clock = out, clock
        self.hello = [name_frame(CSI, name), dis]
        self.fax = Fax()
        self.over = False
        self._mod, self._dcs, self._trained = "", b"", False
        self._got, self._page = bytearray(), None
        self._kept: bytes | None = None  # the question that the last page was kept for
        self._heard = clock()
        self._greet()

    def _greet(self) -> None:
        self.out.frames(self.hello)
        self._quiet, self._repeat = None, True

    def _say(self, w: int) -> None:
        self.out.frames([bytes((0xFF, 0x13, w))])
        self._quiet, self._repeat = None, False

    def sent(self) -> None:
        self._quiet = self.clock()

    def frame(self, f: bytes) -> None:
        self._heard, self._repeat = self.clock(), False
        if says(f, TSI):
            self.fax.sender = f
        elif mod := dcs_mod(f):
            self._mod, self._dcs, self._trained = mod, f, False
            self._got = bytearray()
            self.out.expect(mod, False)
        elif says(f, EOP, MPS, EOM):
            if self._page is not None:
                self.fax.pages.append(self._page)
                self._page, self._kept = None, f
            elif f != self._kept or self._quiet is None or self.clock() - self._quiet > AGAIN_S:
                # Not our answer that was lost, but a page: it trains and sends once more.
                self._kept, self._trained = None, False
                self._say(RTN)
                return
            self._say(MCF)
            if says(f, EOM):
                self._trained = False
            self.out.expect(self._mod, True)
        elif says(f, DCN):
            self.over = True
            self.out.hangup()

    def data(self, data: bytes) -> None:
        self._heard, self._repeat = self.clock(), False
        self._got += data

    def fast_off(self) -> None:
        got, self._got = bytes(self._got), bytearray()
        if not self._mod:
            return
        if self._trained:
            self._page = Page(self._dcs, got) if got else None
            return
        # The training check: 1.5 s of zeros.
        self._trained = got.count(0) >= max(0.8 * rate_of(self._mod) * 3 // 16, 0.9 * len(got))
        self._say(CFR if self._trained else FTT)
        self.out.expect(self._mod, self._trained)

    def tick(self) -> None:
        now = self.clock()
        if self.over:
            return
        if now - self._heard > GIVE_UP_S + (60 if self._trained else 0):
            self.over = True
            self.out.hangup()
        elif self._repeat and self._quiet is not None and now - self._quiet > REPEAT_S - 1.5:
            self._greet()


class Sender:
    """Calls with a fax in hand. `done` when the last page has been received."""

    def __init__(self, out, clock, fax: Fax, patience: float = REPEAT_S) -> None:
        self.out, self.clock, self.fax, self.patience = out, clock, fax, patience
        self.over = self.done = False
        self.at, self._mod, self._dis = 0, "", ANY_FAX  # `at`: the pages it has received
        self._next: list = []  # what follows when our signal ends
        self._question, self._asks, self._since = [], 0, None
        self._failed = 0
        self._training = False  # it has yet to say whether the test signal was good
        self._heard = clock()

    def _begin(self) -> None:
        """What the page needs, at a speed the other end has."""
        page = self.fax.pages[self.at]
        mod = self._mod or dcs_mod(page.dcs)
        if not can(self._dis, mod):
            mod = next(m for m in SLOWER if can(self._dis, m) and rate_of(m) <= rate_of(mod) or m == SLOWER[-1])
        self._mod, self._since, self._training = mod, None, True
        self._next = [lambda: self.out.fast(mod, False, bytes(rate_of(mod) * 3 // 16))]
        self.out.expect("", False)
        self.out.frames([f for f in (self.fax.sender, with_line_ms(with_mod(page.dcs, mod), line_ms(self._dis))) if f])

    def _send_page(self) -> None:
        last = self.at == len(self.fax.pages) - 1
        same = not last and self.fax.pages[self.at + 1].dcs == self.fax.pages[self.at].dcs
        self._question = [bytes((0xFF, 0x13, EOP | 1 if last else MPS | 1 if same else EOM | 1))]
        self._asks, self._since, self._training = 0, None, False
        self._next = [self._ask]
        self.out.fast(self._mod, True, stretched(self.fax.pages[self.at].data, self._mod, line_ms(self._dis)))

    def _ask(self) -> None:
        self._asks += 1
        self._since = None
        self.out.frames(self._question)

    def sent(self) -> None:
        if self.over:
            self.out.hangup()
        elif self._next:
            self._next.pop(0)()
        else:
            self._since = self.clock()

    def frame(self, f: bytes) -> None:
        self._heard = self.clock()
        if self.over or self._next:  # it speaks while we do: an answer that crossed ours
            return
        if says(f, DIS) and not self._asks:
            self._dis = f
            self._begin()
        elif says(f, FTT):
            self._failed += 1
            slower = [m for m in SLOWER if rate_of(m) < rate_of(self._mod)]
            if self._failed % 2 == 0 and slower:
                self._mod = slower[0]
            if self._failed > 2 * TRIES:
                self._goodbye()
            else:
                self._begin()
        elif says(f, CFR) and not self._asks:
            self._send_page()
        elif says(f, RTN) and self._asks:
            self._failed, self._asks = self._failed + 1, 0
            if self._failed > TRIES:
                self._goodbye()
            else:
                self._begin()
        elif says(f, MCF, RTP) and self._asks:
            self.at, self._asks = self.at + 1, 0
            if self.at == len(self.fax.pages):
                self.done = True
                self._goodbye()
            elif self._question[0][2] == MPS | 1:
                self._send_page()
            else:
                self._since = None  # it greets us again

    def data(self, data: bytes) -> None:
        pass

    def fast_off(self) -> None:
        pass

    def not_yet(self) -> None:
        """The far end is still at work with the page: its answer is not late."""
        if self._since is not None:
            self._since = self.clock()

    def give_up(self) -> None:
        self._goodbye()

    def _goodbye(self) -> None:
        self.over, self._next, self._since = True, [], None
        self.out.frames([bytes((0xFF, 0x13, DCN | 1))])

    def tick(self) -> None:
        now = self.clock()
        if self.over:
            return
        if self._asks and self._since is not None and now - self._since > self.patience:
            if self._asks < TRIES:
                self._next = []
                self._ask()
            else:
                self._goodbye()
        elif self._training and self._since is not None and now - self._since > self.patience:
            self._failed += 1  # it did not hear us, or we did not hear its answer
            if self._failed > TRIES:
                self._goodbye()
            else:
                self._begin()
        elif not self._asks and not self._next and now - self._heard > GIVE_UP_S + 60:
            self._goodbye()
