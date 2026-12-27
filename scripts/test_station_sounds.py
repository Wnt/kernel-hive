"""Whether the MT-32 sounds, as the 3D hall asks for it (scripts/serve/station_sounds.py)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "serve")]

for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import mfp_route  # noqa: E402
import station_sounds  # noqa: E402

from test_station_prints import Asked  # noqa: E402

try:
    import station_access
except ModuleNotFoundError:  # it needs fido2, which only the server's own environment has
    station_access = None

QUIET = b"1 2 3 4 5 R |vol:100"
LOUD = b"\x01 2 3 \x01 5 R |vol:100"


class Sounding(unittest.TestCase):
    def setUp(self):
        self.display = station_sounds.Display()

    def test_a_song_sounds_and_stops(self):
        saw = self.display.saw
        self.assertFalse(saw(QUIET, 0))
        self.assertTrue(saw(LOUD, 4))
        self.assertTrue(saw(QUIET, 8), "between two notes")
        self.assertTrue(saw(QUIET, 12))
        self.assertFalse(saw(QUIET, 21))

    def test_a_machine_asleep_in_a_song_is_silent(self):
        self.assertFalse(any(self.display.saw(LOUD, at) for at in range(0, 60, 4)))

    def test_what_changed_while_nobody_asked_is_no_music(self):
        self.display.saw(QUIET, 0)
        self.assertFalse(self.display.saw(LOUD, 3600))

    def test_a_message_without_a_part_is_no_music(self):
        self.display.saw(QUIET, 0)
        self.assertFalse(self.display.saw(b"2|Strings|Str Sect 1", 4))


class Route(unittest.TestCase):
    def ask(self, path, **asked):
        handler = Asked(**asked)
        station_sounds.dispatch(handler, path, None, lambda _h: None, buckets=mfp_route.Buckets())
        return handler

    def test_reads_the_display(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "atarist" / "mt32.lcd"
            file.parent.mkdir()
            fresh = {"atarist": station_sounds.Display()}
            with mock.patch.multiple(station_sounds, STATIONS=folder, _seen=fresh, LOOK_S=0):
                self.assertEqual(self.said(), {"sounding": False}, "no display yet")
                file.write_bytes(QUIET + b"\n0" + bytes(100))
                self.assertEqual(self.said(), {"sounding": False})
                file.write_bytes(LOUD + b"\n1" + bytes(100))
                self.assertEqual(self.said(), {"sounding": True})

    def said(self):
        return json.loads(self.ask("/sounding/atarist").wfile.getvalue())

    def test_no_other_station_and_no_way_out(self):
        for name in ("win95", "../atarist", "atarist/mt32.lcd", ""):
            self.assertEqual(self.ask(f"/sounding/{name}").code, 404, name)

    def test_a_stranger_needs_the_collection_to_be_open(self):
        self.assertEqual(self.ask("/sounding/atarist", public=True).code, 401)

    @unittest.skipUnless(station_access, "needs fido2")
    def test_a_closed_machine_is_silent_too(self):
        self.assertIn("atarist", station_access._USES.fullmatch("/sounding/atarist").groups())


if __name__ == "__main__":
    unittest.main()
