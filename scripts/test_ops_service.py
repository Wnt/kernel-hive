"""The operations service's fence: one user, one vocabulary, plain values only.

What the walk-in plane does through it is `scripts/serve/test_walkin_wiring.py`,
which runs its whole story in both shapes.
"""

from __future__ import annotations

import json
import os
import socket
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SERVE = Path(__file__).resolve().parent / "serve"
if str(SERVE) not in sys.path:
    sys.path.append(str(SERVE))
import ops_client  # noqa: E402
import ops_protocol  # noqa: E402
import ops_server  # noqa: E402
import station_docs  # noqa: E402
from walkin import BrokerError  # noqa: E402

SEAMS = ("SIGNAL_CONFIG", "GOLDEN_MANIFEST", "RESET_SCRIPT", "WITHDRAWN", "_systemctl")
UNITS = "streamhost@os2warp.service loaded active running x\nstreamhost@w.service loaded inactive dead x\n"


class FakeBroker:
    def __init__(self):
        self.access = "closed"
        self.calls = []

    def own_of(self, user_id):
        self.calls.append(("own_of", user_id))
        return {"station": "os2warp", "clone": "walkin-os2warp-1"}

    def release(self, user_id, identity):
        raise BrokerError(f"{identity} is not yours")

    def signal_entries(self):
        return {}

    def tick(self):
        return {}


class OpsService(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        station = self.tmp / "station"
        station.mkdir()
        (station / "cert_hash_b64.txt").write_text("c3RhdGlvbmhhc2g=\n")
        (station / "signaling.json").write_text('{"tile": "os2warp"}')
        self.station = station
        self._saved = {k: getattr(ops_server, k) for k in SEAMS}
        ops_server.WITHDRAWN = self.tmp / "withdrawn"
        self.systemctl = []
        ops_server._systemctl = lambda *args: self.systemctl.append(args) or UNITS
        ops_server.SIGNAL_CONFIG = self.tmp / "tiles.json"
        ops_server.SIGNAL_CONFIG.write_text(
            json.dumps({"os2warp": {"udpPort": 1, "hashFile": str(station / "cert_hash_b64.txt")}})
        )
        ops_server.GOLDEN_MANIFEST = self.tmp / "golden.json"
        ops_server.GOLDEN_MANIFEST.write_text('{"tiles": {"os2warp": {}}}')
        ops_server.RESET_SCRIPT = self.tmp / "reset.sh"
        ops_server.RESET_SCRIPT.write_text('echo "reset $1"; [ "$1" = os2warp ]\n')
        self.ops = ops_server.Ops()
        self.ops.broker = FakeBroker()
        self._socket = ops_client.SOCKET
        self.server = self.serve({os.getuid()})

    def serve(self, uids):
        ops_client.SOCKET = str(self.tmp / f"ops-{len(os.listdir(self.tmp))}.sock")
        server = ops_server.Server(Path(ops_client.SOCKET), self.ops, uids)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server

    def tearDown(self):
        ops_client.SOCKET = self._socket
        for name, value in self._saved.items():
            setattr(ops_server, name, value)
        self.addCleanup(self._tmp.cleanup)

    def test_the_broker_answers_and_its_refusal_keeps_its_type(self):
        broker = ops_client.RemoteBroker()
        self.assertEqual(broker.own_of("w1")["clone"], "walkin-os2warp-1")
        with self.assertRaisesRegex(BrokerError, "not yours"):
            broker.release("w1", "walkin-os2warp-2")
        broker.access = "open"
        self.assertEqual((self.ops.broker.access, broker.access), ("open", "open"))
        with self.assertRaises(ops_client.OpsError):
            broker.access = "everyone"

    def test_only_the_vocabulary_and_only_plain_values(self):
        for method, args in (
            ("reap_orphans", []),
            ("__init__", []),
            ("answer", ["tick", []]),
            ("own_of", [{"a": 1}]),
            ("own_of", ["x" * 500]),
            ("own_of", ["a\nb"]),
            ("own_of", []),
            ("restore", ["../../etc"]),
            ("restore", ["win95"]),
            ("signal_docs", ["/etc/passwd"]),
            ("station_unit", ["../os2warp", "stop"]),
            ("station_unit", ["win95", "stop"]),
            ("station_unit", ["os2warp", "disable"]),
            ("station_unit", ["os2warp", True]),
        ):
            with self.subTest(method=method, args=args), self.assertRaises(ops_client.OpsError):
                ops_client.call(method, *args)
        self.assertEqual(self.ops.broker.calls, [])
        self.assertEqual(self.systemctl, [])

    def test_another_user_gets_no_answer(self):
        self.serve({os.getuid() + 1})
        with self.assertRaises(ops_client.OpsError):
            ops_client.call("ready")

    def test_restore_and_published_documents(self):
        self.assertEqual(ops_client.restore("os2warp"), {"rc": 0, "detail": "reset os2warp"})
        docs = ops_client.signal_docs("os2warp")
        self.assertEqual(docs, {"certHash": "c3RhdGlvbmhhc2g=", "signaling": {"tile": "os2warp"}})

    def test_a_stopped_station_is_marked_until_it_starts_again(self):
        marker = ops_server.WITHDRAWN / "os2warp"
        for act, marked in (("stop", True), ("stop", True), ("start", False), ("restart", False)):
            ops_client.call("station_unit", "os2warp", act)
            self.assertIs(marker.exists(), marked)
            self.assertEqual(self.systemctl.pop(), (act, "--no-block", "streamhost@os2warp.service"))
        self.assertEqual(ops_client.call("units"), {"os2warp": "active", "w": "inactive"})

    def test_a_link_is_not_a_published_document(self):
        (self.tmp / "secret").write_text("c2VjcmV0c2VjcmV0\n")
        target = self.station / "cert_hash_b64.txt"
        target.unlink()
        target.symlink_to(self.tmp / "secret")
        with self.assertRaises(ops_client.OpsError):
            ops_client.signal_docs("os2warp")
        with self.assertRaises(OSError):
            station_docs.read(target)

    def test_a_restarted_service_is_noticed(self):
        broker = ops_client.RemoteBroker()
        broker.tick()
        self.assertFalse(broker.started_again)
        self.ops._token = "another"
        broker.tick()
        self.assertTrue(broker.started_again)

    def test_a_garbage_line_closes_quietly(self):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
            conn.connect(ops_client.SOCKET)
            conn.sendall(b"not json\n")
            self.assertEqual(conn.recv(10), b"")
        self.assertTrue(ops_client.call("ready"))

    def test_every_broker_call_exists_on_the_broker(self):
        from walkin import Broker  # noqa: PLC0415

        for name in ops_protocol.BROKER:
            self.assertTrue(callable(getattr(Broker, name, None)), name)


if __name__ == "__main__":
    unittest.main()
