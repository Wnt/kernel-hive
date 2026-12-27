#!/usr/bin/env python3
"""The museum's Cray X-MP: one machine, two operator consoles, one printer.

Runs cray_sim (Andras Tantos' Cray X-MP simulator) with COS 1.17 from a fresh
copy of the installed disks, brings COS up the way an operator did (typing on
the consoles, which the visitors see), and lends each console to the station
that shows it. docs/lab/CRAY-MACHINE.md is the whole story.

  <run>/kernel/tty.sock   the I/O Subsystem's kernel console (station crayconsole)
  <run>/station/tty.sock  the operator station, COS's own console (station craystation)
  <run>/ctl.sock          one line in, one line out: `reset <console>`, `status`
  <run>/print/            one file per printout, <time>-<dataset>.txt, newest last

A terminal's bytes are keys, but for NUL: that is its heartbeat, one a second.
A station nobody watches is SIGSTOPped by its daemon, its terminal's heart
stops with it, and when neither console has one the machine is stopped too.
"""

import argparse
import contextlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time

FIRST_PORT, PORTS = 20000, 8  # the simulator's consoles; every one must have a listener
CONSOLES = {"kernel": 3, "station": 0}
ROWS, COLS = 25, 80
PULSE_S = 6.0  # a console without a heartbeat for this long is not watched
OTHER_IN_USE_S = 600  # a reset asked from one console waits for the other's visitor
PRINT_DONE_S = 1.5  # the printer has been quiet this long: the sheet is out
KEEP_PRINTS = 40
BRING_UP_S = 600  # COS is up in about 45 s; a start that takes this long is stuck and begins again


def log(*a):
    print(*a, flush=True)


def strip_telnet(buf):
    """Plain bytes and the unfinished telnet command at the end."""
    out, i = bytearray(), 0
    while i < len(buf):
        if buf[i] != 255:
            out.append(buf[i])
            i += 1
        elif i + 2 >= len(buf):
            break
        else:
            i += 3
    return bytes(out), buf[i:]


class Terminal:
    """One bridge that shows a console. Its daemon may SIGSTOP it at any moment."""

    def __init__(self, sock):
        self.sock = sock
        self.pulse = time.time()
        self.behind = True  # it has not got the picture yet

    def send(self, data):
        """Never waits: the caller holds the console's lock, which the whole machine needs.
        What does not fit in the pipe is lost, and the terminal gets the picture instead."""
        try:
            self.behind = self.sock.send(data, socket.MSG_DONTWAIT) < len(data)
        except BlockingIOError:
            self.behind = True
        except OSError:
            self.behind = True  # it has gone; the thread that reads it takes it off the list


class Console:
    """One console line of the simulator: its screen, and the terminals that show it."""

    def __init__(self, pyte):
        self.pyte = pyte
        self.lock = threading.RLock()
        self.sock = None
        self.terminals = []
        self.pulse = self.key = 0.0
        self.clear()

    def clear(self):
        with self.lock:
            self.screen = self.pyte.Screen(COLS, ROWS)
            self.stream = self.pyte.ByteStream(self.screen)

    def text(self):
        with self.lock:
            return "\n".join(line.rstrip() for line in self.screen.display)

    def picture(self):
        """The bytes that draw the present screen on a terminal that has just come."""
        with self.lock:
            out, bright = ["\x1b[0m\x1b[2J"], (False, False)
            for y in range(ROWS):
                row = self.screen.buffer[y]
                if not any(row[x].data.strip() or row[x].reverse for x in range(COLS)):
                    continue
                out.append(f"\x1b[{y + 1};1H")
                for x in range(COLS if y < ROWS - 1 else COLS - 1):
                    style = (row[x].bold, row[x].reverse)
                    if style != bright:
                        out.append("\x1b[0" + ";1" * style[0] + ";7" * style[1] + "m")
                        bright = style
                    out.append(row[x].data)
            c = self.screen.cursor
            out.append(f"\x1b[0m\x1b[{c.y + 1};{c.x + 1}H")
            return "".join(out).encode()

    def show(self, data):
        with self.lock:
            try:
                self.stream.feed(data)
            except Exception as e:  # a pyte quirk must not stop the line
                log("pyte:", repr(e))
                self.stream = self.pyte.ByteStream(self.screen)
            # A terminal nobody watches is stopped and reads nothing. What it misses is not
            # kept for it: it gets the picture when it wakes.
            for t in self.terminals:
                if time.time() - t.pulse > PULSE_S:
                    t.behind = True
                elif not t.behind:
                    t.send(data)

    def beat(self, terminal):
        """A sign of life from a terminal."""
        self.pulse = terminal.pulse = time.time()
        if terminal.behind:
            with self.lock:
                terminal.send(self.picture())

    def redraw(self):
        """Every terminal gets the whole picture with its next heartbeat."""
        with self.lock:
            for t in self.terminals:
                t.behind = True

    def type(self, data):
        for b in data:  # an operator's fingers, not a burst
            with self.lock:
                line = self.sock
            if line is None:
                return
            try:
                line.sendall(bytes([b]))
            except OSError:
                return
            time.sleep(0.02)


class Gone(Exception):
    """The machine this thread worked for was reset."""


class Machine:
    def __init__(self, args):
        sys.path[:0] = [os.path.join(args.assets, "python")]
        import pyte  # comes with the assets

        self.a = args
        self.sim = None
        self.generation = 0
        self.ready = self.stopped = False
        self.used = False
        self.began = time.time()
        self.lines = [Console(pyte) for _ in range(PORTS)]
        self.by_name = {name: self.lines[n] for name, n in CONSOLES.items()}
        self.wanted = threading.Event()
        self.lock = threading.Lock()

    # --- the machine -------------------------------------------------------
    def start(self):
        work = self.a.work
        shutil.rmtree(work, ignore_errors=True)
        for d in ("disk", "dump", "tape", "target/cos_117"):
            os.makedirs(os.path.join(work, d))
        media = os.path.join(self.a.assets, "media" if self.a.mode == "DEADSTART" else "install")
        subprocess.run(
            ["cp", "--reflink=auto", "--sparse=always", "-r", "--no-preserve=mode", media + "/.", work], check=True
        )
        self.generation += 1
        self.ready = self.stopped = self.used = False
        self.began = time.time()
        # An installation computes for minutes without a sector moved: no rests then.
        rest = "900" if self.a.mode == "DEADSTART" else "0"
        env = dict(os.environ, KH_REST_US=rest, KH_REST_EVERY="150", LD_LIBRARY_PATH=os.path.join(self.a.assets, "lib"))
        with open(os.path.join(work, "sim.log"), "wb") as out:
            self.sim = subprocess.Popen(
                [os.path.join(self.a.assets, "bin/cray_sim"), "-d", "cos.cfg"],
                cwd=work,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=out,
            )
        log("machine", self.generation, "pid", self.sim.pid)
        for n, c in enumerate(self.lines):
            c.clear()
            c.redraw()
            threading.Thread(target=self.read_line, args=(c, FIRST_PORT + n, self.generation), daemon=True).start()
        threading.Thread(target=self.guard(self.bring_up), args=(self.generation,), daemon=True).start()
        threading.Thread(target=self.guard(self.printer), args=(self.generation,), daemon=True).start()

    def stop(self):
        if self.sim and self.sim.poll() is None:
            self.sim.kill()  # it does not end for a TERM, and its disks are a copy
        if self.sim:
            self.sim.wait()

    def read_line(self, console, port, generation):
        while True:
            if generation != self.generation or self.sim.poll() is not None:
                return
            try:
                s = socket.create_connection(("127.0.0.1", port), 2)
                break
            except OSError:
                time.sleep(0.1)
        s.settimeout(None)  # the connect timeout would end a quiet line
        with console.lock:
            console.sock = s
        rest = b""
        while generation == self.generation:
            try:
                data = s.recv(65536)
            except OSError:
                break
            if not data:
                break
            clean, rest = strip_telnet(rest + data)
            console.show(clean)
        s.close()

    def guard(self, work):
        def run(generation):
            with contextlib.suppress(Gone):
                work(generation)

        return run

    # --- the operator ------------------------------------------------------
    def until(self, generation, test, secs):
        t = time.time()
        while time.time() - t < secs:
            if generation != self.generation:
                raise Gone
            if test():
                return True
            time.sleep(0.1)
        return False

    def quiet(self, generation, console, secs=1.0):
        """The line has printed nothing for a while (but for the clock of its screen)."""

        def look():
            return re.sub(r"\d\d:\d\d:\d\d", "", console.text())

        seen = [look(), time.time()]

        def still():
            now = look()
            if now != seen[0]:
                seen[:] = [now, time.time()]
            return time.time() - seen[1] > secs

        self.until(generation, still, 30)

    def command(self, generation, console, text, expect, on=None, secs=20):
        """Type on a quiet line, and again when the answer does not come."""
        on = on or console
        for _ in range(6):
            self.quiet(generation, console)
            console.type(text.encode() + b"\r")
            if self.until(generation, lambda: re.search(expect, on.text()), secs):
                return
            log("again:", text)
        raise RuntimeError(f"no answer to {text}")

    def bring_up(self, generation):
        t0 = time.time()
        kernel, station = self.by_name["kernel"], self.by_name["station"]
        try:
            if not self.until(generation, lambda: "IOP-0 KERNEL" in kernel.text(), 60):
                raise RuntimeError("the I/O Subsystem says nothing")
            self.quiet(generation, kernel, 2)
            self.command(generation, kernel, f"START COS_117 {self.a.mode}", "START COMPLETE", secs=60)
            self.command(generation, kernel, "STATION", "CRAY STATION", on=station)
            self.command(generation, station, "LOGON", r"IOS\.   L")
            self.answer(generation, station)
            for text in ("CLASS,ALL,ON", "LIMIT,5"):
                self.quiet(generation, station)
                station.type(text.encode() + b"\r")
            if self.a.mode == "INSTALL":
                self.make_catalog(generation, station)
            self.command(generation, station, "STATUS", "CRAY SYSTEM STATUS")
        except RuntimeError as e:
            log("bring-up failed:", e)
            if self.a.mode == "INSTALL":
                self.stop()
                os._exit(1)
            self.wanted.set()
            return
        self.ready = True
        log("COS is up after %.0f s" % (time.time() - t0))
        if self.a.mode == "INSTALL":  # the work directory holds the installed disks
            time.sleep(3)
            self.stop()
            os._exit(0)

    def answer(self, generation, station):
        """Watch the messages of STARTUP and answer the two it stops for."""
        asked, view, turned = {}, "", 0.0
        t0 = time.time()
        while time.time() - t0 < 600:
            if generation != self.generation:
                raise Gone
            body = station.text().split("END OF DATA")[0]
            if "STARTUP COMPLETE" in body:
                return
            m = re.search(r"\n\s*(\d+)\s+\d\d:\d\d\s+.*(CONFIGURATION CHANGES|I N S T A L L|NO LABEL WAS FOUND)", body)
            if m and time.time() - asked.get(m[2], 0) > 12:
                asked[m[2]] = time.time()
                word = "CONTINUE" if m[2].startswith("NO") else "GO"
                station.type(f"REPLY,{m[1]},{word}\r".encode())
                turned = time.time()
            elif time.time() - turned > 3:
                turned = time.time()
                view = {"": "STMSG", "STMSG": "STMSG,INFO", "STMSG,INFO": "+", "+": "STMSG"}[view]
                station.type(view.encode() + b"\r")
            time.sleep(0.2)
        raise RuntimeError("STARTUP did not complete")

    def make_catalog(self, generation, station):
        """The last step of an installation: GENCAT, after which COS can be deadstarted from the disks."""
        self.command(generation, station, "SUBMIT,JGENCAT", "SUBMIT,JGENCAT")
        self.command(generation, station, "STMSG", "GENCAT EXECUTION", secs=40)
        m = re.search(r"\n\s*(\d+)\s+\d\d:\d\d\s+GENCAT EXECUTION", station.text())
        station.type(f"REPLY,{m[1]},GO\r".encode())
        folder = os.path.join(self.a.run, "print")
        if not self.until(generation, lambda: any("GENCAT" in f for f in os.listdir(folder)), 180):
            raise RuntimeError("GENCAT did not finish")
        log("installed")

    # --- the printer -------------------------------------------------------
    def printer(self, generation):
        """Cut what the line printer has written into printouts, one file each."""
        path, done = os.path.join(self.a.work, "pr0.txt"), 0
        folder = os.path.join(self.a.run, "print")
        os.makedirs(folder, exist_ok=True)

        def size():
            try:
                return os.stat(path).st_size
            except OSError:
                return 0

        while True:
            self.until(generation, lambda at=done: size() > at, 1e9)
            seen, since = size(), time.time()
            while time.time() - since < PRINT_DONE_S or self.stopped:
                self.until(generation, lambda: False, 0.3)
                if size() != seen:
                    seen, since = size(), time.time()
            with open(path, "rb") as f:
                f.seek(done)
                text = f.read(seen - done)
            done = seen
            for part in re.split(rb"(?<=\f)(?=(?:[ ]*\n){0,14}[^\f]{0,4000}DATASET NAME = )", text):
                if not part.strip():
                    continue
                m = re.search(rb"DATASET NAME = (\w+)", part)
                name = m[1].decode() if m else "SNAP"
                file = os.path.join(folder, f"{time.time_ns() // 1000000}-{name}.txt")
                with open(file + ".new", "wb") as f:
                    f.write(part)
                os.replace(file + ".new", file)
                log("printed", os.path.basename(file), len(part))
            for old in sorted(os.listdir(folder))[:-KEEP_PRINTS]:
                os.unlink(os.path.join(folder, old))

    # --- the doors ---------------------------------------------------------
    def door(self, name, handler):
        path = os.path.join(self.a.run, name)
        if os.path.exists(path):
            os.unlink(path)
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(path)
        os.chmod(path, 0o666)
        srv.listen(8)

        def serve():
            while True:
                c, _ = srv.accept()
                threading.Thread(target=handler, args=(c,), daemon=True).start()

        threading.Thread(target=serve, daemon=True).start()

    def terminal(self, console):
        def handle(c):
            c.settimeout(None)
            terminal = Terminal(c)
            with console.lock:
                console.terminals.append(terminal)
                terminal.send(console.picture())
            while True:
                try:
                    data = c.recv(256)
                except OSError:
                    data = b""
                if not data:
                    break
                console.beat(terminal)
                keys = data.replace(b"\0", b"")
                if keys and self.ready:  # until then the operator has the keyboard
                    console.key = time.time()
                    self.used = True
                    console.type(keys)
            with console.lock:
                console.terminals.remove(terminal)
            c.close()

        return handle

    def control(self, c):
        words = c.makefile().readline().split()
        if words[:1] == ["reset"] and len(words) == 2 and words[1] in self.by_name:
            others = [k for name, k in self.by_name.items() if name != words[1]]
            if not self.used:
                answer = "fresh"
            elif any(
                k.key and time.time() - k.key < OTHER_IN_USE_S and time.time() - k.pulse < PULSE_S for k in others
            ):
                answer = "kept: the other console is in use"
            else:
                answer = "reset"
                self.wanted.set()
        elif words == ["status"]:
            answer = json.dumps(
                {
                    "ready": self.ready,
                    "starting_s": 0 if self.ready else round(time.time() - self.began),
                    "stopped": self.stopped,
                    "used": self.used,
                    "pid": self.sim.pid if self.sim else 0,
                    "screens": {n: k.text() for n, k in self.by_name.items()},
                }
            )
        else:
            answer = "?"
        with contextlib.suppress(OSError):
            c.sendall(answer.encode() + b"\n")
        c.close()

    def run(self):
        for name, console in self.by_name.items():
            os.makedirs(os.path.join(self.a.run, name), exist_ok=True)
            self.door(name + "/tty.sock", self.terminal(console))
        self.door("ctl.sock", self.control)
        self.start()
        while True:
            if self.wanted.wait(0.25) or self.sim.poll() is not None:
                self.wanted.clear()
                log("restarting the machine")
                self.stop()
                self.start()
            if not self.ready and self.a.mode == "DEADSTART" and time.time() - self.began > BRING_UP_S:
                log("the start is stuck")
                self.wanted.set()
                continue
            watched = any(time.time() - k.pulse < PULSE_S for k in self.by_name.values())
            if self.ready and watched == self.stopped:
                self.sim.send_signal(signal.SIGCONT if watched else signal.SIGSTOP)
                self.stopped = not watched
                log("awake" if watched else "asleep")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--assets", required=True, help="bin/ lib/ media/ python/")
    p.add_argument("--work", required=True, help="wiped at every start")
    p.add_argument("--run", required=True, help="where the sockets and the printouts go")
    p.add_argument("--mode", default="DEADSTART", help="parameter file of START: DEADSTART, or INSTALL on empty disks")
    m = Machine(p.parse_args())
    signal.signal(signal.SIGTERM, lambda *_: (m.stop(), os._exit(0)))
    m.run()


if __name__ == "__main__":
    main()
