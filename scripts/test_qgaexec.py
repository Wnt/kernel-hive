"""exec_kind qga against a stand-in for the guest agent on a unix socket."""

import base64
import json
import os
import re
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "labctl.d"))
import qgaexec  # noqa: E402

LINE = re.compile(r"set /p KHC=<(\S+)&cmd /d /s /c !KHC! >(\S+) 2>&1 <nul")


class Agent(socketserver.StreamRequestHandler):
    """Files in a dict; the hand-over line runs its command with /bin/sh."""

    def handle(self):
        srv = self.server
        self.wfile.write(b'{"return": {"stale": true}}\n')  # an earlier client's answer
        for raw in self.rfile:
            req = json.loads(raw.replace(b"\xff", b""))
            verb, args = req["execute"], req["arguments"]
            srv.verbs.append(verb)
            if verb == srv.drop:
                return
            try:
                answer = {"return": getattr(self, verb.replace("-", "_"))(srv, args)}
            except KeyError as err:
                answer = {"error": {"class": "GenericError", "desc": f"no such file {err}"}}
            lead = b"\xff" if verb == "guest-sync-delimited" else b""
            self.wfile.write(lead + json.dumps(answer).encode() + b"\n")

    def guest_sync_delimited(self, _srv, args):
        return args["id"]

    def guest_file_open(self, srv, args):
        if args["mode"] == "wb":
            srv.files[args["path"]] = b""
        srv.handles.append([args["path"], srv.files[args["path"]]])
        return len(srv.handles) - 1

    def guest_file_write(self, srv, args):
        srv.files[srv.handles[args["handle"]][0]] = base64.b64decode(args["buf-b64"])
        return {}

    def guest_file_read(self, srv, args):
        handle = srv.handles[args["handle"]]
        part, handle[1] = handle[1][:7000], handle[1][7000:]
        return {"count": len(part), "buf-b64": base64.b64encode(part).decode(), "eof": not handle[1]}

    def guest_file_close(self, _srv, _args):
        return {}

    def guest_exec(self, srv, args):
        line = args["arg"][-1]
        assert '"' not in line, "the agent would escape a quote"
        srv.code = 0
        found = LINE.fullmatch(line)
        if found:
            quoted = srv.files[found[1]].decode()
            assert quoted[0] == '"' and quoted.endswith('"\r\n')
            done = subprocess.run(
                ["/bin/sh", "-c", quoted[1:-3]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
            )
            srv.files[found[2]], srv.code = done.stdout, srv.force or done.returncode
        else:
            assert line.startswith("del /q " + qgaexec.TEMP)
            srv.files.clear()
        srv.hang = bool(found) and "never" in quoted
        return {"pid": 7}

    def guest_exec_status(self, srv, _args):
        if srv.hang:
            return {"exited": False}
        return {"exited": True, "signal" if srv.code >= 0xC0000000 else "exitcode": srv.code}


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True


class TestQgaExec(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.srv = Server(os.path.join(self.dir, "qga.sock"), Agent)
        self.srv.files, self.srv.handles, self.srv.verbs = {}, [], []
        self.srv.drop, self.srv.force = None, 0
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def test_output_stderr_quotes_and_exit_code(self):
        got = qgaexec.run(self.dir, """echo "it's" '$HOME'; echo err >&2; exit 3""")
        self.assertEqual(got, (3, b"it's $HOME\nerr\n", ""))
        self.assertEqual(self.srv.files, {})

    def test_long_output_and_three_calls(self):
        for _ in range(3):
            code, out, _ = qgaexec.run(self.dir, "yes 0123456789 | head -3000")
            self.assertEqual((code, len(out)), (0, 33000))

    def test_timeout_is_124(self):
        code, out, diag = qgaexec.run(self.dir, "echo never", 0.2)
        self.assertEqual((code, out), (qgaexec.RC_TIMEOUT, b"never\n"))
        self.assertIn("still be running", diag)

    def test_a_large_code_is_not_success(self):
        for code, want in ((256, 1), (9009, 9009 & 0xFF), (0xC0000005, 5)):
            self.srv.force = code
            self.assertEqual(qgaexec.run(self.dir, "true")[0], want)

    def test_channel_faults_are_125(self):
        for verb in ("guest-exec", "guest-exec-status", "guest-file-read"):
            self.srv.drop = verb
            code, out, diag = qgaexec.run(self.dir, "echo x")
            self.assertEqual((code, out), (qgaexec.RC_CHANNEL, b""))
            self.assertTrue(diag)
        self.assertEqual(qgaexec.run(self.dir + "/none", "echo x")[0], qgaexec.RC_CHANNEL)

    def test_an_unsendable_command_is_refused_before_the_guest(self):
        for cmd in ("a\nb", "x" * 1001):
            self.assertEqual(qgaexec.run(self.dir, cmd)[0], qgaexec.RC_CHANNEL)
        self.assertEqual(self.srv.verbs, [])


if __name__ == "__main__":
    unittest.main()
