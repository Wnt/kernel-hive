"""The museum hall's rooms follow the years in the registry (blender/halls/rooms.py)."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "blender/halls"))

import rooms  # noqa: E402


class HallRooms(unittest.TestCase):
    def test_a_missing_year_fails(self):
        for entry in ({"id": "magiccap"}, {"id": "magiccap", "era_year": None}, {"id": "magiccap", "era_year": "1995"}):
            with self.assertRaisesRegex(ValueError, "magiccap"):
                rooms.year_of(entry)

    def test_eras_begin_where_the_doors_say(self):
        years = (1970, 1979, 1980, 1989, 1990, 1995, 2009, 2026)
        self.assertEqual([rooms.room_of(year) for year in years], [0, 0, 1, 2, 3, 4, 5, 7])

    def test_a_bake_of_other_years_is_found(self):
        entries = [{"id": "perq", "era_year": 1986}, {"id": "lisa", "era_year": 1983}, {"id": "nt4", "era_year": 1996}]
        # The entrance hall, then the rooms. A machine that stays in its room gets its new year.
        lisa = {"id": "lisa", "year": 1981}
        baked = [
            [lisa],
            [],
            [lisa, {"id": "perq", "year": 1983}],
            [{"id": "gone", "year": 1985}],
            [],
            [{"id": "nt4", "year": 1996}],
        ]
        self.assertEqual(rooms.set_years(baked, entries), [("perq", 1983, 1986)])
        self.assertEqual(lisa["year"], 1983)

    def test_cabinets_stand_on_the_floor(self):
        self.assertTrue(rooms.on_floor({"size_m": [4.4, 1.85, 1.9]}))
        self.assertFalse(rooms.on_floor({"size_m": [0.6, 0.56, 0.7]}))
        self.assertTrue(rooms.on_floor({"size_m": [0.6, 0.56, 0.7], "floor": True}))

    def test_every_station_in_the_gallery_has_a_year(self):
        command = [sys.executable, str(REPO / "scripts/stations-registry.py"), "emit", "gallery-manifest.json"]
        for entry in json.loads(subprocess.check_output(command, stderr=subprocess.DEVNULL))["entries"]:
            if entry.get("listed") is not False and entry["transport"] != "showcase":
                with self.subTest(station=entry["id"]):
                    rooms.year_of(entry)


if __name__ == "__main__":
    unittest.main()
