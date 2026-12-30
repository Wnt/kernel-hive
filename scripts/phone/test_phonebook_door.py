"""The phone book and the exchange's front door (split from test_exchange.py, which is at the size cap)."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import door
import phonebook


class PhoneBook(unittest.TestCase):
    HERE = os.path.dirname(os.path.abspath(__file__))

    def setUp(self):
        with open(os.path.join(self.HERE, "exchange.json"), encoding="utf-8") as f:
            self.cfg = json.load(f)

    def test_every_number_is_one_museum_machine(self):
        lines = [(m["station"], m["number"]) for m in self.cfg["modems"] if m["number"]]
        lines += [(self.cfg["printer"]["station"], self.cfg["printer"]["number"])]
        lines += self.cfg["reserved"].items()
        self.assertEqual(len({n for _, n in lines}), len(lines))
        self.assertEqual(len({s for s, _ in lines}), len(lines))
        for station, number in lines:
            self.assertRegex(number, r"^408 555 01\d\d$")  # the range nobody real can have
            row = os.path.join(self.HERE, "../../registry/stations", f"{station}.json")
            if station not in self.cfg["planned"]:
                self.assertTrue(os.path.exists(row), station)

    def test_the_book_has_only_machines_that_answer(self):
        names = [t for t, _ in phonebook.entries(self.cfg, "win95")]
        self.assertEqual(names[0], "HP Printer")
        self.assertNotIn("Windows 95", names)
        self.assertEqual(len(names), len([m for m in self.cfg["modems"] if m.get("title")]))

    def test_a_printer_that_forgets_the_first_form_is_told_again(self):
        book, posts, setup = {}, [], []

        class Page(BaseHTTPRequestHandler):
            def reply(self, text):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(text.encode())

            def do_POST(self):
                form = urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
                posts.append(form)
                if len(posts) > 1:
                    book[form["Entry_Num"][0]] = form["Fax_Number"][0]
                self.reply("")

            def do_PUT(self):
                setup.append(self.rfile.read(int(self.headers["Content-Length"])).decode())
                self.reply("")

            def do_GET(self):  # the set-up, too, is forgotten the first time
                if self.path == "/DevMgmt/FaxConfigDyn.xml":
                    return self.reply(setup[-1] if len(setup) > 1 else "SystemSetupComplete>false<")
                self.reply(" ".join(book.values()))

            def log_message(self, *a):
                pass

        srv = HTTPServer(("127.0.0.1", 0), Page)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        asked = []
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.addCleanup(udp.close)
        udp.bind(("127.0.0.1", 0))

        def snmp():  # answers a SET and a GET as the printer does: the binding with the value it has now
            for _ in range(4):
                q, who = udp.recvfrom(2048)
                asked.append(q)
                udp.sendto(q[:13] + b"\xa2" + q[14:].replace(b"\x05\x00", b"\x04\x04\0\0\0\0"), who)

        threading.Thread(target=snmp, daemon=True).start()
        with unittest.mock.patch.object(phonebook.time, "sleep"):
            ok = phonebook.fill_printer(
                [("Magic Cap", "555-0197"), ("OS/2 Warp", "555-0140")],
                "4085550150",
                f"http://127.0.0.1:{srv.server_port}",
                10,
                udp.getsockname()[1],
            )
        self.assertTrue(ok)
        self.assertEqual(
            asked[0].hex(), "302b02010004067075626c6963a31e020101020100020100"
            "3013" "3011" "060c2b060104010b020403051f00" "020100"
        )  # fmt: skip
        self.assertEqual(book, {"1": "5550197", "2": "5550140"})
        self.assertIn("<fax:SystemSetupComplete>true<", setup[-1])
        self.assertIn("<dd:PhoneNumber>4085550150<", setup[-1])

    def test_a_redirect_is_not_followed(self):
        asked = []

        class Moved(BaseHTTPRequestHandler):
            def do_GET(self):
                asked.append(self.path)
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                self.send_response(302)
                self.send_header("Location", "/elsewhere")
                self.end_headers()

            do_PUT = do_POST = do_GET

            def log_message(self, *a):
                pass

        srv = HTTPServer(("127.0.0.1", 0), Moved)
        self.addCleanup(srv.server_close)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.assertFalse(
            phonebook.fill_printer([("A", "555-0101")], "4085550150", f"http://127.0.0.1:{srv.server_port}", 0)
        )
        self.assertNotIn("/elsewhere", asked)
        self.assertTrue(asked)


class TheDoor(unittest.TestCase):
    """The helper that keeps the service's rights: it opens what the configuration names."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)
        self.path = os.path.join(self.dir, "com1.sock")
        self.srv = socket.socket(socket.AF_UNIX)
        self.addCleanup(self.srv.close)
        self.srv.bind(self.path)
        self.srv.listen()

    def test_connects_and_follows_no_link(self):
        with door.connect(self.path) as s:
            self.assertTrue(s.getblocking())
            s.sendall(b"AT")
            peer, _ = self.srv.accept()
            with peer:
                self.assertEqual(peer.recv(2), b"AT")
        os.symlink(self.path, os.path.join(self.dir, "link.sock"))
        os.symlink(self.dir, os.path.join(self.dir, "sub"))
        for path in ("link.sock", "sub/com1.sock", "absent"):
            with self.assertRaises(OSError):
                door.connect(os.path.join(self.dir, path))
        with self.assertRaises(OSError):
            door.connect(self.dir)

    def test_only_what_is_named(self):
        ours, theirs = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        leases = os.path.join(self.dir, "wake")
        t = threading.Thread(
            target=door.serve, args=(theirs, {"line:a": self.path}, {"a"}, leases, door.Kept(set(), {}))
        )
        t.start()
        d = door.Door(ours)
        with d.open("line:a") as s:
            s.sendall(b"x")
        for name in ("line:b", self.path):
            with self.assertRaises(OSError):
                d.open(name)
        d.lease("a")
        with self.assertRaises(OSError):
            d.lease("../a")
        self.assertEqual(os.listdir(leases), ["a.lease"])
        ours.close()
        t.join(5)
        theirs.close()
        self.assertFalse(t.is_alive())

    def test_a_kept_connection_is_there_after_a_restart(self):
        note = os.path.join(self.dir, "notify")
        systemd = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.addCleanup(systemd.close)
        systemd.bind(note)
        systemd.settimeout(2)
        first = door.Kept({"line.a"}, {"NOTIFY_SOCKET": note})
        first.open("line:a", self.path).close()
        self.assertEqual(systemd.recv(200), b"FDSTOREREMOVE=1\nFDNAME=line.a")
        said, (fd,), _, _ = socket.recv_fds(systemd, 200, 1)
        self.assertEqual(said, b"FDSTORE=1\nFDNAME=line.a")
        machine, _ = self.srv.accept()
        self.addCleanup(machine.close)

        second = door.Kept({"line.a"}, {"NOTIFY_SOCKET": note})
        second.found["line.a"] = socket.socket(fileno=fd)  # as systemd hands it over
        with second.open("line:a", self.path) as again:
            again.sendall(b"hello")
        self.assertEqual(machine.recv(9), b"hello")

        dead, end = socket.socketpair()
        end.close()
        second.found["line.a"] = dead  # the station has started anew meanwhile
        second.open("line:a", self.path).close()
        self.srv.settimeout(2)
        self.srv.accept()[0].close()

    def test_the_exit_code_comes_through(self):
        code = (
            "import sys; sys.path.insert(0, sys.argv[1]); import door; door.split({}, set(), '/x', None); sys.exit(3)"
        )
        r = subprocess.run([sys.executable, "-c", code, os.path.dirname(os.path.abspath(door.__file__))])
        self.assertEqual(r.returncode, 3)


if __name__ == "__main__":
    unittest.main()
