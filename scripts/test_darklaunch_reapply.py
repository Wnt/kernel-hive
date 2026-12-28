"""A dark-launch overlay must survive a republish of the runtime documents.

THE INCIDENT. `serve-https-spa.sh publish_manifests` renders serve/tiles.json
and webroot/gallery-manifest.json whole, from the registry — so publishing them
dropped every row a dark launch had added. A dark launch is how a wave shows the
operator an install at /os/<id> before the station is a registry row, so every
landing silently took down every OTHER wave in flight (seven of them on pcbsd's
landing, 2026-09-03), and each of those waves had to notice and re-publish.

The fix has two halves and both are tested here: the declaration now carries the
rows it added, and `darklaunch-station.py reapply` puts them back. These tests
run entirely against a temp serve root — no box, no ssh.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "scripts/dev/darklaunch-station.py"


def fake_serve(tmp: Path) -> Path:
    serve = tmp / "serve"
    (serve / "webroot").mkdir(parents=True)
    (serve / "darklaunch.d").mkdir()
    (serve / "tiles.json").write_text(json.dumps({"freedos": {"udpPort": 54001, "hashFile": "/x"}}))
    (serve / "webroot/gallery-manifest.json").write_text(
        json.dumps({"schemaVersion": 1, "entries": [{"id": "freedos", "order": 1, "listed": True}]})
    )
    return serve


def fake_rig(tmp: Path, station: str, port: int) -> Path:
    rig = tmp / "rig"
    rig.mkdir()
    (rig / "signaling.json").write_text(json.dumps({"tile": station, "udpPort": port}))
    (rig / "cert_hash_b64.txt").write_text("hash\n")
    return rig


def tool(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)


class ReapplyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.serve = fake_serve(self.tmp)
        self.rig = fake_rig(self.tmp, "zzrig", 54999)
        published = tool(
            "publish", "zzrig", "--rig", str(self.rig), "--like", "freedos", "--serve-root", str(self.serve)
        )
        self.assertEqual(published.returncode, 0, published.stdout + published.stderr)

    def republish_from_the_registry(self) -> None:
        """What publish_manifests does: rewrite both documents, overlay and all."""
        (self.serve / "tiles.json").write_text(json.dumps({"freedos": {"udpPort": 54001, "hashFile": "/x"}}))
        (self.serve / "webroot/gallery-manifest.json").write_text(
            json.dumps({"schemaVersion": 1, "entries": [{"id": "freedos", "order": 1, "listed": True}]})
        )

    def tiles(self) -> dict:
        return json.loads((self.serve / "tiles.json").read_text())

    def entries(self) -> list[dict]:
        return json.loads((self.serve / "webroot/gallery-manifest.json").read_text())["entries"]

    def test_publish_records_the_rows_it_added_not_just_their_ids(self) -> None:
        decl = json.loads((self.serve / "darklaunch.d/zzrig.json").read_text())
        self.assertEqual(decl["overlay"]["tiles"]["udpPort"], 54999)
        self.assertEqual(decl["overlay"]["entry"]["id"], "zzrig")
        self.assertFalse(decl["overlay"]["entry"]["listed"])
        # verify-box-sync.sh's half of the contract is untouched: it reads
        # `darklaunch` + `files`, and subtracts the declared ids before hashing.
        self.assertEqual(decl["darklaunch"], "zzrig")
        self.assertEqual(len(decl["files"]), 2)
        for spec in decl["files"].values():
            self.assertEqual(spec["ids"], ["zzrig"])

    def test_a_republish_drops_the_overlay_and_reapply_restores_it(self) -> None:
        self.republish_from_the_registry()
        self.assertNotIn("zzrig", self.tiles())
        result = tool("reapply", "--serve-root", str(self.serve))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.tiles()["zzrig"]["udpPort"], 54999)
        self.assertIn("zzrig", [e["id"] for e in self.entries()])
        self.assertIn("re-overlaid 1 station(s): zzrig", result.stdout)

    def test_reapply_is_idempotent(self) -> None:
        """publish_manifests calls it on EVERY publish, so it may never accumulate rows."""
        for _ in range(3):
            tool("reapply", "--serve-root", str(self.serve))
        self.assertEqual([e["id"] for e in self.entries()].count("zzrig"), 1)

    def test_multiple_rigs_have_distinct_orders_after_publish_and_reapply(self) -> None:
        second = self.tmp / "second"
        second.mkdir()
        rig = fake_rig(second, "zzsecond", 54998)
        result = tool("publish", "zzsecond", "--rig", str(rig), "--like", "freedos", "--serve-root", str(self.serve))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.republish_from_the_registry()
        tool("reapply", "--serve-root", str(self.serve))
        orders = [entry["order"] for entry in self.entries()]
        self.assertEqual(len(orders), len(set(orders)))
        self.assertEqual({entry["id"] for entry in self.entries()}, {"freedos", "zzrig", "zzsecond"})

    def test_withdraw_then_reapply_does_not_resurrect_the_station(self) -> None:
        tool("withdraw", "zzrig", "--serve-root", str(self.serve))
        tool("reapply", "--serve-root", str(self.serve))
        self.assertNotIn("zzrig", self.tiles())

    def test_a_pre_payload_declaration_warns_loudly_instead_of_claiming_success(self) -> None:
        """Declarations written before this change carry no rows to restore."""
        path = self.serve / "darklaunch.d/zzrig.json"
        decl = json.loads(path.read_text())
        del decl["overlay"]
        path.write_text(json.dumps(decl))
        self.republish_from_the_registry()
        result = tool("reapply", "--serve-root", str(self.serve))
        self.assertEqual(result.returncode, 0)
        self.assertIn("WARNING zzrig has a pre-payload declaration", result.stdout)
        self.assertIn("re-overlaid 0 station(s)", result.stdout)
        self.assertNotIn("zzrig", self.tiles())


class RestoreOverlayTest(unittest.TestCase):
    """`publish --reset` makes POST /restore/<id> reach the rig (nokia9300, 2026-09-25:
    without a golden-manifest row the Restore button answered 404 and nothing happened)."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.serve = fake_serve(self.tmp)
        self.golden_path = self.serve / "golden-manifest.json"
        self.golden_path.write_text(
            json.dumps({"tiles": {"freedos": {"stationDir": "freedos", "resetMode": "loadvm"}}})
        )
        self.rig = fake_rig(self.tmp, "zzrig", 54999)
        (self.rig / "stream.env").write_text("SH_RESET_CTL_SOCK=work/run/ekactl.sock\nSH_RESET_CTL_VERB=quit\n")
        published = tool(
            "publish", "zzrig", "--rig", str(self.rig), "--like", "freedos", "--reset", "--serve-root", str(self.serve)
        )
        self.assertEqual(published.returncode, 0, published.stdout + published.stderr)

    def golden(self) -> dict:
        return json.loads(self.golden_path.read_text())["tiles"]

    def test_publish_adds_a_row_pointing_at_the_rig(self) -> None:
        row = self.golden()["zzrig"]
        self.assertEqual(row["resetMode"], "relaunch")
        self.assertEqual(row["stationPath"], str(self.rig))
        self.assertEqual(row["stationEnv"], str(self.rig / "stream.env"))
        decl = json.loads((self.serve / "darklaunch.d/zzrig.json").read_text())
        self.assertEqual(decl["files"][str(self.golden_path)], {"kind": "json-tiles-keys", "ids": ["zzrig"]})

    def test_republish_then_reapply_restores_the_row(self) -> None:
        self.golden_path.write_text(
            json.dumps({"tiles": {"freedos": {"stationDir": "freedos", "resetMode": "loadvm"}}})
        )
        tool("reapply", "--serve-root", str(self.serve))
        self.assertIn("zzrig", self.golden())
        self.assertIn("freedos", self.golden())

    def test_withdraw_and_republish_without_reset_take_the_row_back(self) -> None:
        again = tool("publish", "zzrig", "--rig", str(self.rig), "--like", "freedos", "--serve-root", str(self.serve))
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn("zzrig", self.golden())
        tool(
            "publish", "zzrig", "--rig", str(self.rig), "--like", "freedos", "--reset", "--serve-root", str(self.serve)
        )
        tool("withdraw", "zzrig", "--serve-root", str(self.serve))
        self.assertEqual(list(self.golden()), ["freedos"])


class ReadableTest(unittest.TestCase):
    """2026-12-28: smoke-rig.sh came in with labrun's umask 077, the documents were left
    0600, and the web server (its own user) answered 404 for every station."""

    def test_the_web_server_can_read_them_whatever_the_umask(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        serve = fake_serve(tmp)
        rig = fake_rig(tmp, "zzrig", 54999)
        live = [serve / "tiles.json", serve / "webroot/gallery-manifest.json"]
        for doc in live:
            doc.chmod(0o644)
        for args in (("publish", "zzrig", "--rig", str(rig), "--like", "freedos"), ("reapply",), ("withdraw", "zzrig")):
            command = [sys.executable, str(TOOL), *args, "--serve-root", str(serve)]
            done = subprocess.run(command, capture_output=True, text=True, umask=0o077)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            for doc in live:
                self.assertEqual(doc.stat().st_mode & 0o777, 0o644, f"{args[0]}: {doc.name}")


class DeployWiringTest(unittest.TestCase):
    """The root fix is only a fix if publish_manifests actually calls it."""

    def test_publish_manifests_reapplies_and_deploy_ships_the_tool(self) -> None:
        text = (REPO / "scripts/serve-https-spa.sh").read_text()
        body = text[text.index("publish_manifests() {") :]
        self.assertIn("reapply_darklaunch", body[: body.index("\n}\n") + 3])
        self.assertIn("cat > $DARKLAUNCH_PY", text)


if __name__ == "__main__":
    unittest.main()
