"""The line of a machine that is its own fax modem and speaks sound: the DataRover 840.

What comes through its socket is not AT commands: it is the phone line itself, 16-bit
big-endian samples, 7200 a second, in both directions. The machine sends them while it is off
the hook, and gets one back for each, so its own clock is the clock of the sound. That clock
is not the wall's: an emulator is slower for a moment and faster for the next. A fax machine
gives up on an answer after three seconds, the printer draws a page before it says a word, and
neither can be asked to wait for the other.

So the exchange takes a fax from one side whole and then gives it to the other. It has two
fax ends of its own (faxend.py). The near one talks to the machine in sound, in the
machine's time; the far one is farend.py's.
For the machine it is also the central office: dial tone, touch tones, ringback, busy, and
the bell (`bell(on)`, a line of the emulator's control socket).
"""

from __future__ import annotations

import time

import numpy as np
from farend import FarEnd, guarded
from faxend import ANY_FAX, Fax, Receiver, Sender
from pump import LINE_RATE, V21, Listener, Speaker

CUSHION = 144  # samples sent ahead, 20 ms: the emulator waits for each word it lacks
HOOK_S = 2.0  # no samples for so long: it hung up, and is not just an emulator held up
DIALLED_S = 1.5  # after the last digit
RING_ON_S, RING_S, RING_FOR_S = 2.0, 6.0, 60.0
RINGBACK_S = 2.5
LEAD_FLAGS = 37  # T.30: a second of V.21 flags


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


class SoundModem(FarEnd):
    def __init__(self, number: str = "", bell=lambda on: None, clock=time.monotonic) -> None:
        super().__init__(number, clock)
        self.bell = bell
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

    def waiting(self) -> int:
        return len(self.inbox)

    def take_out(self) -> bytes:
        out, self._out = bytes(self._out), bytearray()
        return out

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

    def _keep(self, fax: Fax) -> None:
        self.inbox.append(fax)

    def _fault(self, e: Exception) -> None:
        super()._fault(e)
        near, self.near = self.near, None
        self.offhook, self.broken = False, True
        self._out, self._odd = bytearray(), b""
        self._stop_ringing()
        if isinstance(near, Sender) and self.inbox:
            self._later(self.inbox, near)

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

    # -- the far end's side ------------------------------------------------------------------------
    def _hangup(self) -> None:
        super()._hangup()
        self._stop_ringing()

    def drop(self, t: int) -> None:
        """What the machine asked meanwhile still wants its answer."""
        self.line_event(t, "call cleared: line lost")
        self._cmds = [c for c in self._cmds if " reach " in c]

    def _tick(self) -> None:
        wall = self.clock()
        if self.offhook and wall - self._last_sample > HOOK_S:
            self._on_hook()
        super()._tick()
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
