"""Registry `launchers`: what the validator refuses and what the SPA is handed."""

from __future__ import annotations

import unittest

from stations_registry import launchers as la


def station(entries: object, hold: int = 0, gap: int = 0) -> dict:
    env = {"SH_KEY_MIN_HOLD_MS": str(hold), "SH_KEY_MIN_GAP_MS": str(gap)} if hold + gap else {}
    return {"id": "t", "stream": {"transport": "streamhost"}, "runtime": {"stationEnv": env}, "launchers": entries}


def errors_for(row: dict) -> list[str]:
    errors: list[str] = []
    la.validate_launchers([row], errors)
    return errors


GOOD = {"label": "Flight", "keys": ["ctrl+esc", "r"], "command": "flight"}


class LaunchersTest(unittest.TestCase):
    def test_a_plain_launcher_passes(self) -> None:
        self.assertEqual(errors_for(station([GOOD])), [])
        self.assertEqual(errors_for({"id": "t"}), [])

    def test_chords_are_set1_scancodes(self) -> None:
        self.assertEqual(la.chord("ctrl+esc"), [0x1D, 0x01])
        self.assertEqual(la.chord("r"), [0x13])
        self.assertEqual(la.chord("f10"), [0x44])
        self.assertIsNone(la.chord("win+r"))
        self.assertIsNone(la.chord("ctrl+ctrl"))

    def test_refusals(self) -> None:
        for bad in (
            {**GOOD, "keys": []},
            {**GOOD, "keys": ["super"]},
            {**GOOD, "command": "flight\n"},
            {**GOOD, "command": " flight"},
            {**GOOD, "command": ""},
            {**GOOD, "label": " "},
            {**GOOD, "extra": 1},
            {**GOOD, "keyDelayMs": 5},
            {**GOOD, "perCharMs": True},
            "flight",
        ):
            self.assertEqual(len(errors_for(station([bad]))), 1, bad)
        self.assertEqual(len(errors_for(station([]))), 1)
        self.assertEqual(len(errors_for(station([GOOD, GOOD]))), 1)

    def test_pace_may_not_undercut_the_station(self) -> None:
        self.assertEqual(len(errors_for(station([GOOD], hold=80, gap=80))), 1)
        self.assertEqual(errors_for(station([{**GOOD, "perCharMs": 170}], hold=80, gap=80)), [])

    def test_needs_a_streaming_station(self) -> None:
        row = station([GOOD])
        row["stream"]["transport"] = "showcase"
        self.assertEqual(len(errors_for(row)), 1)

    def test_render_hands_the_spa_chords_not_names(self) -> None:
        text = la.render_launchers([station([{**GOOD, "hint": "Esc leaves"}])])
        self.assertIn('"chords"', text)
        self.assertNotIn('"keys"', text)
        self.assertIn("launchersFor", text)
        self.assertIn('"hint": "Esc leaves"', text)


if __name__ == "__main__":
    unittest.main()
