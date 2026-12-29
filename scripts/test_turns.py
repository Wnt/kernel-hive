"""Turns at a station and the load guard (serve/turns.py), on a clock of their own."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))

import turns  # noqa: E402

HOUR = turns.TURN_SECS


class Base(unittest.TestCase):
    def setUp(self):
        self.t = 1_000_000.0
        self.on = True
        self.full = False
        self.turns = self.make()

    def make(self):
        return turns.Turns(lambda: self.on, lambda _station: self.full, lambda: self.t, shared=frozenset({"printer"}))

    def ask(self, who, station="win95", **kw):
        """A page that shows the machine, unless `picture` says otherwise."""
        return self.turns.ask(station, who, **{"picture": True, **kw})

    def state(self, who, station="win95", **kw):
        return self.ask(who, station, **kw)["state"]

    def wait(self, secs, *pages, station="win95"):
        """Time passes, and these pages stay open."""
        end = self.t + secs
        while self.t < end:
            self.t = min(end, self.t + 15)
            for who in pages:
                self.ask(who, station)


class TestTurns(Base):
    def test_without_turns_a_page_hears_how_many_more_are_there(self):
        self.on = False
        self.assertEqual(self.ask("a"), {"state": "free"})
        self.assertEqual(self.ask("b"), {"state": "free", "others": 1})
        self.assertEqual(self.ask("a"), {"state": "free", "others": 1})
        self.assertEqual(self.ask("root", exempt=True), {"state": "free", "others": 2})
        self.wait(turns.ABSENT_SECS + 15, "a")
        self.assertEqual(self.ask("a"), {"state": "free"})

    def test_one_plays_and_the_others_stand_in_line_in_order(self):
        self.assertEqual(self.state("a"), "playing")
        self.assertEqual(self.ask("b"), {"state": "waiting", "place": 1, "waiting": 1, "atMostSeconds": HOUR})
        self.assertEqual(self.ask("c")["place"], 2)
        self.assertEqual(self.ask("a")["waiting"], 2)
        self.assertEqual(self.state("b", "macos9"), "playing")  # another machine is another line
        self.assertTrue(self.turns.plays("win95", "a"))
        self.assertFalse(self.turns.plays("win95", "b"))

    def dark(self, secs, who="a", **kw):
        """`who` looks at a page that never gets a picture."""
        for _ in range(secs // 15):
            self.t += 15
            self.ask(who, picture=False, **kw)

    def test_a_page_without_a_picture_gives_way_to_whoever_asks(self):
        self.ask("a", picture=None)  # the signaling document, which cannot tell
        self.ask("a", picture=False)
        self.dark(15)
        self.assertEqual(self.state("b"), "waiting")
        self.dark(15)
        self.assertEqual(self.state("root", exempt=True), "free")
        self.assertTrue(self.turns.plays("win95", "a"))
        self.assertEqual(self.state("b"), "ready")  # in line already, so they press to start
        self.assertFalse(self.turns.plays("win95", "a"))
        self.assertEqual(self.state("a", picture=False), "waiting")

    def test_a_newcomer_starts_at_once_where_a_page_tries_in_vain(self):
        self.ask("a", picture=False)
        self.dark(600)
        self.assertEqual(self.state("a", picture=False), "playing")  # nobody else wants it
        self.assertEqual(self.ask("b")["secondsLeft"], HOUR)

    def test_a_request_and_then_silence_is_a_page_without_a_picture(self):
        self.ask("a", picture=None)
        self.t += turns.PICTURE_SECS
        self.assertEqual(self.state("b"), "playing")

    def test_one_picture_keeps_the_turn(self):
        self.ask("a", picture=False)
        self.ask("a", picture=True)
        self.dark(60)  # loaded again, or the line is bad
        self.assertEqual(self.state("b"), "waiting")
        kept = json.loads(json.dumps(self.turns.dump()))
        self.turns = self.make()
        self.turns.load(kept)
        self.t += turns.PICTURE_SECS
        self.assertEqual(self.state("b"), "waiting")

    def test_a_hidden_page_is_not_timed(self):
        self.ask("a", picture=False)
        self.ask("a", picture=False, hidden=True)
        self.t += 60
        self.assertEqual(self.state("b"), "waiting")
        self.ask("a", picture=False)
        self.t += turns.PICTURE_SECS - 1
        self.assertEqual(self.state("b"), "waiting")
        self.t += 1
        self.assertEqual(self.state("b"), "ready")

    def test_an_hour_is_the_most_and_the_page_cannot_take_another_by_itself(self):
        self.ask("a")
        self.wait(HOUR - 1, "a")
        self.assertEqual(self.state("a"), "playing")
        self.wait(1, "a")
        self.assertEqual(self.ask("a"), {"state": "over", "reason": "ended", "waiting": 0, "inUse": False})
        self.assertFalse(self.turns.plays("win95", "a"))
        self.assertEqual(self.ask("a", join=True)["secondsLeft"], HOUR)

    def test_the_next_one_presses_to_start_and_the_last_one_goes_to_the_end(self):
        self.ask("a")
        self.ask("b")
        self.ask("c")
        self.wait(HOUR, "a", "b", "c")
        self.assertEqual(self.state("b"), "ready")
        self.assertEqual(self.ask("c")["place"], 2)
        self.assertEqual(self.ask("a", join=True)["place"], 3)
        self.assertEqual(self.ask("b", join=True)["secondsLeft"], HOUR)
        self.assertEqual(self.ask("c")["place"], 1)

    def test_an_offer_nobody_takes_goes_to_the_next(self):
        for who in "abc":
            self.ask(who)
        self.wait(HOUR, "a", "b", "c")
        self.wait(turns.OFFER_SECS, "b", "c")
        self.assertEqual(self.state("c"), "ready")
        self.assertEqual(self.ask("b")["reason"], "missed")

    def test_a_closed_tab_is_noticed(self):
        self.ask("a")
        self.ask("b")
        self.wait(turns.ABSENT_SECS + 15, "b")
        self.assertEqual(self.state("b"), "ready")

    def test_a_reload_keeps_the_turn_and_its_clock_and_leaving_ends_it_soon(self):
        self.ask("a")
        self.wait(600, "a", "b")
        self.turns.leave("win95", "a")
        self.t += 5
        self.assertEqual(self.ask("a")["secondsLeft"], HOUR - 605)
        self.turns.leave("win95", "a")
        self.wait(turns.RETURN_SECS + 15, "b")
        self.assertEqual(self.state("b"), "ready")

    def test_a_silent_player_gets_the_rest_of_the_turn_but_no_second_one(self):
        self.ask("a")
        self.wait(600)
        self.assertEqual(self.turns.summary()["inUse"], 0)
        self.assertEqual(self.ask("a")["secondsLeft"], HOUR - 600)
        self.wait(HOUR - 600)
        self.assertEqual(self.ask("a")["reason"], "ended")

    def test_a_silent_player_is_behind_whoever_played_since(self):
        self.ask("a")
        self.wait(600)
        self.assertEqual(self.ask("b")["secondsLeft"], HOUR)
        self.assertEqual(self.state("a"), "waiting")
        self.turns.leave("win95", "b")
        self.wait(30, "a")
        # The station ends whatever plays with an earlier end than the last one it saw.
        self.assertGreater(self.ask("a", join=True)["until"], self.t + HOUR - 1)

    def test_an_offer_to_a_closed_page_goes_on_soon(self):
        for who in "abc":
            self.ask(who)
        self.wait(HOUR, "a", "b", "c")
        self.turns.leave("win95", "b")
        self.t += 5
        self.assertEqual(self.state("b"), "ready")  # it was only a reload
        self.turns.leave("win95", "b")
        self.wait(turns.RETURN_SECS + 15, "c")
        self.assertEqual(self.state("c"), "ready")

    def test_leaving_does_not_lengthen_a_silence(self):
        self.ask("a")
        self.t += 80
        self.turns.leave("win95", "a")
        self.t += 11
        self.assertEqual(self.state("b"), "playing")

    def test_an_admin_gets_in_and_takes_nobodys_turn(self):
        self.ask("a")
        self.assertEqual(self.state("root", exempt=True), "free")
        self.assertEqual(self.state("a"), "playing")
        self.assertEqual(self.state("root", "irix", exempt=True), "free")
        self.assertEqual(self.state("b", "irix"), "playing")
        self.assertTrue(self.turns.plays("win95", "root", exempt=True))

    def test_the_printer_has_no_turns(self):
        self.assertEqual([self.state(w, "printer") for w in "ab"], ["free", "free"])

    def test_a_line_has_an_end_and_one_address_only_so_much_of_it(self):
        self.ask("a")
        for i in range(turns.MAX_LINE_PER_ADDRESS):
            self.assertEqual(self.state(f"x{i}", address="192.0.2.1"), "waiting")
        self.assertEqual(self.state("one-more", address="192.0.2.1"), "full")
        for i in range(turns.MAX_LINE - turns.MAX_LINE_PER_ADDRESS):
            self.assertEqual(self.state(f"y{i}", address=f"198.51.100.{i}"), "waiting")
        self.assertEqual(self.state("last", address="203.0.113.1"), "full")

    def test_switched_on_the_first_to_come_plays_on_and_switched_off_everybody_does(self):
        self.on = False
        self.assertEqual([self.state(w) for w in "abc"], ["free"] * 3)
        self.on = True
        self.assertEqual(self.state("c"), "waiting")
        self.assertEqual(self.ask("a")["secondsLeft"], HOUR)
        self.assertEqual(self.state("b"), "waiting")
        self.on = False
        self.assertEqual([self.state(w) for w in "abc"], ["free"] * 3)

    def test_a_restart_of_the_server_changes_nothing(self):
        for who in "abc":
            self.ask(who)
        self.wait(HOUR, "a", "b", "c")
        self.ask("b", join=True)
        self.wait(300, "a", "b", "c")
        before = [self.ask(w) for w in "abc"]
        saved = json.loads(json.dumps(self.turns.dump()))
        self.turns = self.make()
        self.turns.load(saved)
        self.assertEqual([self.ask(w) for w in "abc"], before)

    def test_nothing_is_kept_about_a_station_nobody_uses(self):
        self.ask("a")
        self.t += turns.OVER_SECS * 2
        self.assertEqual(self.turns.summary()["stations"], [])
        self.assertEqual(self.turns.dump(), {})

    def test_the_summary_counts(self):
        for who in "abc":
            self.ask(who)
        self.ask("d", "irix")
        got = self.turns.summary()
        self.assertEqual((got["inUse"], got["players"], got["waiting"]), (2, 2, 2))
        self.assertEqual(got["stations"][0], {"station": "win95", "players": 1, "waiting": 2, "secondsLeft": HOUR})


class TestTheLoadGuard(Base):
    def test_a_sleeping_machine_stays_asleep_and_one_in_use_goes_on(self):
        for self.on in (False, True):
            self.turns = self.make()
            self.full = False
            self.ask("a")
            self.full = True
            with self.subTest(turns=self.on):
                self.assertEqual(self.state("b", "irix"), "resting")
                self.assertFalse(self.turns.plays("irix", "b"))
                self.assertFalse(self.turns.awake("irix"))
                self.assertIn(self.state("a"), ("free", "playing"))
                self.assertTrue(self.turns.plays("win95", "a"))
                self.assertTrue(self.turns.awake("win95"))
                self.assertEqual(self.state("b"), "waiting" if self.on else "free")
                self.full = False
                self.assertIn(self.state("b", "irix"), ("free", "playing"))

    def test_the_line_goes_on_but_a_machine_without_one_falls_asleep(self):
        self.ask("a")
        self.ask("b")
        self.full = True
        self.wait(HOUR, "a", "b")
        self.assertEqual(self.state("b", join=True), "playing")
        self.wait(HOUR, "b")
        self.assertEqual(self.state("b", join=True), "resting")

    def test_an_admin_wakes_a_machine_and_then_it_is_in_use(self):
        self.full = True
        self.assertEqual(self.state("root", exempt=True), "free")
        self.assertEqual(self.state("a"), "playing")

    def test_resting_leaves_no_trace(self):
        self.full = True
        self.ask("a")
        self.assertEqual(self.turns.dump(), {})


if __name__ == "__main__":
    unittest.main()
