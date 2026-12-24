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
printer dials that is a modem's rings that modem. Every other number is not
connected (NO CARRIER, or endless ringing for the printer). NOTHING HERE CAN
LEAVE THE BOX: there is no network socket and no trunk, only unix sockets named
in the configuration, and an unknown number has nowhere to go.

One call at a time (the printer has one line). While a call is up the exchange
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

FAXSPI = "/machine/faxspi"
POLL_CALL_S = 0.02  # a T.30 dialogue: carrier turnarounds are 75 ms
POLL_IDLE_S = 0.4  # nothing is up: only "did the printer go off hook"
LEASE_REFRESH_S = 15.0
RETRY_S = 2.0
SETTLE_S = 90.0  # the lease outlives the call: the guest files the page 30 to 45 s after it
NS = 1_000_000_000
EARLY_OK_NS = 250_000_000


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
    """

    class MuseumModem(base):
        dialled = ""
        _begun = ""  # the parts of a number that ended in `;`
        _tx_ends = 0  # when the transmission on the line ends (the unit's clock)

        def _dial(self, rest):
            number, self._begun = self._begun + digits(rest), ""
            if rest.rstrip().endswith(";"):
                self._begun = number
                self._result("OK")
                return None
            self.dialled = number
            return super()._dial(number)

        def _send_tx(self):
            self.unit_frames.clear()
            return super()._send_tx()

        def line_event(self, t, text):
            w = text.split()
            if w[:1] == ["far"] and w[2:3] == ["on"] and w[-1].startswith("end="):
                self._tx_ends = int(w[-1][4:])
            super().line_event(t, text)

        def tick(self, now):
            super().tick(now)
            if self._tx_ends and now >= self._tx_ends - EARLY_OK_NS:
                end, self._tx_ends = self._tx_ends, 0
                if self.mode == "wait" and self.wait["kind"] == "tx" and not self.wait.get("pending"):
                    self._tx_done(end)

        def _tx_done(self, t):
            self._tx_ends = 0
            super()._tx_done(t)

        def _hangup(self):
            self._begun = ""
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
            ln.modem.drop(ln.modem.now)
            ln.modem.take_cmds()
            # The next unit's clock starts over: a modem that kept the old one would
            # schedule everything far in its future.
            ln.modem.now = 0
            ln.modem.line_end = ln.modem.far_busy_until = 0
            ln.flush_out()
        self.owner = None

    # -- calls -------------------------------------------------------------------------------------
    def hold(self, station: str, seconds: float = SETTLE_S) -> None:
        self.awake[station] = max(self.awake.get(station, 0.0), time.monotonic() + seconds)

    def refresh_leases(self) -> None:
        now = time.monotonic()
        if self.owner is not None:
            self.hold(self.owner.station)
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
            if self.owner is not ln:
                # Settings of a modem that has no call (hang up, "no answer") are not the line's.
                if not text.startswith(("ring ", "set answer busy")):
                    continue
                if not self.place_call(ln):
                    ln.modem.take_cmds()
                    break
            self.unit.command(cmd)
        if self.owner is ln and ln.modem.call is None and not ln.modem.offhook:
            log("call-end", line=ln.name)
            self.owner = None
        ln.flush_out()
        ln.flush_log()

    def place_call(self, ln: ModemLine) -> bool:
        dialled = ln.modem.dialled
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
        now = self.unit.clock() if self.up else ln.modem.now
        ln.modem.dte_in(data, now)
        self.pump(ln) if self.up else self.pump_offline(ln)

    def pump_offline(self, ln: ModemLine) -> None:
        """No printer: the modem still answers AT commands; dialling finds the line busy."""
        if ln.modem.call == "dialling":
            self.refuse(ln, "BUSY")
        ln.modem.take_cmds()
        ln.flush_out()
        ln.flush_log()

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
        if self.up:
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
            wait = max(0.0, next_poll - now) if self.up else 0.5
            for key, _ in self.sel.select(wait):
                try:
                    self.serial(key.data)
                except Exception as e:
                    self.lose_unit(e)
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
