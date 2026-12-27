"""POST /mfp/<station>/api/lay: a printed sheet with a visitor's writing on it goes to
the scanner. test_mfp_route.py's: a fake front end, a shim handler."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_mfp_route import Base, FakeUnit, mfp_route  # noqa: E402


class Lay(Base):
    def post(self, path, body):
        self.t[0] += 10
        given = {"raw": body} if isinstance(body, bytes) else {"body": body}
        return self.call("POST", f"/mfp/hpm477/{path}", **given)[0]

    def test_a_written_sheet_goes_on_reserialised(self):
        side = {
            "page": "p000003-cmyk.png",
            "marks": [{"pen": "ball", "at": [0, 10000, 5, 6]}, {"pen": "marker", "at": [1, 2]}],
        }
        for body, want in (
            ({"on": "glass", "front": side}, None),
            ({"on": "feeder", "front": side, "back": {"page": "p000004-cmyk.png"}},
             {"on": "feeder", "front": side, "back": {"page": "p000004-cmyk.png", "marks": []}}),
            ({"on": "feeder", "front": side, "back": None}, {"on": "feeder", "front": side}),
            ({"on": "glass", "front": dict(side, marks=[{"pen": "ball", "at": [1234, 5678] * 15000}])}, None),
        ):  # fmt: skip
            self.assertEqual(self.post("api/lay", body), 200)
            self.assertEqual(FakeUnit.seen[-1][1], "/api/lay")
            self.assertEqual(json.loads(FakeUnit.seen[-1][2]), want or body)

    def test_a_sheet_that_is_no_printed_page_or_no_writing_is_refused(self):
        page = "p000003-cmyk.png"
        dot = {"pen": "ball", "at": [1, 1]}
        for body in (
            {"on": "table", "front": {"page": page}},
            {"on": "glass"},
            {"on": "glass", "front": {"page": page}, "back": {"page": page}},
            {"on": "glass", "front": {"page": "../../etc/passwd"}},
            {"on": "glass", "front": {"page": "p000003-ch0.png"}},
            {"on": "glass", "front": {"page": page, "picture": "x"}},
            {"on": "glass", "front": {"page": page, "marks": [dict(dot, pen="crayon")]}},
            {"on": "glass", "front": {"page": page, "marks": [dict(dot, at=[1])]}},
            {"on": "glass", "front": {"page": page, "marks": [dict(dot, at=[1, 10001])]}},
            {"on": "glass", "front": {"page": page, "marks": [dict(dot, at=[1, 1.5])]}},
            {"on": "glass", "front": {"page": page, "marks": [dot] * 2001}},
            {"on": "glass", "front": {"page": page, "marks": [dict(dot, at=[1, 1] * 16001)]}},
        ):
            self.assertEqual(self.post("api/lay", body), 400, str(body)[:200])
        self.assertEqual(FakeUnit.seen, [])

    def test_a_sheet_from_another_printer_goes_on_as_it_came(self):
        for on in ("glass", "feeder"):
            self.assertEqual(self.post(f"api/paper/{on}", b"x\x9c rows"), 200)
            self.assertEqual(FakeUnit.seen[-1][1:], (f"/api/paper/{on}", b"x\x9c rows"))
        self.assertEqual(self.post("api/paper/glass", bytes(mfp_route.PAPER_CAP + 1)), 413)
        self.assertEqual(self.post("api/paper/table", b"x"), 404)
        self.assertEqual(len(FakeUnit.seen), 2)


if __name__ == "__main__":
    unittest.main()
