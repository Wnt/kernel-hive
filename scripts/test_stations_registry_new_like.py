"""`stations-registry.py new <id> --like <sibling> --production` must scaffold a
station that `validate` immediately accepts, with no render-order collisions.

Runs in a temporary repository containing only registry validation/generation
inputs. The scaffold's generated registry writes therefore stay
in the test copy while normal builds use the real working tree.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NEW_ID = "zztestlike"
SIB_ID = "freedos"

CREATED = [
    f"docs/guests/{NEW_ID}.md",
    f"registry/posters/{NEW_ID}.md",
    f"registry/stations/{NEW_ID}.json",
    f"scripts/build-guests/tiles/{NEW_ID}.sh",
    f"scripts/coldboot/{NEW_ID}-bootrec-arm.sh",
    f"spa/public/posters/{NEW_ID}",
    f"streamhost/stations/{NEW_ID}",
]
GENERATED = [
    "registry/generated/labctl-declarations.json",
    "scripts/build-guests/build-all.sh",
    "spa/src/data/posterIndex.ts",
    "spa/src/data/demoPrograms.ts",
    "spa/src/data/keyboards.ts",
    "spa/src/data/threeButtonMice.ts",
    "spa/src/three/archetypeRegistry.ts",
    "streamhost/bring-up-all.sh",
    "streamhost/stations-manifest.sh",
]

# `new --like` writes many canonical artifacts while its tests run. Keep its
# validation/generation root private so a parallel SPA build never observes a
# half-scaffolded station. These are the source
# directories read by registry validation/generation; large unrelated trees
# (assets, node_modules, and .git) are deliberately absent.
COPY_DIRS = (
    "registry",
    "scripts/stations_registry",
    "scripts/serve",
    "scripts/build-guests/tiles",
    "scripts/lib",
    "scripts/lint",
    "scripts/retronet/icq",
    "docs",
    "streamhost/stations",
    "streamhost/docs",
)
COPY_FILES = (
    "scripts/stations-registry.py",
    "scripts/poster_registry.py",
    "scripts/check-generated-drift.sh",
    "scripts/check-file-size.mjs",
    "scripts/serve/install-public-relay.sh",
    "scripts/dev/box-sync-pairs-selfcheck.sh",
    "streamhost/scripts/streamhost-station.sh",
)


def _run(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "scripts/stations-registry.py", *args],
        cwd=repo,
        capture_output=True,
        text=True,
    )


def _make_test_repo(root: Path) -> None:
    """Copy only registry-validation inputs, with empty stand-ins for hero files.

    Registry validation only checks that production hero paths exist; the
    generated gallery manifest uses the paths, never image contents.
    """
    for rel in COPY_DIRS:
        source = REPO / rel
        if source.is_dir():
            shutil.copytree(source, root / rel)
    for rel in COPY_FILES:
        source = REPO / rel
        if source.is_file():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    posters = root / "spa/public/posters"
    for station_file in sorted((root / "registry/stations").glob("*.json")):
        row = json.loads(station_file.read_text())
        is_production_stream = (
            row.get("lifecycle") == "production"
            and row.get("enabled")
            and row.get("stream", {}).get("transport") == "streamhost"
        )
        if is_production_stream:
            hero = posters / row["id"] / "desktop.webp"
            hero.parent.mkdir(parents=True, exist_ok=True)
            hero.touch()


class NewLikeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory(prefix="stations-registry-new-like-")
        cls.repo = Path(cls._tmp.name)
        _make_test_repo(cls.repo)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def setUp(self) -> None:
        for rel in CREATED:
            path = self.repo / rel
            if path.exists():
                self.fail(f"pre-existing {rel} would collide with this test; remove it first")
        # Snapshot the exact working-tree bytes of every GENERATED path before the
        # scaffold runs, so tearDown can put back precisely what was here --
        # never `git checkout -- GENERATED`, which resets to the last COMMIT and
        # silently discards any uncommitted regeneration/edit that predates this
        # test. Isolation from
        # the rest of the working tree, not from git history.
        self._generated_snapshot: dict[str, bytes | None] = {}
        for rel in GENERATED:
            path = self.repo / rel
            self._generated_snapshot[rel] = path.read_bytes() if path.exists() else None

    def tearDown(self) -> None:
        for rel in CREATED:
            path = self.repo / rel
            if path.is_dir():
                subprocess.run(["rm", "-rf", str(path)], check=True)
            elif path.exists():
                path.unlink()
        for rel, contents in self._generated_snapshot.items():
            path = self.repo / rel
            if contents is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(contents)

    def test_scaffold_then_validate_is_green_with_no_order_collisions(self) -> None:
        new_result = _run(self.repo, "new", NEW_ID, "--like", SIB_ID, "--production", "--slot", "auto")
        self.assertEqual(new_result.returncode, 0, new_result.stdout + new_result.stderr)
        self.assertTrue((self.repo / f"registry/stations/{NEW_ID}.json").is_file())
        self.assertTrue((self.repo / f"streamhost/stations/{NEW_ID}/qemu-streamhost.sh").is_file())
        self.assertTrue((self.repo / f"streamhost/stations/{NEW_ID}/station.env.fixture").is_file())

        validate_result = _run(self.repo, "validate")
        self.assertEqual(validate_result.returncode, 0, validate_result.stdout + validate_result.stderr)
        self.assertIn("VALID registry", validate_result.stdout)

        import json

        row = json.loads((self.repo / f"registry/stations/{NEW_ID}.json").read_text())
        sib = json.loads((self.repo / f"registry/stations/{SIB_ID}.json").read_text())
        self.assertEqual(row["lifecycle"], "production")
        self.assertTrue(row["enabled"])
        self.assertEqual(row["id"], NEW_ID)
        self.assertEqual(row["stationDir"], NEW_ID)
        self.assertNotEqual(row["stream"]["slot"], sib["stream"]["slot"])
        self.assertNotEqual(row["runtime"]["bringUpOrder"], sib["runtime"]["bringUpOrder"])
        self.assertNotEqual(row["render"]["bindingOrder"], sib["render"]["bindingOrder"])
        self.assertNotEqual(row["render"]["goldenOrder"], sib["render"]["goldenOrder"])
        self.assertNotEqual(row["render"]["stationsManifestOrder"], sib["render"]["stationsManifestOrder"])
        launcher = (self.repo / f"streamhost/stations/{NEW_ID}/qemu-streamhost.sh").read_text()
        self.assertNotIn(f"streamhost-{SIB_ID}", launcher)
        self.assertIn(f"streamhost-{NEW_ID}", launcher)

    def test_like_a_host_native_sibling_keeps_shared_aux_files_shared(self) -> None:
        # vic20's aux list names the vice-native engine's SHARED keysym table
        # beside its own fixture; only the fixture is the sibling's to copy.
        result = _run(self.repo, "new", NEW_ID, "--like", "vic20", "--production", "--slot", "auto")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        station = self.repo / f"streamhost/stations/{NEW_ID}"
        self.assertTrue((station / "station.env.fixture").is_file())
        self.assertFalse((station / "us-layout.keysyms").exists())
        row = json.loads((self.repo / f"registry/stations/{NEW_ID}.json").read_text())
        self.assertIn("streamhost/stations/vice-native/us-layout.keysyms", row["runtime"]["x11"]["auxFiles"])
        validate_result = _run(self.repo, "validate")
        self.assertEqual(validate_result.returncode, 0, validate_result.stdout + validate_result.stderr)


class LikeRewriteTest(unittest.TestCase):
    """The sibling rewrite must catch the BARE station dir, not only paths under it.

    `operator.labctl.dir` is `/data/vms/streamhost/stations/<id>` with nothing after
    the id. A slash-anchored pattern rewrote `qmp` (`.../<id>/qmp.sock`) and left
    `dir` pointing at the sibling; slackware's station-up found it on 2026-09-03
    (labctl drove tinycore's directory). A longer id that merely starts with the
    sibling's must not be touched.
    """

    def test_bare_station_dir_is_rewritten_and_longer_ids_are_not(self) -> None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from stations_registry.scaffold_like import _rewrite_like_text

        text = (
            '{"dir": "/data/vms/streamhost/stations/tinycore", '
            '"qmp": "/data/vms/streamhost/stations/tinycore/qmp.sock", '
            '"other": "/data/vms/streamhost/stations/tinycorex/qmp.sock", "id": "tinycore"}'
        )
        out = _rewrite_like_text(text, "tinycore", "slackware")
        self.assertIn('"dir": "/data/vms/streamhost/stations/slackware"', out)
        self.assertIn('"qmp": "/data/vms/streamhost/stations/slackware/qmp.sock"', out)
        self.assertIn('"other": "/data/vms/streamhost/stations/tinycorex/qmp.sock"', out)
        self.assertIn('"id": "slackware"', out)
        self.assertNotIn("stations/tinycore/", out)
        self.assertNotIn('stations/tinycore"', out)


if __name__ == "__main__":
    unittest.main()
