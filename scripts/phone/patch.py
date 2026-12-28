"""A call between two stations: the two modems on one wire, without the printer.

Each modem speaks the language of the printer's line device: it is told `tx ...` events
about the far end's carrier and `far ...` events about its own, and it answers with line
commands (`at=NS ring|v21|hs|hangup ...`). A Patch turns one modem's commands into the other
one's events, with the durations the signals would have on a real wire. Its clock is the
wall clock, so a slow printer has no part in such a call.
"""

from __future__ import annotations

import heapq
import itertools
import time

NS = 1_000_000_000
V21_FLAGS_NS = NS  # T.30: one second of flags before the first frame
HS_FLAGS = 25  # bytes of flags before the first high-speed HDLC frame


def rate_of(mod: str) -> int:
    return 300 if mod == "v21" else int(mod.rsplit("-", 1)[1])


def training_ns(mod: str, short: bool) -> int:
    """The time before the first data bit (T.30 allows 1.4 s for V.17's long training)."""
    if mod.startswith("v17"):
        return (150 if short else 1400) * 1_000_000
    return 250_000_000 if mod.startswith("v29") else 900_000_000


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
        if verb == "ring":
            self.at(t, far, "state dialling -> ringback")
        elif text == "set answer connect":
            self.at(t, far, "answered in ringback")
        elif verb == "v21":
            self.frames(t, modem, "v21", rest.split("/"), V21_FLAGS_NS)
        elif verb == "hs":
            self.fast(t, modem, rest.split(" "))
        elif verb == "hangup":
            # The caller's OK comes a little early (exchange.py): its goodbye still arrives.
            self.at(max(t, self._sent), far, "call cleared by the far end")
            self.over = True

    def at(self, t: int, modem, text: str) -> None:
        heapq.heappush(self._queue, (t, next(self._order), modem, text))

    def carrier(self, t: int, end: int, modem, mod: str, hdlc: int, more: bool = False) -> None:
        self._sent = max(self._sent, end)
        self.at(t, modem, f"far {mod} on end={end}")
        if not more:
            self.at(t, self.far(modem), f"tx on {mod} hdlc={hdlc} cts={t}")
        self.at(end, self.far(modem), f"tx off {mod}")
        self.at(end, modem, f"far {mod} off")

    def goes_on(self, t: int, far, mod: str) -> bool:
        """Whether this is the next piece of a page (paging.py): the far end hears one carrier."""
        for k, (at, _, modem, text) in enumerate(self._queue):
            if at == t and modem is far and text == f"tx off {mod}":
                del self._queue[k]
                heapq.heapify(self._queue)
                return True
        return False

    def frames(self, t: int, modem, mod: str, frames: list[str], lead: int) -> None:
        end = t + lead
        for f in frames:
            end += (len(f) // 2 + 3) * 8 * NS // rate_of(mod)  # with its FCS and flag
            self.at(end, self.far(modem), f"tx frame {f}")
        self.carrier(t, end, modem, mod, 1)

    def fast(self, t: int, modem, words: list[str]) -> None:
        mod, data = words[0], words[-1]
        more = "train=0" in words and self.goes_on(t, self.far(modem), mod)
        lead = 0 if "train=0" in words else training_ns(mod, "short" in words[1:-1])
        if "hdlc" in words[1:-1]:
            self.frames(t, modem, mod, data.split("/"), lead + HS_FLAGS * 8 * NS // rate_of(mod))
            return
        page = bytes(int(data[6:])) if data.startswith("zeros:") else bytes.fromhex(data)
        end = t + lead + len(page) * 8 * NS // rate_of(mod)
        self._pages.append([self.far(modem), t + lead, end, page, 0])
        self.carrier(t, end, modem, mod, 0, more)

    # -- time --------------------------------------------------------------------------------------
    def advance(self) -> int:
        """Deliver what is due; the call's time."""
        now = self.now()
        while self._queue and self._queue[0][0] <= now:
            t, _, modem, text = heapq.heappop(self._queue)
            self.give_pages(t)
            modem.line_event(t, text)
        self.give_pages(now)
        for modem in self.ends:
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
