"""The line of a machine that is its own fax modem and speaks sound: the DataRover 840.

What comes through its socket is not AT commands: it is the phone line itself, 16-bit
big-endian samples, 7200 a second, in both directions. The machine sends them while it is off
the hook, and gets one back for each, so its own clock is the clock of the sound. That clock
is not the wall's: an emulator is slower for a moment and faster for the next. A fax machine
gives up on an answer after three seconds, the printer draws a page before it says a word, and
neither can be asked to wait for the other.

So the exchange takes a fax from one side whole and then gives it to the other. It has two
fax ends of its own (faxend.py). The near one talks to the machine in sound, in the
machine's time; the far one is, to the exchange, a modem like the others (modem.py): it is
told what the far end does (`line_event`, `unit_data`) and gives line commands (`take_cmds`).
For the machine it is also the central office: dial tone, touch tones, ringback, busy, and
the bell (`bell(on)`, a line of the emulator's control socket).
"""

from __future__ import annotations

import functools
import time
import traceback

import numpy as np
from faxend import ANY_FAX, Fax, Receiver, Sender
from pump import LINE_RATE, V21, Listener, Speaker

NS = 1_000_000_000
CUSHION = 144  # samples sent ahead, 20 ms: the emulator waits for each word it lacks
TURN_NS = 75_000_000
MS = 1_000_000
CED_AT_NS, CED_NS = 200 * MS, 3000 * MS  # T.30: a short silence, then the answer tone
HOOK_S = 2.0  # no samples for so long: it hung up, and is not just an emulator held up
DIALLED_S = 1.5  # after the last digit
RING_ON_S, RING_S, RING_FOR_S = 2.0, 6.0, 60.0
RINGBACK_S = 2.5
ANSWER_S = 4.0  # the caller hears a ring first
CALL_S = 90.0  # nobody picks up
PRINTER_S = 25.0  # it draws the page before it answers
AGAIN_S, TRIES = 20.0, 4
BUSY_AGAIN_S, BUSY_TRIES = 50.0, 20  # a long fax ends in a quarter of an hour
LEAD_FLAGS = 37  # T.30: a second of V.21 flags


def guarded(method):
    """What goes wrong in here ends this machine's call, not the exchange."""

    @functools.wraps(method)
    def call(self, *args):
        try:
            method(self, *args)
        except Exception as e:
            self._fault(e)

    return call


class Near:
    """A fax end's voice in the machine's ear."""

    def __init__(self, line: SoundModem) -> None:
        self.line = line

    def frames(self, frames: list[bytes]) -> None:
        c = self.line.speaker.start(V21, True, lead=LEAD_FLAGS)
        for f in frames:
            c.add_frame(f)
            self.line._note("hears", frame=f.hex())
        c.finish()

    def fast(self, mod: str, short: bool, data: bytes) -> None:
        c = self.line.speaker.start(mod, False, short and mod.startswith("v17"))
        c.add_data(data)
        c.finish()

    def expect(self, mod: str, short: bool) -> None:
        self.line.listener.expect(mod, short)

    def hangup(self) -> None:
        pass  # the machine hangs up by itself


class Far:
    """The same in line commands."""

    def __init__(self, line: SoundModem) -> None:
        self.line = line

    def frames(self, frames: list[bytes]) -> None:
        self.line._say("v21 " + "/".join(f.hex() for f in frames))

    def fast(self, mod: str, short: bool, data: bytes) -> None:
        what = data.hex() if data.strip(b"\0") else f"zeros:{len(data)}"
        self.line._say(f"hs {mod}{' short' if short and mod.startswith('v17') else ''} {what}")

    def expect(self, mod: str, short: bool) -> None:
        pass

    def hangup(self) -> None:
        self.line._cmd("hangup")
        self.line._far_over()


class SoundModem:
    sound = True

    def __init__(self, number: str = "", bell=lambda on: None, clock=time.monotonic) -> None:
        self.number, self.bell, self.clock = number, bell, clock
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
        # the far side
        self.call: str | None = None  # dialling, ringing-in, up
        self.dialled = ""
        self.far: Receiver | Sender | None = None
        self.outbox: list[Fax] = []
        self._cmds: list[str] = []
        self._since = 0.0
        self._rang = 0  # when it began to ring, in the line's time
        # the machine's side
        self.inbox: list[Fax] = []
        self.offhook = False
        self.near: Receiver | Sender | None = None
        self.ringing_since: float | None = None
        self._bell_on = False
        self.broken = False  # the exchange is to plug it in again
        self._out = bytearray()
        self._odd = b""
        self.speaker, self.listener = Speaker(), Listener()

    def faxes(self) -> int:
        return len(self.inbox) + len(self.outbox)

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
        out, self._out = bytes(self._out), bytearray()
        return out

    def reset_settings(self) -> None:
        pass

    # -- the machine's receiver and bell -----------------------------------------------------------
    def near_s(self) -> float:
        """The machine's own time, since it lifted the receiver."""
        return self._samples / LINE_RATE

    def _pick_up(self) -> None:
        self.offhook, self.near = True, None
        self.speaker, self.listener = Speaker(), Listener()
        self._samples = self._answer_at = 0
        self._speaking = False
        self._digits, self._asked = "", ""
        self._last_digit = 0.0
        self._out += np.zeros(CUSHION, ">i2").tobytes()
        if self.ringing_since is not None:
            self._stop_ringing()
            self._note("answered")
            self.listener.digits = False
            self.near = Sender(Near(self), self.near_s, self.inbox[0])
        else:
            self._note("off the hook")
            self.speaker.set_tone("dial")

    def _on_hook(self) -> None:
        self._note("on the hook")
        near, self.near, self.offhook = self.near, None, False
        self.listener.close()
        self.speaker.stop()
        self._odd = b""
        if isinstance(near, Sender) and near.done:
            self.inbox.pop(0)
        elif isinstance(near, Sender):
            self._later(self.inbox, near)
        elif near is not None and near.fax.pages:
            near.fax.number = self._digits
            self.outbox.append(near.fax)

    def _later(self, box: list[Fax], end: Receiver | Sender | None = None, busy: bool = False) -> None:
        """The first fax of the box did not go through, or not all of it."""
        fax = box[0]
        if isinstance(end, Sender):
            del fax.pages[: end.at]
        if busy:
            fax.busy, fax.again = fax.busy + 1, self.clock() + BUSY_AGAIN_S
        else:
            fax.tries, fax.again = fax.tries + 1, self.clock() + AGAIN_S
        to = self.number if box is self.inbox else fax.number
        self._note("not delivered", to=to, tries=fax.tries, busy=fax.busy)
        if fax.tries >= TRIES or fax.busy >= BUSY_TRIES:
            box.pop(0)
            self._note("FAX DROPPED", to=to, pages=len(fax.pages))

    def _fault(self, e: Exception) -> None:
        self._note("FAULT", error=repr(e), where=traceback.format_exc().splitlines()[-3:-1])
        near, far, call = self.near, self.far, self.call
        self.near = self.far = self.call = self.unit_tx = None
        self.unit_frames = []
        self.offhook, self.broken = False, True
        self._out, self._odd = bytearray(), b""
        self._cmds = []
        if call:
            self._cmd("hangup")
        self._stop_ringing()
        if isinstance(near, Sender) and self.inbox:
            self._later(self.inbox, near)
        if (isinstance(far, Sender) or call == "dialling") and self.outbox:
            self._later(self.outbox, far)

    def _set_bell(self, on: bool) -> None:
        if on != self._bell_on:
            self._bell_on = on
            self.bell(on)

    def _stop_ringing(self) -> None:
        self.ringing_since = None
        self._set_bell(False)

    @guarded
    def dte_in(self, data: bytes, now: int) -> None:
        self.now = max(self.now, now)
        data = self._odd + data
        n = len(data) // 2
        self._odd = data[2 * n :]
        if not self.offhook:
            self._pick_up()
        self._last_sample = self.clock()
        self._samples += n
        for what, value in self.listener.write(np.frombuffer(data[: 2 * n], ">i2")):
            if what == "digit" and self.near is None:
                self.speaker.set_tone("")
                self._digits += value
                self._last_digit = self.near_s()
            elif self.near is None:
                continue
            elif what == "frame":
                self._note("says", frame=value.hex())
                self.near.frame(value)
            elif what == "data":
                self.near.data(value)
            elif what == "off" and value != V21:
                self.near.fast_off()
        self._near_tick()
        self._out += self.speaker.read(n).astype(">i2").tobytes()
        speaking = self.speaker.carrier is not None
        if self._speaking and not speaking and self.near:
            self.near.sent()
            speaking = self.speaker.carrier is not None
        self._speaking = speaking

    def _near_tick(self) -> None:
        now = self.near_s()
        if self.near is not None:
            self.near.tick()
        elif self._answer_at:
            if now > self._answer_at:
                self.speaker.set_tone("")
                self.near = Receiver(Near(self), self.near_s, ANY_FAX, self._digits)
        elif not self._asked and len(self._digits) >= 7 and now - self._last_digit > DIALLED_S:
            self._asked = self._digits
            self.listener.digits = False
            self._note("dialled", number=self._digits)
            self._cmd("reach " + self._digits)

    @guarded
    def reached(self, yes: bool) -> None:
        self.speaker.set_tone("ringback" if yes else "busy")
        self._answer_at = self.near_s() + RINGBACK_S if yes else 0

    # -- the far end -------------------------------------------------------------------------------
    @guarded
    def line_event(self, t: int, text: str) -> None:
        self.now = max(self.now, t)
        w = text.split()
        if text.startswith("state ") and text.endswith("-> ringback"):
            if self.call is None:
                self.call, self._since, self._rang = "ringing-in", self.clock(), t
                self._note("a call comes in")
        elif text.startswith("answered in ring"):
            if self.call == "dialling":
                self.call = "up"
                self.far = Sender(Far(self), lambda: self.now / NS, self.outbox[0], PRINTER_S)
        elif text == "hook on" or text.startswith("call cleared"):
            if self.call:
                self._far_over()
        elif self.far is None:
            return
        elif w[0] == "far" and w[2] == "off":  # the printer's line adds what it delivered
            self.line_end = t
            self.far.sent()
        elif w[:2] == ["tx", "on"]:
            self.unit_tx = {"mod": w[2], "hdlc": "hdlc=1" in w[3:]}
        elif w[:2] == ["tx", "frame"]:
            if "truncated" not in w[3:]:
                self._note("far end says", frame=w[2])
                self.unit_frames.append(bytes.fromhex(w[2]))
        elif w[:2] == ["tx", "off"]:
            tx, self.unit_tx = self.unit_tx, None
            self.line_end = t
            frames, self.unit_frames = self.unit_frames, []
            for f in frames:  # not before its carrier ends: we would answer into it
                if self.far is not None:
                    self.far.frame(f)
            if tx and tx["mod"] != V21 and not tx["hdlc"]:
                self.far.fast_off()

    @guarded
    def unit_data(self, data: bytes, t: int) -> None:
        self.now = max(self.now, t)
        if self.far is not None:
            self.far.data(data)

    def _far_over(self) -> None:
        far, call = self.far, self.call
        self.far = self.call = self.unit_tx = None
        self.unit_frames = []
        if isinstance(far, Receiver) and far.fax.pages:
            self._note("fax kept for the machine", pages=len(far.fax.pages))
            self.inbox.append(far.fax)
        elif isinstance(far, Sender) and far.done:
            self._note("fax delivered", number=self.outbox.pop(0).number)
        elif isinstance(far, Sender) or call == "dialling":
            self._later(self.outbox, far)

    def _hangup(self) -> None:
        """The exchange refuses the call, or lost the machine."""
        if self.call == "up":
            self._cmd("hangup")
        self.call, self.far, self.unit_tx = None, None, None
        self.unit_frames = []
        self._stop_ringing()

    def _result(self, word: str) -> None:
        self._note("refused", word=word)
        self._later(self.outbox, busy=word == "BUSY")

    def drop(self, t: int) -> None:
        """The printer went away. What the machine asked meanwhile still wants its answer."""
        self.line_event(t, "call cleared: line lost")
        self._cmds = [c for c in self._cmds if " reach " in c]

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

    # -- time --------------------------------------------------------------------------------------
    @guarded
    def tick(self, now: int) -> None:
        self.now = max(self.now, now)
        wall = self.clock()
        if self.offhook and wall - self._last_sample > HOOK_S:
            self._on_hook()
        if self.far is not None:
            self.far.tick()
        late = wall - self._since
        if self.call == "ringing-in" and late > ANSWER_S:
            self._answer()
            self.far = Receiver(Far(self), lambda: self.now / NS, self.dis, self.number)
        elif self.call == "dialling" and late > CALL_S:
            self._cmd("hangup")
            self._far_over()
        elif self.call is None and self.outbox and wall >= self.outbox[0].again:
            self.dialled, self.call, self._since = self.outbox[0].number, "dialling", wall
            self._cmd("ring 0 cng")
        if self.ringing_since is not None:
            self.rings = int((wall - self.ringing_since) / RING_S) + 1
            self._set_bell((wall - self.ringing_since) % RING_S < RING_ON_S)
            if wall - self.ringing_since > RING_FOR_S:
                self._stop_ringing()
                self._later(self.inbox)
        elif self.inbox and not self.offhook and wall >= self.inbox[0].again:
            self.ringing_since = wall
            self._note("rings", pages=len(self.inbox[0].pages))


__all__ = ["LINE_RATE", "SoundModem"]
