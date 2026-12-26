"""scripts/cdc/cdc.py: the CDC 6600's jobs, from their source to tape images."""

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent / "cdc"
sys.path.insert(0, str(HERE))
import cdc  # noqa: E402


def blocks(tape: bytes):
    """The blocks of a tape image as 60-bit words, None for a tape mark."""
    at, out = 0, []
    while at < len(tape):
        size = int.from_bytes(tape[at : at + 4], "little")
        at += 4
        if not size:
            out.append(None)
            continue
        assert tape[at + size : at + size + 4] == size.to_bytes(4, "little")
        bits = int.from_bytes(tape[at : at + size], "big")
        count = size * 8 // 60
        out.append([bits >> size * 8 - 60 * (i + 1) & cdc.M60 for i in range(count)])
        at += size + 4
    return out


class Tapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            deadstart = Path(folder) / "ds.tap"
            deadstart.write_bytes(cdc.record([1, 2, 3]) + cdc.MARK * 2)
            cdc.main(deadstart, folder + "/out")
            cls.tapes = {f.stem: f.read_bytes() for f in Path(folder, "out").iterdir()}

    def test_the_library_gets_the_console_program_before_the_first_tape_mark(self):
        first, tub, *rest = blocks(self.tapes["ds"])
        self.assertEqual(first[:3], [1, 2, 3])
        self.assertEqual(tub[0] >> 42, cdc.display("TUB", 3) >> 42)
        self.assertEqual(rest, [None, None])

    def test_a_job_is_cards_a_program_and_two_tape_marks(self):
        for name in ("bubble", "eye"):
            cards, *program, one, two = blocks(self.tapes[name])
            self.assertEqual((one, two), (None, None))
            self.assertEqual(cards[0] >> 60 - 6 * len(name), cdc.display(name.upper(), len(name)) >> 60 - 6 * len(name))
            self.assertLess(len(program[-1]), 512, "a full block would not end the record")
            self.assertEqual(
                program[0][0] >> 60 - 6 * len(name), cdc.display(name.upper(), len(name)) >> 60 - 6 * len(name)
            )


class Words(unittest.TestCase):
    def test_a_real_number_is_normalized_and_a_negative_one_its_complement(self):
        self.assertEqual(cdc.Central.real(1.0), 0o17204000000000000000)
        self.assertEqual(cdc.Central.real(-1.0), 0o17204000000000000000 ^ cdc.M60)

    def test_a_card_ends_with_twelve_zero_bits(self):
        for length in range(1, 24):
            self.assertEqual(cdc.cards(["A" * length])[-1] & 0o7777, 0, length)


if __name__ == "__main__":
    unittest.main()
