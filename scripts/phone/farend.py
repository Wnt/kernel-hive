"""A fax end of the exchange's own on a line (faxend.py), in the line's own time.

To the exchange it is a modem like the others (modem.py): it is told what the far end does
(`line_event`, `unit_data`) and gives line commands (`take_cmds`). It takes a call and keeps the
fax (`_keep`), and it calls with the first fax of its `outbox`. SoundModem (soundmodem.py), the
printer's fax memory (memory.py) and its outgoing faxes (outgoing.py) are made of it.
"""

from __future__ import annotations

import functools
import time
import traceback

from ecm import FCD, EcmPage, corrected, offered
from faxend import ANY_FAX, Fax, Receiver, Sender

NS = 1_000_000_000
TURN_NS = 75_000_000
MS = 1_000_000
CED_AT_NS, CED_NS = 200 * MS, 3000 * MS  # T.30: a short silence, then the answer tone
ANSWER_S = 4.0  # the caller hears a ring first
CALL_S = 90.0  # nobody picks up
STUCK_S = 1800.0  # the same on the wall clock, for a printer that is busy drawing
PRINTER_S = 25.0  # it draws the page before it answers
AGAIN_S, TRIES = 20.0, 4
BUSY_AGAIN_S, BUSY_TRIES = 50.0, 20  # a long fax ends in a quarter of an hour


def guarded(method):
    """What goes wrong in here ends this line's call, not the exchange."""

    @functools.wraps(method)
    def call(self, *args):
        try:
            method(self, *args)
        except Exception as e:
            self._fault(e)

    return call


class Far:
    """A fax end's voice in line commands. With `ecm` a page goes out in error correction mode, if
    the far end offers it; to the Sender it is an ordinary page."""

    def __init__(self, line: FarEnd, ecm: bool = False) -> None:
        self.line, self.ecm = line, ecm
        self.offered = self.on = False
        self.page: EcmPage | None = None  # on the line, or its last question is being answered
        self.told = False  # the Sender knows that it is out
        self.pages = 0

    def frames(self, frames: list[bytes]) -> None:
        new = [corrected(f) for f in frames]
        if any(new):
            self.on, self.page = self.ecm and self.offered, None
            if self.on:
                frames = [n or f for n, f in zip(new, frames)]
        elif self.page is not None and len(frames) == 1 and frames[0][2] & 0x0F == 0x0F:  # MPS, EOP, EOM
            frames = [self.page.ask_last(frames[0][2])]
        self.line._say("v21 " + "/".join(f.hex() for f in frames))

    def fast(self, mod: str, short: bool, data: bytes) -> None:
        if self.on and data.strip(b"\0"):
            self.page = EcmPage({"mod": mod, "short": short, "data": bytearray(data)}, self.pages)
            self.page.ended, self.told = True, False
            self.page.end = max(self.line.now, self.line.line_end + TURN_NS)
            self.feed()
            return
        what = data.hex() if data.strip(b"\0") else f"zeros:{len(data)}"
        self.line._say(f"hs {mod}{' short' if short and mod.startswith('v17') else ''} {what}")

    def expect(self, mod: str, short: bool) -> None:
        pass

    def hangup(self) -> None:
        self.line._cmd("hangup")
        self.line._far_over()

    # -- a page with error correction --------------------------------------------------------------
    def feed(self) -> None:
        page = self.page
        if page is None or page.failed:
            return
        piece = page.next(self.line.now)
        if piece:
            self.line._cmds.append(f"at={max(self.line.now, page.end)} {piece}")
        elif page.failed:
            self.line.far.give_up()
        elif page.over() and not self.told:
            self.told = True
            self.line._note("page sent", bytes=page.sent, blocks=page.block + 1, again=page.again)
            self.line.far.sent()

    def busy(self) -> bool:
        """The page has something to say itself: the Sender's patience does not run."""
        return self.page is not None and (not self.told or self.page.question is None or bool(self.page.busy_until))

    def carrier(self, t: int, w: list[str]) -> bool:
        """Our own signal began or ended: whether it was the page's."""
        page = self.page
        if page is None or not page.out:
            return False
        if w[2] == "on":
            page.started(int(w[-1][4:]))
        else:
            page.stopped()
            self.line.line_end = max(self.line.line_end, t)
        self.feed()
        return True

    def heard(self, frame: bytes, t: int) -> bool:
        """The far end's word: whether it was the page's business."""
        self.offered = self.offered or offered(frame)
        page = self.page
        if page is None or not page.question:
            return False
        say = page.answered(frame, t)
        if say:
            self.line._cmds.append(f"at={max(self.line.now, page.end)} {say}")
        if say or not page.last or page.question is None:
            self.feed()
            return True
        self.page, self.pages = None, self.pages + 1
        return False


class FarEnd:
    keeps = True  # it takes a fax for its machine whatever the machine does
    ecm = False
    offhook = False
    broken = False

    def __init__(self, number: str = "", clock=time.monotonic) -> None:
        self.number, self.clock = number, clock
        self.dis = ANY_FAX  # what callers are told that the machine can do
        self.log: list = []
        self.rx_data: list = []
        self.tx_data: list = []
        self.s: dict = {}
        self.unit_frames: list = []
        self.unit_tx: dict | None = None  # the printer's carrier: exchange.py fetches a page's bytes
        self.now = self.line_end = self.far_busy_until = 0
        self.xoff_until = 0.0
        self.mode, self.wait, self.tx, self.rings = "cmd", None, None, 0
        self.call: str | None = None  # dialling, ringing-in, up
        self.dialled = ""
        self.far: Receiver | Sender | None = None
        self.voice: Far | None = None
        self.outbox: list[Fax] = []
        self._cmds: list[str] = []
        self._since = 0.0
        self._rang: int | None = None  # when it began to ring, in the line's time

    def faxes(self) -> int:
        """Those that wait here, either way."""
        return len(self.outbox)

    def waiting(self) -> int:
        """Those that wait for this line's own machine."""
        return 0

    def _note(self, what: str, **kw) -> None:
        self.log.append({"t": self.now, "what": what, **kw})

    def _cmd(self, text: str) -> None:
        self._cmds.append(f"at={self.now} {text}")

    def _say(self, text: str) -> None:
        """A signal of ours, 75 ms after the last one on the line."""
        self._cmds.append(f"at={max(self.now, self.line_end + TURN_NS)} {text}")

    def take_cmds(self) -> list[str]:
        out, self._cmds = self._cmds, []
        return out

    def take_out(self) -> bytes:
        return b""

    def dte_in(self, data: bytes, now: int) -> None:
        pass

    def reset_settings(self) -> None:
        pass

    # -- faxes -------------------------------------------------------------------------------------
    def _keep(self, fax: Fax) -> None:
        """A fax came in."""
        raise NotImplementedError

    def hand_to(self, other: FarEnd) -> None:
        """The number we dial is another line that keeps faxes: it gets the pages at once. A call
        between two ends of our own would only take the time of the page once more. What the last
        machine cannot do, the Sender that calls it puts right."""
        fax, self.call = self.outbox[0], None
        other._note("fax kept for the machine", pages=len(fax.pages))
        other._keep(Fax(list(fax.pages), fax.sender))
        self._delivered(self.outbox.pop(0))

    def _delivered(self, fax: Fax) -> None:
        self._note("fax delivered", number=fax.number)

    def _later(self, box: list[Fax], end: Receiver | Sender | None = None, busy: bool = False) -> None:
        """The first fax of the box did not go through, or not all of it."""
        fax = box[0]
        if isinstance(end, Sender):
            del fax.pages[: end.at]
        if busy:
            fax.busy, fax.again = fax.busy + 1, self.clock() + BUSY_AGAIN_S
        else:
            fax.tries, fax.again = fax.tries + 1, self.clock() + AGAIN_S
        to = fax.number if box is self.outbox else self.number
        self._note("not delivered", to=to, tries=fax.tries, busy=fax.busy)
        if self._hopeless(fax):
            box.pop(0)
            self._note("FAX DROPPED", to=to, pages=len(fax.pages))

    def _hopeless(self, fax: Fax) -> bool:
        return fax.tries >= TRIES or fax.busy >= BUSY_TRIES

    def _fault(self, e: Exception) -> None:
        self._note("FAULT", error=repr(e), where=traceback.format_exc().splitlines()[-3:-1])
        far, call = self.far, self.call
        self.far = self.voice = self.call = self.unit_tx = None
        self.unit_frames = []
        self._cmds = []
        if call:
            self._cmd("hangup")
        if (isinstance(far, Sender) or call == "dialling") and self.outbox:
            self._later(self.outbox, far)

    # -- the line ----------------------------------------------------------------------------------
    @guarded
    def line_event(self, t: int, text: str) -> None:
        self.now = max(self.now, t)
        w = text.split()
        if text.startswith("state ") and text.endswith("-> ringback"):
            if self.call is None:
                self.call, self._since, self._rang = "ringing-in", self.clock(), t
                self._note("a call comes in")
        elif text == "state idle -> ringing" and self.call == "dialling":
            self._rang = t
        elif text.startswith("ring ignored") and self.call == "dialling":
            self.call = None
            self._cmd("hangup")
            self._later(self.outbox, busy=True)
        elif text.startswith("answered in ring"):
            if self.call == "dialling":
                self.call = "up"
                self.voice = Far(self, self.ecm)
                self.far = Sender(self.voice, lambda: self.now / NS, self.outbox[0], PRINTER_S)
        elif text == "hook on" or text.startswith("call cleared"):
            if self.call:
                self._far_over()
        elif self.far is None or w[0] == "far" and w[2] in ("on", "off") and self.voice.carrier(t, w):
            return
        elif w[0] == "far" and w[2] == "off":  # the printer's line adds what it delivered
            self.line_end = t
            self.far.sent()
        elif w[:2] == ["tx", "on"]:
            self.unit_tx = {"mod": w[2], "hdlc": "hdlc=1" in w[3:]}
        elif w[:2] == ["tx", "frame"]:
            if "truncated" not in w[3:]:
                if not w[2].startswith(FCD.hex()):  # not each 256 bytes of a page
                    self._note("far end says", frame=w[2])
                self.unit_frames.append(bytes.fromhex(w[2]))
        elif w[:2] == ["tx", "off"]:
            tx, self.unit_tx = self.unit_tx, None
            self.line_end = t
            frames, self.unit_frames = self.unit_frames, []
            for f in frames:  # not before its carrier ends: we would answer into it
                if self.far is not None and not self.voice.heard(f, t):
                    self.far.frame(f)
            if tx and tx["mod"] != "v21" and not tx["hdlc"] and self.far is not None:
                self.far.fast_off()

    @guarded
    def unit_data(self, data: bytes, t: int) -> None:
        self.now = max(self.now, t)
        if self.far is not None:
            self.far.data(data)

    def _far_over(self) -> None:
        far, call = self.far, self.call
        self.far = self.voice = self.call = self.unit_tx = None
        self.unit_frames = []
        if isinstance(far, Receiver) and far.fax.pages:
            self._note("fax kept for the machine", pages=len(far.fax.pages))
            self._keep(far.fax)
        elif isinstance(far, Sender) and far.done:
            self._delivered(self.outbox.pop(0))
        elif isinstance(far, Sender) or call == "dialling":
            self._later(self.outbox, far)

    def _hangup(self) -> None:
        """The exchange refuses the call, or lost the machine."""
        if self.call == "up":
            self._cmd("hangup")
        self.call = self.far = self.voice = self.unit_tx = None
        self.unit_frames = []

    def _result(self, word: str) -> None:
        self._note("refused", word=word)
        self._later(self.outbox, busy=word == "BUSY")

    def drop(self, t: int) -> None:
        """The printer went away."""
        self.line_event(t, "call cleared: line lost")
        self._cmds = []

    def _answer(self) -> None:
        """Computers take our first words as they come. The printer hears nothing of a call
        before the 2100 Hz tone, and its line is through only at the time set here."""
        self.call = "up"
        ms = max(1, -(-(self.now - self._rang) // MS))
        self._cmd(f"set answer-after-ms {ms}")
        self._cmd("set answer connect")
        tone = self._rang + ms * MS + CED_AT_NS
        self._cmds += [f"at={tone} tone 2100 0 0 0", f"at={tone + CED_NS} tone off"]
        self.line_end = tone + CED_NS

    @guarded
    def tick(self, now: int) -> None:
        self.now = max(self.now, now)
        self._tick()

    def _tick(self) -> None:
        wall = self.clock()
        if self.far is not None:
            self.voice.feed()
            if self.far is not None:
                if self.voice.busy():
                    self.far.not_yet()
                else:
                    self.far.tick()
        late = wall - self._since
        if self.call == "ringing-in" and late > ANSWER_S:
            self._answer()
            self.voice = Far(self)
            self.far = self._receiver()
        elif self.call == "dialling" and self._nobody(late):
            self._cmd("hangup")
            self._far_over()
        elif self.call is None and self.outbox and wall >= self.outbox[0].again:
            self.dialled, self.call = self.outbox[0].number, "dialling"
            self._since, self._rang = wall, None
            self._cmd("ring 0 cng")

    def _receiver(self) -> Receiver:
        return Receiver(self.voice, lambda: self.now / NS, self.dis, self.number)

    def _nobody(self, late: float) -> bool:
        """Nobody picks up. The printer's phone rings in its own time, which may stand almost still."""
        if self._rang is None or late > STUCK_S:
            return late > CALL_S
        return self.now - self._rang > CALL_S * NS
