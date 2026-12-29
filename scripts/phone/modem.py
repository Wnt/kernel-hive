"""The fax modem a guest finds on its serial port: the emulator project's Class 1 modem, with
what the museum's fax programs need of a real one."""

from __future__ import annotations

import re
import time

from paging import Page

NS = 1_000_000_000
REPEATED = re.compile(rb"^(AT\+F[^\r]{0,8}\r)+", re.IGNORECASE)
EARLY_OK_NS = 250_000_000
ANSWER_NS = 4 * NS  # by then an answer has come: a question of 1.2 s and T4, 3 s, on the unit's clock
HOLD_OK_S = 5.0
MPS, EOP = b"\xff\x13\x4f", b"\xff\x13\x2f"  # "another page follows", "that was the last"
XON, XOFF = 0x11, 0x13
XOFF_S = 5.0  # an XON that never comes must not end the line for good
SOFT_FLOW = re.compile(r"&F|\\Q\d?|&K\d?", re.IGNORECASE)
GIVES_NOTHING_S = 5.0  # T.31 8.3.3: no more data for so long ends the transmission with ERROR
LOST_S = 10.0  # the far end hung up and nobody here says a word


def digits(number: str) -> str:
    return "".join(c for c in str(number) if c.isdigit())


def museum_modem(base, find_hdlc=lambda data: None):
    """The library's Class 1 modem, with what Magic Cap needs of a real one.

    * It dials `ATDT 555-0150;` and then a bare `ATD`. A `;` ends a part of the number:
      the modem answers OK and stays ready for the rest. The library would dial twice,
      the second time a number with no digits.
    * It waits 2 s of its own time for the OK after the 1.75 s training check, and gives
      up the answer that follows if the OK is late. Ours comes through a printer whose
      clock runs a little behind and a poll: so it is given EARLY_OK_NS before the end.
    * A real modem forgets what it heard while nobody listened. The library keeps the
      frames, and a fax program that missed one would get it as the answer to its next
      question: they go when the program itself speaks.
    * The printer's clock nearly stops while it draws the page it just got, and that is
      when it is asked "did you get it". A fax program waits 3 s of its own time, asks
      again on top of the answer, and reports a failure although the page was printed. A
      question repeated before its answer was due stays off the line, and its OK waits
      for the answer.
    * Windows 2000 sends XOFF when a page comes faster than it reads. To the library any
      character ends the reception: here XOFF stops the bytes to the guest and XON
      lets them go again.
    * Magic Cap says "another page follows" (MPS) after every card and hangs up, however
      long the card is: it has one page, always. Windows 2000 and FaxWorks throw such a
      page away and the printer reports an error. With `one_page` the line carries "that
      was the last page" (EOP) in its place.
    * WinFax waits 4 s for the end of its first frames. The library takes them while the
      answering tone still sounds, and they end too late. With `late_connect` the CONNECT
      comes after the tone, as a real modem gives it.
    * efax asks "did you get it" once and listens twice for 3 s. The printer can take 15 s.
      But efax waits 13.6 s for the OK of the question itself: with `patient` that OK
      comes with the answer, or after so many seconds.
    * FaxWorks sets its modem up again when its machine wakes from a long pause, and the
      call is what woke it: ATH0 and ATZ come between two rings. On a real line that ends
      nothing, since nobody has picked up. The library would forget the call; here it
      rings on.
    * A page goes on the line while the guest still gives it (paging.py). A test signal
      (all zeros) and a page in HDLC frames, error correction, are still taken whole:
      both are short.
    * Microsoft At Work Fax asks for XON and XOFF (`AT\\Q1`, `AT&K4`) and takes a modem that
      just stops reading for a dead one: it gives up after a second or two. It gets an XOFF
      when enough of its page waits here, and an XON when the line has taken it.
    * A machine that is put back to its start in the middle of a page never ends the page,
      and its serial port stays open. As T.31 says, five seconds without data end it.
      A modem whose far end has hung up goes on the hook by itself, too.
    * A guest that is held up asks twice for the carrier (`AT+FTH=3`), and the second one
      comes when the modem already takes data: it is no part of the frame.
    """

    class MuseumModem(base):
        dialled = ""
        is_hdlc = staticmethod(find_hdlc)
        one_page = late_connect = False  # exchange.json, "defaults"
        patient = 0.0
        _told = False  # the guest's own command is being carried out
        _begun = ""  # the parts of a number that ended in `;`
        _tx_ends = 0  # when the transmission on the line ends (the unit's clock)
        _said_ok = False  # its OK is out, its end is not
        xoff_until = 0.0  # the guest asked for silence
        _asked = None  # the last V.21 frames sent, with the count of frames heard by then
        _due = 0  # when their answer is late (the unit's clock)
        _page = None  # the page that is on the line and still being given
        soft_flow = False  # the guest asked for XON and XOFF
        _held = False  # and it has been told XOFF
        _lost = 0.0  # since when the far end is gone and the modem idle

        def _dial(self, rest):
            number, self._begun = self._begun + digits(rest), ""
            if rest.rstrip().endswith(";"):
                self._begun = number
                self._result("OK")
                return None
            self.dialled = number
            return super()._dial(number)

        def _answer(self):
            result = super()._answer()
            if self.late_connect and self.call == "up":
                self.xoff_until = time.monotonic() + (self.line_end - self.now) / NS
            return result

        def dte_in(self, data, now):
            if self.mode not in ("data-tx", "c2data"):  # there every byte is a page's
                for b in data:
                    if b in (XON, XOFF):
                        self.xoff_until = time.monotonic() + XOFF_S if b == XOFF else 0.0
                data = bytes(b for b in data if b not in (XON, XOFF))
            self._lost = 0.0
            return super().dte_in(data, now)

        def full(self):
            """The guest is ahead of the line: leave its next bytes in the serial port."""
            return not self.soft_flow and self._ahead()

        def _ahead(self):
            return self._page is not None and self.call != "lost" and self._page.full()

        def _flow(self):
            """XOFF and XON for a guest that asked for them. Nothing it still sends is refused."""
            if self.soft_flow and self._ahead() != self._held:
                self._held = not self._held
                self._out.append(XOFF if self._held else XON)

        def _give_up(self):
            """A guest that gives nothing more, or has gone; a far end that is not there."""
            now = time.monotonic()
            page = self._page
            if self.mode != "data-tx":
                pass
            elif self._held or (page and page.data) or self.full():
                self.tx["fed"] = now
            elif now - self.tx.setdefault("fed", now) >= GIVES_NOTHING_S:
                self._note("the machine gives nothing more", kind=self.tx["kind"])
                self._page, self.tx, self.mode = None, None, "cmd"
                self._result("ERROR")
            if self.call != "lost" or self.mode != "cmd":
                self._lost = 0.0
            elif not self._lost:
                self._lost = now
            elif now - self._lost >= LOST_S:
                self._hangup()

        def _tx_data(self, got):
            super()._tx_data(got)
            self.tx["fed"] = time.monotonic()
            self._start_page()
            self._feed_line()

        def _start_page(self):
            tx = self.tx
            if self._page is not None or self.mode != "data-tx" or tx["kind"] != "ftm" or tx.get("whole"):
                return
            if Page.ready(tx, time.monotonic() - tx.setdefault("since", time.monotonic())):
                if not any(tx["data"]):  # a test signal
                    return
                if self.is_hdlc(bytes(tx["data"])):
                    tx["whole"] = True
                else:
                    self._begin_page(tx)

        def _begin_page(self, tx):
            self._page = Page(tx)
            self._asked = None

        def _feed_line(self):
            """The next piece of the page, if it is time; the end of the page, if that was all."""
            page = self._page
            if page is None:
                return
            if self.call == "lost":
                page.data.clear()
                page.out = 0
            elif page.sent:
                piece = page.next(self.now)
                if piece:
                    self._put(piece)
            elif self.unit_tx is None:
                self.unit_frames.clear()
                page.end = self._tx_start_time()
                self._cmd(page.end, page.next(self.now))
            if page.last_piece() and not page.waits:
                self._tx_ends = page.end
            if page.over() and self.mode == "wait" and self.wait["kind"] == "tx":
                self._tx_done(max(self.now, page.end))

        def _put(self, piece):  # not through _cmd(): a line in the log for each is too many
            self._cmds.append(f"at={max(self.now, self._page.end)} {piece}")

        def _queue_tx(self):
            tx = self.tx
            if tx["kind"] == "ftm" and self.call == "lost":
                self._page, self.tx, self.mode = None, None, "cmd"
                self._result("NO CARRIER")
                return None
            if self._page is not None:
                self._page.ended = True
                self.mode, self.wait = "wait", {"kind": "tx", "until": None, "mod": tx["mod"]}
                self._feed_line()
                return None
            asked = None
            if tx["kind"] == "fth" and tx["mod"] == "v21":
                tx["frames"] = [REPEATED.sub(b"", bytes(f)) for f in tx["frames"]]
            if self.one_page and tx["kind"] == "fth" and tx["mod"] == "v21":
                tx["frames"] = [EOP if bytes(f) == MPS else f for f in tx["frames"]]
            if tx["kind"] == "fth" and tx["mod"] == "v21":
                asked = (list(tx["frames"]), self.stats["frames_in"])
            if asked and asked == self._asked and self.now < self._due:
                self._note("repeat kept off the line")
                self._hold_ok(HOLD_OK_S)
                return None
            self._asked, self._due = asked, self.now + ANSWER_NS
            return super()._queue_tx()

        def _hold_ok(self, seconds):
            self.mode, self.tx = "wait", None
            self.wait = {"kind": "held", "until": None, "till": time.monotonic() + seconds}

        def _send_tx(self):
            self.unit_frames.clear()
            return super()._send_tx()

        def line_event(self, t, text):
            w = text.split()
            page = self._page
            mine = page and page.out and w[1:2] == [page.mod]
            if mine and w[:1] == ["far"] and w[2:3] in (["on"], ["off"]):
                if w[2] == "on":
                    page.started(int(w[-1][4:]))
                    self.far_busy_until = page.end
                else:
                    page.stopped()
                    self.line_end = max(self.line_end, t)
                self.now = max(self.now, t)
                self._feed_line()
                return
            if w[:1] == ["far"] and w[2:3] == ["on"] and w[-1].startswith("end="):
                self._tx_ends = int(w[-1][4:])
            if w[:1] == ["far"] and w[2:3] == ["off"] and self._said_ok:
                # The program may have begun its next one: this end is not that one's.
                self._said_ok = False
                self.line_end = max(self.line_end, t)
                self.far_busy_until = 0
                return
            super().line_event(t, text)

        def tick(self, now):
            super().tick(now)
            self._start_page()
            self._feed_line()
            self._flow()
            self._give_up()
            # S1 counts the rings: At Work Fax reads it, and never the word RING.
            self.s[1] = self.rings if self.call == "ringing-in" else 0
            if self.mode == "wait" and self.wait["kind"] == "held":
                late = time.monotonic() >= self.wait["till"]
                if late or self.unit_frames:
                    self.mode, self.wait = "cmd", None
                    self._result("OK")
            if self._tx_ends and now >= self._tx_ends - EARLY_OK_NS:
                end, self._tx_ends = self._tx_ends, 0
                if self.mode == "wait" and self.wait["kind"] == "tx" and not self.wait.get("pending"):
                    self._tx_done(end)
                    self._said_ok = True

        def _tx_done(self, t):
            self._tx_ends = 0
            if self._page is not None:
                page, self._page = self._page, None
                self._note("page sent", bytes=page.sent, fill=page.fill, gaps=page.gaps)
            if self.patient and self._asked and self._asked[0][0] in (MPS, EOP) and not self.unit_frames:
                self.line_end = max(self.line_end, t)
                self._hold_ok(self.patient)
                return
            super()._tx_done(t)

        def _exec_line(self, line):
            self._told = True
            for word in SOFT_FLOW.findall(line):
                self.soft_flow = word.upper() in ("\\Q1", "&K4")
            try:
                return super()._exec_line(line)
            finally:
                self._told = False

        def _hangup(self):
            if self._told and self.call == "ringing-in" and not self.offhook:
                return None
            self._begun, self._asked, self._said_ok, self._page = "", None, False, None
            return super()._hangup()

        def reset_settings(self):
            self._begun = ""
            return super().reset_settings()

    return MuseumModem
