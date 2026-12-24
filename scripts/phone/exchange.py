#!/usr/bin/env python3
"""The museum's telephone exchange: fax calls between stations and the hpm477 printer.

One process on labhost. It has two kinds of lines:

  * the UNIT line: the phone line of the emulated HP M477 (its fax modem is a
    model inside the printer's QEMU). The exchange reaches it through the unit's
    control socket (`ctl.sock`, QOM /machine/faxspi), as the emulator project's
    own live/faxport.py does.
  * MODEM lines: a unix socket per serial port of a station. The station's QEMU
    listens on it (`-chardev socket,path=...,server=on,wait=off`) and the exchange
    keeps connecting to it. What the guest finds on its COM port is a Class 1 fax modem (lib/faxmodem.Modem of
    the emulator project's package: AT commands on one side, the unit's line on
    the other).

Any number a modem dials that is the printer's rings the printer; any number the
printer dials that is a modem's rings that modem; a modem that dials another modem
gets a direct line to it (patch.py). Every other number is not connected (NO
CARRIER, or endless ringing for the printer). NOTHING HERE CAN LEAVE THE BOX:
there is no network socket and no trunk, only unix sockets named in the
configuration, and an unknown number has nowhere to go.

The printer has one line, so one call at a time with it. While a call is up the exchange
holds the wake lease of the stations in it, so an idle-paused guest hears its
phone ring and is not frozen in the middle of a page.

Usage: exchange.py --config exchange.json   (docs/lab/MUSEUM-PHONE.md)
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import selectors
import signal
import socket
import sys
import time

# The unit runs `python3 -I`, which leaves the script's own directory out.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patch import Patch  # noqa: E402

FAXSPI = "/machine/faxspi"
POLL_CALL_S = 0.02  # a T.30 dialogue: carrier turnarounds are 75 ms
POLL_IDLE_S = 0.4  # nothing is up: only "did the printer go off hook"
LEASE_REFRESH_S = 15.0
RETRY_S = 2.0
SETTLE_S = 90.0  # the lease outlives the call: the guest files the page 30 to 45 s after it
NS = 1_000_000_000
EARLY_OK_NS = 250_000_000
ANSWER_NS = 4 * NS  # by then an answer has come: a question of 1.2 s and T4, 3 s, on the unit's clock
HOLD_OK_S = 5.0
MPS, EOP = b"\xff\x13\x4f", b"\xff\x13\x2f"  # "another page follows", "that was the last"
XON, XOFF = 0x11, 0x13
XOFF_S = 5.0  # an XON that never comes must not end the line for good


def log(kind: str, /, **kw) -> None:
    print(json.dumps({"t": round(time.time(), 3), "kind": kind, **kw}, default=str), flush=True)


def digits(number: str) -> str:
    return "".join(c for c in str(number) if c.isdigit())


def same_number(dialled: str, number: str) -> bool:
    """Is `dialled` this line? The last seven digits decide.

    Fax programs add what their dialling rules say: a long-distance 1, the area
    code, an outside-line prefix.
    """
    a, b = digits(dialled), digits(number)
    return len(a) >= 7 and a[-7:] == b[-7:]


def museum_modem(base):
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
    """

    class MuseumModem(base):
        dialled = ""
        one_page = False  # exchange.json, "defaults"
        _begun = ""  # the parts of a number that ended in `;`
        _tx_ends = 0  # when the transmission on the line ends (the unit's clock)
        _said_ok = False  # its OK is out, its end is not
        xoff_until = 0.0  # the guest asked for silence
        _asked = None  # the last V.21 frames sent, with the count of frames heard by then
        _due = 0  # when their answer is late (the unit's clock)

        def _dial(self, rest):
            number, self._begun = self._begun + digits(rest), ""
            if rest.rstrip().endswith(";"):
                self._begun = number
                self._result("OK")
                return None
            self.dialled = number
            return super()._dial(number)

        def dte_in(self, data, now):
            if self.mode not in ("data-tx", "c2data"):  # there every byte is a page's
                for b in data:
                    if b in (XON, XOFF):
                        self.xoff_until = time.monotonic() + XOFF_S if b == XOFF else 0.0
                data = bytes(b for b in data if b not in (XON, XOFF))
            return super().dte_in(data, now)

        def _queue_tx(self):
            tx = self.tx
            asked = None
            if self.one_page and tx["kind"] == "fth" and tx["mod"] == "v21":
                tx["frames"] = [EOP if bytes(f) == MPS else f for f in tx["frames"]]
            if tx["kind"] == "fth" and tx["mod"] == "v21":
                asked = (list(tx["frames"]), self.stats["frames_in"])
            if asked and asked == self._asked and self.now < self._due:
                self._note("repeat kept off the line")
                self.mode, self.tx = "wait", None
                self.wait = {"kind": "held", "until": None, "till": time.monotonic() + HOLD_OK_S}
                return None
            self._asked, self._due = asked, self.now + ANSWER_NS
            return super()._queue_tx()

        def _send_tx(self):
            self.unit_frames.clear()
            return super()._send_tx()

        def line_event(self, t, text):
            w = text.split()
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
            super()._tx_done(t)

        def _hangup(self):
            self._begun, self._asked, self._said_ok = "", None, False
            return super()._hangup()

        def reset_settings(self):
            self._begun = ""
            return super().reset_settings()

    return MuseumModem


class ModemLine:
    """One serial port of one station: the QEMU's unix socket and the modem behind it."""

    def __init__(self, cfg: dict, modem_class) -> None:
        self.name = cfg["name"]
        self.station = cfg["station"]
        self.number = cfg["number"]
        self.path = cfg["socket"]
        self.modem = modem_class(number=self.number)
        self.modem.cng_stop = True
        for key, value in cfg.get("defaults", {}).items():
            setattr(self.modem, key, value)
        self.conn: socket.socket | None = None
        self.patch: Patch | None = None  # its call with another station
        self.logged = 0
        self.next_try = 0.0

    def connect(self) -> bool:
        """Plug the modem into the serial port, if the station's QEMU is there."""
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            s.connect(self.path)
        except OSError:
            s.close()
            self.next_try = time.monotonic() + RETRY_S
            return False
        self.conn = s
        return True

    def flush_out(self) -> None:
        if time.monotonic() < self.modem.xoff_until:
            return
        data = self.modem.take_out()
        if data and self.conn is not None:
            try:
                self.conn.sendall(data)
            except OSError as e:
                log("serial-error", line=self.name, error=str(e))

    def flush_log(self) -> None:
        for rec in self.modem.log[self.logged :]:
            # Its records have a "t" and sometimes a "kind" of their own.
            entry = {{"kind": "of"}.get(k, k): v for k, v in rec.items() if k != "t"}
            if entry.get("what") == "line" and len(str(entry.get("cmd"))) > 80:
                entry["cmd"] = str(entry["cmd"])[:80] + "..."
            log("modem", line=self.name, vt=rec.get("t"), **entry)
        # The library keeps every byte of every page for its tests: a service must not.
        self.modem.log.clear()
        self.modem.rx_data.clear()
        self.modem.tx_data.clear()
        self.logged = 0


class UnitLine:
    """The printer's phone line, through its supervisor's control socket."""

    def __init__(self, cfg: dict, liveunit) -> None:
        self.number = cfg["number"]
        self.unit = cfg["unit"]
        self.cord = cfg.get("cord", False)
        self.margin = int(cfg.get("margin_ms", 40)) * 1_000_000
        self._ctl = liveunit.ctl
        self.last_seq = -1
        self.vt = 0

    def ctl(self, **req):
        return self._ctl(self.unit, req, timeout=15.0)

    def qom(self, prop: str, value=None):
        req = {"cmd": "qom", "path": FAXSPI, "property": prop}
        if value is not None:
            req["value"] = value
        return self.ctl(**req)

    def clock(self) -> int:
        self.vt = int(self.ctl(cmd="vclock")["vclock_ns"])
        return self.vt

    def events(self) -> list[tuple[int, str]]:
        out, last = [], None
        for ln in (self.qom("events") or "").splitlines():
            seq, t, text = ln.split(" ", 2)
            last = int(seq)
            if last > self.last_seq:
                out.append((int(t), text))
        if last is not None:
            self.last_seq = max(self.last_seq, last)
            self.qom("events", f"ack {last}")
        return out

    def take_tx_data(self) -> bytes:
        h = self.qom("tx-data")
        if not h:
            return b""
        data = bytes.fromhex(h)
        self.qom("tx-data", f"drop {len(data)}")
        return data

    def command(self, timed: str) -> None:
        """'at=NS TEXT', never in the unit's past (its clock runs while we talk)."""
        at, text = timed.split(" ", 1)
        t = max(int(at[3:]), self.clock() + self.margin)
        for k in range(5):
            try:
                self.qom("line", f"at={t} {text}")
                return
            except Exception as e:  # the library's LiveError
                if "in the past" not in str(e):
                    raise
                t = self.clock() + self.margin * (2 << k)
        log("line-late", cmd=text[:80])


class Exchange:
    def __init__(self, unit: UnitLine, lines: list[ModemLine], leases) -> None:
        self.unit = unit
        self.lines = lines
        self.leases = leases  # callable(station): touch its wake lease
        self.owner: ModemLine | None = None  # the modem whose call is on the unit's line
        self.up = False  # the unit answers its control socket
        self.next_try = 0.0
        self.awake: dict[str, float] = {}  # station -> hold the lease until
        self.next_lease = 0.0
        self.stopping = False
        self.sel = selectors.DefaultSelector()

    # -- the unit ----------------------------------------------------------------------------------
    def connect_unit(self) -> None:
        """(Re)attach to the printer: it is a new unit after every restart of its station."""
        try:
            self.unit.last_seq = -1
            self.unit.clock()
            self.unit.events()  # what happened before we came is not ours
            if "state=idle " not in str(self.unit.qom("line")):
                self.unit.qom("line", "hangup")  # a call we lost: nobody is at the other end
            if self.unit.cord:
                self.unit.qom("line", "cord on")
            self.unit.qom("line", "set answer noanswer")
        except Exception as e:
            self.next_try = time.monotonic() + RETRY_S
            log("unit-away", error=str(e)[:200])
            return
        self.up = True
        log("unit-up", line=str(self.unit.qom("line"))[:200])

    def lose_unit(self, e: Exception) -> None:
        log("unit-lost", error=f"{type(e).__name__}: {e}"[:200])
        self.up = False
        self.next_try = time.monotonic() + RETRY_S
        for ln in self.lines:
            if ln.patch is None:
                ln.modem.drop(ln.modem.now)
                ln.modem.take_cmds()
                self.forget_clock(ln)
                ln.flush_out()
        self.owner = None

    @staticmethod
    def forget_clock(ln: ModemLine) -> None:
        """The next call has another clock: a modem that kept the old one would schedule
        everything far in its future. It has another page too: one that was cut short must
        not be the beginning of the next."""
        m = ln.modem
        m.now = m.line_end = m.far_busy_until = 0
        m.unit_tx, m.unit_hs, m.unit_hs_done, m.xoff_until = None, bytearray(), False, 0.0
        m.unit_frames.clear()

    # -- calls -------------------------------------------------------------------------------------
    def hold(self, station: str, seconds: float = SETTLE_S) -> None:
        self.awake[station] = max(self.awake.get(station, 0.0), time.monotonic() + seconds)

    def refresh_leases(self) -> None:
        now = time.monotonic()
        if self.owner is not None:
            self.hold(self.owner.station)
        for ln in self.lines:
            if ln.patch is not None:
                self.hold(ln.station)
        if now < self.next_lease:
            return
        self.next_lease = now + LEASE_REFRESH_S
        for station, until in list(self.awake.items()):
            if until > now:
                self.leases(station)
            else:
                del self.awake[station]

    def pump(self, ln: ModemLine) -> None:
        """Carry what the modem wants to do to the line and to the guest."""
        for cmd in ln.modem.take_cmds():
            text = cmd.split(" ", 1)[1]
            if ln.patch is not None:
                ln.patch.command(ln.modem, cmd)
                continue
            if self.owner is not ln:
                # Settings of a modem that has no call (hang up, "no answer") are not the line's.
                if not text.startswith(("ring ", "set answer busy")):
                    continue
                if not self.place_call(ln):
                    ln.modem.take_cmds()
                    break
                if ln.patch is not None:
                    ln.patch.command(ln.modem, cmd)
                    continue
            self.unit.command(cmd)
        if self.owner is ln and ln.modem.call is None and not ln.modem.offhook:
            log("call-end", line=ln.name)
            self.owner = None
        ln.flush_out()
        ln.flush_log()

    def place_call(self, ln: ModemLine) -> bool:
        dialled = ln.modem.dialled
        called = next((x for x in self.lines if x is not ln and same_number(dialled, x.number)), None)
        if called is not None and called.conn is not None:
            if called is self.owner or called.patch or called.modem.offhook or called.modem.call:
                log("busy", line=ln.name, dialled=dialled)
                self.refuse(ln, "BUSY")
                return False
            log("call", line=ln.name, to=called.number, dialled=dialled)
            ln.patch = called.patch = Patch(ln.modem, called.modem)
            self.next_lease = 0.0
            return True
        if not same_number(dialled, self.unit.number):
            log("not-connected", line=ln.name, dialled=dialled)
            self.refuse(ln, "NO CARRIER")
            return False
        if self.owner is not None or not self.up:
            log("busy", line=ln.name, dialled=dialled)
            self.refuse(ln, "BUSY")
            return False
        self.owner = ln
        log("call", line=ln.name, to=self.unit.number, dialled=dialled)
        self.next_lease = 0.0
        return True

    @staticmethod
    def refuse(ln: ModemLine, word: str) -> None:
        ln.modem._hangup()
        ln.modem.take_cmds()
        ln.modem._result(word)

    def unit_dialled(self, t: int) -> None:
        """The printer went to ringback: ring the modem whose number it dialled."""
        number = str(self.unit.qom("dialled") or "")
        ln = next((x for x in self.lines if same_number(number, x.number)), None)
        if ln is None or ln.conn is None:
            # Unanswered ringing, like a number nobody picks up.
            log("printer-dialled", dialled=number, rings=None)
            return
        log("printer-dialled", dialled=number, rings=ln.name)
        self.owner = ln
        self.next_lease = 0.0
        self.refresh_leases()
        ln.modem.line_event(t, "state dialling -> ringback")

    def poll_patches(self) -> None:
        for p in {id(ln.patch): ln.patch for ln in self.lines if ln.patch}.values():
            p.advance()
            two = [ln for ln in self.lines if ln.patch is p]
            for ln in two:
                self.pump(ln)
            # The first end that hangs up leaves the other a dead line until it does the same.
            if p.over and not any(ln.modem.call or ln.modem.offhook for ln in two):
                log("call-end", line=two[0].name, other=two[1].name)
                for ln in two:
                    ln.patch = None
                    self.forget_clock(ln)

    def poll_unit(self) -> None:
        now = self.unit.clock()
        for t, text in self.unit.events():
            if not text.startswith("tx frame"):
                log("line", vt=t, text=text[:160])
            if self.owner is None:
                if text.startswith("state ") and text.endswith("-> ringback"):
                    self.unit_dialled(t)
                continue
            if text.startswith("tx off"):
                self.take_page_data(t)
            self.owner.modem.line_event(t, text)
        if self.owner is not None:
            self.take_page_data(now)
        for ln in self.lines:
            if ln.patch is None:
                ln.modem.tick(now)
                self.pump(ln)

    def take_page_data(self, t: int) -> None:
        tx = self.owner.modem.unit_tx
        if tx is not None and tx["mod"] != "v21" and not tx["hdlc"]:
            data = self.unit.take_tx_data()
            if data:
                self.owner.modem.unit_data(data, t)

    # -- serial ports ------------------------------------------------------------------------------
    def connect_serials(self) -> None:
        for ln in self.lines:
            if ln.conn is None and time.monotonic() >= ln.next_try and ln.connect():
                self.sel.register(ln.conn, selectors.EVENT_READ, ln)
                log("serial-open", line=ln.name)

    def serial(self, ln: ModemLine) -> None:
        try:
            data = ln.conn.recv(65536)
        except OSError:
            data = b""
        if not data:
            self.close_serial(ln)
            return
        now = ln.modem.now
        if ln.patch is not None:
            now = ln.patch.now()
        elif self.up:
            now = self.unit.clock()
        ln.modem.dte_in(data, now)
        self.pump(ln)

    def close_serial(self, ln: ModemLine) -> None:
        self.sel.unregister(ln.conn)
        ln.conn.close()
        ln.conn = None
        ln.next_try = time.monotonic() + RETRY_S
        log("serial-closed", line=ln.name)
        # Not modem.dte_gone(): that would also forget the guest's modem settings, and a
        # guest restored from its checkpoint believes the ones it made are in force.
        if ln.modem.offhook or ln.modem.call:
            ln.modem._hangup()
            ln.modem.tx = None
            ln.modem.mode, ln.modem.wait = "cmd", None
        self.pump(ln)

    # -- main loop ---------------------------------------------------------------------------------
    def run(self) -> None:
        next_poll = 0.0
        while not self.stopping:
            now = time.monotonic()
            busy = self.owner is not None
            if not self.up and now >= self.next_try:
                self.connect_unit()
            self.connect_serials()
            wait = next_poll - now if self.up else 0.5
            if any(ln.patch for ln in self.lines):
                wait = min(wait, POLL_CALL_S)
            for key, _ in self.sel.select(max(0.0, wait)):
                try:
                    self.serial(key.data)
                except Exception as e:
                    self.lose_unit(e)
            self.poll_patches()
            if self.up and time.monotonic() >= next_poll:
                try:
                    self.poll_unit()
                except Exception as e:
                    self.lose_unit(e)
                busy = busy or self.owner is not None
                next_poll = time.monotonic() + (POLL_CALL_S if busy else POLL_IDLE_S)
            self.refresh_leases()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    args = ap.parse_args(argv)
    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    harness = os.path.join(cfg["package"], "hw-emu", "harness")
    sys.path[:0] = [harness, os.path.join(harness, "live")]
    import liveunit  # noqa: PLC0415 - lives in the box-local emulator package

    from lib import faxmodem  # noqa: PLC0415

    lease_dir = cfg.get("lease_dir", "/run/streamhost/wake")

    def lease(station: str) -> None:
        with contextlib.suppress(OSError):
            os.makedirs(lease_dir, exist_ok=True)
            path = os.path.join(lease_dir, f"{station}.lease")
            with open(path, "a", encoding="utf-8"):
                os.utime(path)

    ex = Exchange(
        UnitLine(cfg["printer"], liveunit),
        [ModemLine(m, museum_modem(faxmodem.Modem)) for m in cfg["modems"]],
        lease,
    )
    signal.signal(signal.SIGTERM, lambda *_: setattr(ex, "stopping", True))
    signal.signal(signal.SIGINT, lambda *_: setattr(ex, "stopping", True))
    ex.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
