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
    the other). A machine whose fax modem is its own software has a `sound` line: its
    socket carries the samples of the line, and soundmodem.py is what it hears.

A fax for the printer's number is taken here and given to the printer afterwards (memory.py):
its clock is too slow for a caller while it prints. Any number the
printer dials that is a modem's rings that modem; a modem that dials another modem
gets a direct line to it (patch.py). Every other number is not connected (NO
CARRIER, or endless ringing for the printer). NOTHING HERE CAN LEAVE THE BOX:
there is no network socket and no trunk, only unix sockets named in the
configuration, and an unknown number has nowhere to go.

The printer has one line, so one call at a time with it, and it has a memory for five faxes.
While a call is up the exchange holds the wake lease of the stations in it, the printer's
too: an idle-paused guest hears its
phone ring and is not frozen in the middle of a page, and no idle reset or fleet rollout comes
into a call. One that hangs holds them for an hour at the most.

Usage: exchange.py --config exchange.json [--user kh-phone]   (docs/lab/MUSEUM-PHONE.md)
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

import door  # noqa: E402
from memory import Giver, Taker  # noqa: E402
from modem import digits, museum_modem  # noqa: E402
from patch import Patch  # noqa: E402

FAXSPI = "/machine/faxspi"
POLL_CALL_S = 0.02  # a T.30 dialogue: carrier turnarounds are 75 ms
POLL_IDLE_S = 0.4  # nothing is up: only "did the printer go off hook"
LEASE_REFRESH_S = 15.0
RETRY_S = 2.0
WAKE_S = 0.02
BUSY_S = 30.0
SETTLE_S = 90.0  # the lease outlives the call: the guest files the page 30 to 45 s after it
HOLD_MOST_S = 3600.0  # a call that never ends does not keep a machine awake for ever
BOX = 5  # faxes kept for the printer, or a sound machine that does not take them; then the line is busy
NS = 1_000_000_000


def log(kind: str, /, **kw) -> None:
    print(json.dumps({"t": round(time.time(), 3), "kind": kind, **kw}, default=str), flush=True)


def same_number(dialled: str, number: str) -> bool:
    """Is `dialled` this line? The last seven digits decide.

    Fax programs add what their dialling rules say: a long-distance 1, the area
    code, an outside-line prefix.
    """
    a, b = digits(dialled), digits(number)
    return len(a) >= 7 and a[-7:] == b[-7:]


class ModemLine:
    """One serial port of one station: the QEMU's unix socket and the modem behind it."""

    def __init__(self, cfg: dict, modem_class, dial) -> None:
        self.dial = dial  # callable(name) -> its connected socket, or OSError
        self.name = cfg["name"]
        self.station = cfg["station"]
        self.number = cfg["number"]
        self.modem = modem_class(number=self.number)
        self.keeps = getattr(self.modem, "keeps", False)  # farend.py: it takes a fax itself, and passes it on
        self.inside = False  # a line without a socket (memory_lines)
        self.modem.cng_stop = True
        for key, value in cfg.get("defaults", {}).items():
            setattr(self.modem, key, value)
        if cfg.get("left_as"):  # what its program set long ago, and believes is still set
            self.modem.dte_in(f"AT{cfg['left_as']}\r".encode("ascii"), 0)
            self.modem.take_out()
        self.conn: socket.socket | None = None
        self.patch: Patch | None = None  # its call with another station
        self.wake = bool(cfg.get("wake"))  # a socket whose bytes keep the guest from idling
        self.listening = False  # its bytes are wanted now (Exchange.hear)
        self.waker: socket.socket | None = None
        self.next_wake = 0.0
        self.busy_until = 0.0  # its program spoke to the modem a moment ago
        self.logged = 0
        self.next_try = 0.0

    def in_call(self) -> bool:
        return bool(self.modem.call or (self.modem.offhook and not self.keeps))

    def engaged(self) -> bool:
        """A line that keeps faxes takes one whatever its machine does, up to a few."""
        if self.keeps:
            return bool(self.modem.call) or self.modem.waiting() >= BOX
        return bool(self.modem.call or self.modem.offhook)

    def there(self) -> bool:
        return self.inside or self.conn is not None

    def connect(self) -> bool:
        """Plug the modem into the serial port, if the station's QEMU is there."""
        try:
            self.conn = self.dial(f"line:{self.name}")
        except OSError:
            self.next_try = time.monotonic() + RETRY_S
            return False
        return True

    def keep_awake(self, now: float) -> None:
        """Windows for Workgroups idles so deeply that its fax program reads the modem every
        20 s. A byte on its other serial port, where the pointer's agent takes a line feed
        for an empty line, makes it look at once."""
        if not self.wake or now < self.next_wake:
            return
        self.next_wake = now + WAKE_S
        try:
            if self.waker is None:
                self.waker = self.dial(f"wake:{self.name}")
                self.waker.setblocking(False)
            self.waker.send(b"\n")
        except BlockingIOError:
            pass
        except OSError:
            if self.waker is not None:
                self.waker.close()
            self.waker = None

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


class UnitError(Exception):
    """The printer's supervisor refused a request, or did not answer it."""


class UnitLine:
    """The printer's phone line, through its supervisor's control socket."""

    def __init__(self, cfg: dict, dial) -> None:
        self.number = cfg["number"]
        self.station = cfg["station"]
        self.dial = dial
        self.cord = cfg.get("cord", False)
        self.margin = int(cfg.get("margin_ms", 40)) * 1_000_000
        self.last_seq = -1
        self.vt = 0

    def ctl(self, **req):
        """One request, one connection, one JSON line each way."""
        with self.dial("unit") as s:
            s.settimeout(15.0)
            s.sendall(json.dumps(req).encode() + b"\n")
            with s.makefile("rb") as f:
                line = f.readline()
        if not line:
            raise UnitError("no answer from the printer")
        answer = json.loads(line)
        if not answer.get("ok"):
            raise UnitError(answer.get("error"))
        return answer["result"]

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
            except UnitError as e:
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
        self.since: dict[str, float] = {}  # station -> when what holds it now began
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
        if self.stopping:  # we went away, not the printer: no try of a fax is spent on it
            return
        for ln in self.lines:
            if ln.patch is None:
                ln.modem.drop(ln.modem.now)
                if not ln.keeps:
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
        at_work = {ln.station for ln in self.lines if ln.patch is not None or (ln.keeps and ln.modem.faxes())}
        if self.owner is not None:
            at_work |= {self.owner.station, self.unit.station}
        self.since = {station: self.since.get(station, now) for station in at_work}
        for station, began in self.since.items():
            if now - began < HOLD_MOST_S:
                self.hold(station)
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
            if text.startswith("reach "):  # the machine is still on the phone (soundmodem.py)
                ln.modem.reached(self.reachable(ln, text[6:]))
                continue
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
        if self.owner is ln and not ln.in_call():
            log("call-end", line=ln.name)
            self.owner = None
        ln.flush_out()
        ln.flush_log()

    def reachable(self, ln: ModemLine, dialled: str) -> bool:
        return any(x is not ln and x.there() and same_number(dialled, x.number) for x in self.lines)

    def place_call(self, ln: ModemLine) -> bool:
        dialled = ln.modem.dialled
        # Only the memory calls the printer itself; everybody else gets the memory.
        others = [] if ln.inside else [x for x in self.lines if x is not ln]
        called = next((x for x in others if same_number(dialled, x.number)), None)
        if called is not None and called.there():
            if called is self.owner or called.patch or called.engaged():
                log("busy", line=ln.name, dialled=dialled)
                self.refuse(ln, "BUSY")
                return False
            log("call", line=ln.name, to=called.number, dialled=dialled)
            ln.patch = called.patch = Patch(ln.modem, called.modem)
            self.next_lease = 0.0
            return True
        if not (ln.inside and same_number(dialled, self.unit.number)):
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
        ln = next((x for x in self.lines if not x.inside and same_number(number, x.number)), None)
        if ln is None or ln.conn is None or (ln.keeps and ln.engaged()):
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
            if p.over and not any(ln.in_call() for ln in two):
                log("call-end", line=two[0].name, other=two[1].name)
                for ln in two:
                    ln.patch = None
                    self.forget_clock(ln)

    def poll_keepers(self) -> None:
        """A line that keeps faxes has work of its own, with the printer or without; a sound line
        has a dial tone and a hook too."""
        for ln in self.lines:
            if not ln.keeps:
                continue
            if ln.patch is None and ln is not self.owner:
                ln.modem.tick(ln.modem.now)
                self.pump(ln)
            if ln.modem.broken:
                ln.modem.broken = False
                if ln.conn is not None:
                    self.close_serial(ln)

    def poll_unit(self) -> None:
        now = self.unit.clock()
        for t, text in self.unit.events():
            paging = self.owner and any(getattr(self.owner.modem, part, None) for part in ("_page", "_turn"))
            piece = paging and text.startswith("far ") and (" off " not in text or "dropped=0" in text)
            if not text.startswith("tx frame") and not piece:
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
            if ln.patch is None and (ln is self.owner or not ln.keeps):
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
            if not ln.there() and time.monotonic() >= ln.next_try and ln.connect():
                log("serial-open", line=ln.name)
                if ln.keeps:
                    ln.modem.bell(False)  # an exchange before us may have died while it rang

    def hear(self) -> None:
        """Read the serial ports, but not one whose guest gives a page faster than the line takes
        it: its port is not ready for more then, and the guest waits as for a modem without CTS."""
        for ln in self.lines:
            want = ln.conn is not None and not (ln.modem.full() if hasattr(ln.modem, "full") else False)
            if want and not ln.listening:
                self.sel.register(ln.conn, selectors.EVENT_READ, ln)
            elif ln.listening and not want:
                self.sel.unregister(ln.conn)
            ln.listening = want

    def serial(self, ln: ModemLine) -> None:
        try:
            # Little at a time: 64 KB of a page at once are two minutes in which the guest may give nothing.
            data = ln.conn.recv(2048)
        except OSError:
            data = b""
        if not data:
            self.close_serial(ln)
            return
        ln.busy_until = time.monotonic() + BUSY_S
        now = ln.modem.now
        if ln.patch is not None:
            now = ln.patch.now()
        elif self.up and (ln is self.owner or not ln.keeps):  # sound comes 150 times a second
            now = self.unit.clock()
        ln.modem.dte_in(data, now)
        self.pump(ln)

    def close_serial(self, ln: ModemLine) -> None:
        if ln.listening:
            self.sel.unregister(ln.conn)
            ln.listening = False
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
            self.hear()
            wait = next_poll - now if self.up else 0.5
            if any(ln.patch or (ln.keeps and ln.modem.offhook) for ln in self.lines):
                wait = min(wait, POLL_CALL_S)
            for key, _ in self.sel.select(max(0.0, wait)):
                try:
                    self.serial(key.data)
                except Exception as e:
                    self.lose_unit(e)
            self.poll_patches()
            try:
                self.poll_keepers()
            except Exception as e:
                self.lose_unit(e)
            for ln in self.lines:
                if ln.patch or ln is self.owner or time.monotonic() < ln.busy_until:
                    ln.keep_awake(time.monotonic())
            if self.up and time.monotonic() >= next_poll:
                try:
                    self.poll_unit()
                except Exception as e:
                    self.lose_unit(e)
                busy = busy or self.owner is not None
                next_poll = time.monotonic() + (POLL_CALL_S if busy else POLL_IDLE_S)
            self.refresh_leases()


def memory_lines(cfg: dict) -> list[ModemLine]:
    """The printer's fax memory: who answers its number, and who calls it."""
    giver = Giver(cfg["number"], cfg.get("faxes"))
    taker = Taker(cfg["number"], giver)
    out = []
    for name, number, modem in (("memory-in", cfg["number"], taker), ("memory-out", "", giver)):
        line = {"name": name, "station": cfg["station"], "number": number}
        out.append(ModemLine(line, lambda number, modem=modem: modem, None))
        out[-1].inside = True
    return out


def modem_lines(cfgs: list[dict], modem_class, dial) -> list[ModemLine]:
    out = []
    for cfg in cfgs:
        try:
            out.append(modem_line(cfg, modem_class, dial))
        except Exception as e:
            if cfg.get("kind") != "sound":
                raise
            log("no-sound-line", line=cfg.get("name"), error=f"{type(e).__name__}: {e}"[:200])
    return out


def modem_line(cfg: dict, modem_class, dial) -> ModemLine:
    if cfg.get("kind") != "sound":
        return ModemLine(cfg, modem_class, dial)
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # before numpy: each thread takes memory
    from bell import Bell  # noqa: PLC0415 - only a sound line needs numpy and libspandsp
    from soundmodem import SoundModem  # noqa: PLC0415

    ln = ModemLine(cfg, SoundModem, dial)
    ln.modem.bell = Bell(lambda: dial(f"bell:{ln.name}"), cfg["bell"]["port"], cfg["bell"]["field"])
    return ln


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--user", help="run the exchange itself as this user (door.py keeps the rights)")
    args = ap.parse_args(argv)
    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    paths = {"unit": os.path.join(cfg["printer"]["unit"], "live", "ctl.sock")}
    paths |= {f"line:{m['name']}": m["socket"] for m in cfg["modems"]}
    paths |= {f"wake:{m['name']}": m["wake"] for m in cfg["modems"] if m.get("wake")}
    paths |= {f"bell:{m['name']}": m["bell"]["path"] for m in cfg["modems"] if m.get("bell")}
    stations = {m["station"] for m in cfg["modems"]} | {cfg["printer"]["station"]}
    doors = door.split(paths, stations, cfg.get("lease_dir", "/run/streamhost/wake"), args.user)

    # Only the child comes here: from now on no rights, and guests' bytes.
    harness = os.path.join(cfg["package"], "hw-emu", "harness")
    sys.path[:0] = [harness, os.path.join(harness, "live")]
    from lib import faxmodem  # noqa: PLC0415 - lives in the box-local emulator package

    def lease(station: str) -> None:
        with contextlib.suppress(OSError):
            doors.lease(station)

    lines = memory_lines(cfg["printer"])
    lines += modem_lines(cfg["modems"], museum_modem(faxmodem.Modem, faxmodem.find_hdlc), doors.open)
    ex = Exchange(
        UnitLine(cfg["printer"], doors.open),
        lines,
        lease,
    )
    signal.signal(signal.SIGTERM, lambda *_: setattr(ex, "stopping", True))
    signal.signal(signal.SIGINT, lambda *_: setattr(ex, "stopping", True))
    ex.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
