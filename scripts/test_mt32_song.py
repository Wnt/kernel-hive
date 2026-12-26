"""The songs of the atarist station's MT-32, as Master Tracks Pro gets them."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent / "build-guests" / "lib"))
import mt32_song


def song(track: bytes, ticks: int = 255, kind: int = 0) -> bytes:
    head = b"MThd\0\0\0\6" + bytes([0, kind, 0, 1]) + ticks.to_bytes(2, "big")
    return head + b"MTrk" + len(track).to_bytes(4, "big") + track


END = b"\0\xff\x2f\0"
# channel 2: Str Sect 1, a note of one beat with running status; channel 10: one drum
TRACK = b"\0\xc1\x30\0\x91\x3c\x40\x81\x7f\x3c\0\0\x99\x24\x7f" + END


class Mt32Song(unittest.TestCase):
    def test_one_track_a_channel_with_the_name_of_its_sound(self):
        out = mt32_song.split(song(TRACK), "TITLE")
        self.assertEqual(out[8:14], b"\0\1\0\3\0\xf0")
        self.assertEqual(out.count(b"MTrk"), 3)
        for name in (b"\x05TITLE", b"\x0aStr Sect 1", b"\x06Rhythm"):
            self.assertIn(b"\0\xff\x03" + name, out)

    def test_a_beat_stays_a_beat(self):
        ticks, events = mt32_song.read(song(TRACK))
        self.assertEqual((ticks, events[2]), (255, (255, b"\x91\x3c\0")))
        self.assertIn(b"\0\x91\x3c\x40" + b"\x81\x70" + b"\x91\x3c\0", mt32_song.split(song(TRACK), "T"))

    def test_a_channel_without_notes_has_no_track(self):
        self.assertEqual(mt32_song.split(song(b"\0\xb3\x07\x40" + END), "T").count(b"MTrk"), 1)

    def test_the_tempo_goes_to_the_conductor(self):
        out = mt32_song.split(song(b"\0\xff\x51\x03\7\xa1\x20" + TRACK), "T")
        self.assertLess(out.index(b"\xff\x51\x03\7\xa1\x20"), out.index(b"Str Sect"))

    def test_the_factory_patches(self):
        self.assertEqual(len(mt32_song.PATCHES), 128)
        self.assertTrue(all(len(name) <= 10 for name in mt32_song.PATCHES))

    def test_names_in_a_saved_song(self):
        saved = b"SCOR" + bytes(60) + b"".join(b"TK%02d" % n + bytes(3) + b"@" + bytes(56) for n in range(3))
        out = mt32_song.label(song(TRACK), saved)
        self.assertEqual(len(out), len(saved))
        self.assertEqual(out[128 + 8 : 128 + 19], b"\x0aStr Sect 1")
        self.assertEqual(out[128 + 49 : 128 + 51], b"\x02\x31")
        self.assertEqual((out[192 + 8 : 192 + 15], out[192 + 49 : 192 + 51]), (b"\x06Rhythm", b"\x0a\0"))
        with self.assertRaises(mt32_song.SongError):
            mt32_song.label(song(TRACK), saved[:130])

    def test_what_is_not_such_a_file_is_refused(self):
        for data in (b"", b"RIFF" + bytes(40), song(TRACK, kind=1), song(TRACK, ticks=0x8000), song(b"\0\x40\x40")):
            with self.assertRaises(mt32_song.SongError):
                mt32_song.read(data)


if __name__ == "__main__":
    unittest.main()
