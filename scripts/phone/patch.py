"""A call between two stations: the two modems on one wire, without the printer.

Each modem speaks the language of the printer's line device: it is told `tx ...` events
about the far end's carrier and `far ...` events about its own, and it answers with line
commands (`at=NS ring|v21|hs|hangup ...`). A Patch turns one modem's commands into the other
one's events, with the durations the signals would have on a real wire. Its clock is the
wall clock, so a slow printer has no part in such a call.

A caller may say "another page follows" and hang up: Magic Cap does after every card, and
Windows 2000 throws a page away whose call did not end. The Patch then stays on the line in
the caller's place and asks "was that the last page" until the other end says yes.
"""

from __future__ import annotations

import heapq
import itertools
import time

NS = 1_000_000_000
V21_FLAGS_NS = NS  # T.30: one second of flags before the first frame
MPS, EOM, DCN = 0x4E, 0x8E, 0xFA  # T.30's words, without their X bit
ASK_NS = 4 * NS  # T4 is 3 s, and the question itself takes one
ASKS = 8
HS_FLAGS = 25  # bytes of flags before the first high-speed HDLC frame


def rate_of(mod: str) -> int:
    return 300 if mod == "v21" else int(mod.rsplit("-", 1)[1])


def training_ns(mod: str, short: bool) -> int:
    """The time before the first data bit (T.30 allows 1.4 s for V.17's long training)."""
    if mod.startswith("v17"):
        return (150 if short else 1400) * 1_000_000
    return 250_000_000 if mod.startswith("v29") else 900_000_000


def word(frame: str) -> int:
    """The third byte of a V.21 frame: what it says."""
    return int(frame[4:6] or "0", 16) & 0xFE


class Gone:
    """A caller that has left; the Patch speaks for it."""

    now = 0

    def line_event(self, t, text) -> None: ...

    def tick(self, now) -> None: ...


class Patch:
    """`caller` and `called` are modems; `advance()` moves the call to the present."""

    def __init__(self, caller, called, clock=time.monotonic_ns) -> None:
        self.ends = (caller, called)
        self._clock = clock
        self._zero = clock() - max(caller.now, called.now)
        self._queue: list = []
        self._order = itertools.count()
        self._pages: list = []  # [receiver, start, end, data, bytes given]
        self._sent = 0  # when the last carrier ends
        self.over = False
        self.left = None  # the caller that hung up in the middle of its own sentence
        self._more = False  # the caller promised another page
        self._asks, self._next_ask = 0, 0

    def now(self) -> int:
        return self._clock() - self._zero

    def far(self, modem):
        return self.ends[1] if modem is self.ends[0] else self.ends[0]

    # -- what a modem does to the line -------------------------------------------------------------
    def command(self, modem, cmd: str) -> None:
        at, text = cmd.split(" ", 1)
        t = int(at[3:])
        verb, _, rest = text.partition(" ")
        far = self.far(modem)
        if modem is self.left:
            return
        if modem is self.ends[0] and self._more and self.leaves(t, modem, verb, rest):
            return
        if verb == "ring":
            self.at(t, far, "state dialling -> ringback")
        elif text == "set answer connect":
            self.at(t, far, "answered in ringback")
        elif verb == "v21":
            frames = rest.split("/")
            self.frames(t, modem, "v21", frames, V21_FLAGS_NS)
            if modem is self.ends[0]:
                self._more = word(frames[-1]) in (MPS, EOM)
            elif self.left:
                self.goodbye()
        elif verb == "hs":
            self._more = self._more and modem is not self.ends[0]
            self.fast(t, modem, rest.split(" "))
        elif verb == "hangup":
            # The caller's OK comes a little early (exchange.py): its goodbye still arrives.
            self.at(max(t, self._sent), far, "call cleared by the far end")
            self.over = True

    def leaves(self, t: int, modem, verb: str, rest: str) -> bool:
        """The caller goes although it promised a page: it hears itself, the far end does not."""
        if verb == "v21" and word(rest.split("/")[-1]) == DCN:
            end = t + V21_FLAGS_NS + (len(rest) // 2 + 3) * 8 * NS // 300
            self.at(t, modem, f"far v21 on end={end}")
            self.at(end, modem, "far v21 off")
        elif verb != "hangup":
            return False
        self.left, self._more = modem, False
        self.ends = (Gone(), self.ends[1])
        self._next_ask = t
        return True

    def ask(self, now: int) -> None:
        self._asks += 1
        self._next_ask = now + ASK_NS
        if self._asks > ASKS:
            self.goodbye()
            return
        self.frames(now, self.ends[0], "v21", ["ff132f"], V21_FLAGS_NS)

    def goodbye(self) -> None:
        self.frames(max(self.now(), self._sent) + NS // 10, self.ends[0], "v21", ["ff13fb"], V21_FLAGS_NS)
        self.at(self._sent, self.ends[1], "call cleared by the far end")
        self.over = True

    def at(self, t: int, modem, text: str) -> None:
        heapq.heappush(self._queue, (t, next(self._order), modem, text))

    def carrier(self, t: int, end: int, modem, mod: str, hdlc: int) -> None:
        self._sent = max(self._sent, end)
        self.at(t, modem, f"far {mod} on end={end}")
        self.at(t, self.far(modem), f"tx on {mod} hdlc={hdlc} cts={t}")
        self.at(end, self.far(modem), f"tx off {mod}")
        self.at(end, modem, f"far {mod} off")

    def frames(self, t: int, modem, mod: str, frames: list[str], lead: int) -> None:
        end = t + lead
        for f in frames:
            end += (len(f) // 2 + 3) * 8 * NS // rate_of(mod)  # with its FCS and flag
            self.at(end, self.far(modem), f"tx frame {f}")
        self.carrier(t, end, modem, mod, 1)

    def fast(self, t: int, modem, words: list[str]) -> None:
        mod, data = words[0], words[-1]
        lead = training_ns(mod, "short" in words[1:-1])
        if "hdlc" in words[1:-1]:
            self.frames(t, modem, mod, data.split("/"), lead + HS_FLAGS * 8 * NS // rate_of(mod))
            return
        page = bytes(int(data[6:])) if data.startswith("zeros:") else bytes.fromhex(data)
        end = t + lead + len(page) * 8 * NS // rate_of(mod)
        self._pages.append([self.far(modem), t + lead, end, page, 0])
        self.carrier(t, end, modem, mod, 0)

    # -- time --------------------------------------------------------------------------------------
    def advance(self) -> int:
        """Deliver what is due; the call's time."""
        now = self.now()
        while self._queue and self._queue[0][0] <= now:
            t, _, modem, text = heapq.heappop(self._queue)
            self.give_pages(t)
            modem.line_event(t, text)
        self.give_pages(now)
        if self.left and not self.over and now >= self._next_ask:
            self.ask(now)
        for modem in (*self.ends, self.left):
            if modem is not None:
                modem.tick(now)
        return now

    def give_pages(self, t: int) -> None:
        """Page data arrives at the speed of the line, not in one burst."""
        for p in self._pages:
            to, start, end, page, given = p
            due = len(page) if t >= end else max(0, (t - start) * len(page) // max(1, end - start))
            if due > given:
                to.unit_data(page[given:due], t)
                p[4] = due
        self._pages = [p for p in self._pages if p[4] < len(p[3])]
