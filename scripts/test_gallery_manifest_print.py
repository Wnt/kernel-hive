"""`print` on the public gallery-manifest (emit_gallery_manifest): 'client' for a
station whose retronet.planes lists `print`, 'printer' for the station with an
`mfp` block, absent otherwise (so every other station's JSON is unchanged)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from stations_registry.render import emit_gallery_manifest  # noqa: E402


def _row(**overrides: object) -> dict:
    row = {
        "id": "win98",
        "era_year": 1998,
        "enabled": True,
        "museum": {"displayName": "Windows 98", "year": 1998, "lineage": "Windows", "arch": "x86", "accent": "#5B7FA6"},
        "spa": {"archetypeId": "putty-lcd", "transport": "streamhost", "eraLabel": "1998 · Win"},
        "render": {"bindingOrder": 1},
    }
    row.update(overrides)
    return row


def _print(row: dict) -> object:
    return json.loads(emit_gallery_manifest([row]))["entries"][0].get("print")


class PrintPlaneTest(unittest.TestCase):
    def test_client_printer_and_neither(self) -> None:
        self.assertEqual(_print(_row(retronet={"planes": ["web", "print"]})), "client")
        self.assertEqual(_print(_row(mfp={"port": 31477})), "printer")
        self.assertIsNone(_print(_row(retronet={"planes": ["web"]})))
        self.assertIsNone(_print(_row()))


if __name__ == "__main__":
    unittest.main()
