#!/usr/bin/env python3
"""mt32_song.py IN.MID OUT.MID TITLE — a type 0 MIDI file as Master Tracks Pro wants it.

The files ripped from the Ultima Underworld games are one track of all channels at
255 ticks a beat, with no time signature. Master Tracks Pro 3.6 (atarist) works at
240 and shows a row a track, so: format 1, 240 ticks, a conductor track, then a
track a channel, named after the sound of the MT-32 that it plays first (Owner's
Manual, "Preset patches"). Notes, volumes, pans and programs stay as they are.
"""

from __future__ import annotations

import sys

TICKS = 240
RHYTHM = 9

#: The 128 patches of an MT-32 as it leaves the factory.
_PATCHES = """AcouPiano1 AcouPiano2 AcouPiano3 ElecPiano1 ElecPiano2 ElecPiano3 ElecPiano4 Honkytonk
Elec_Org_1 Elec_Org_2 Elec_Org_3 Elec_Org_4 Pipe_Org_1 Pipe_Org_2 Pipe_Org_3 Accordion
Harpsi_1 Harpsi_2 Harpsi_3 Clavi_1 Clavi_2 Clavi_3 Celesta_1 Celesta_2
Syn_Brass1 Syn_Brass2 Syn_Brass3 Syn_Brass4 Syn_Bass_1 Syn_Bass_2 Syn_Bass_3 Syn_Bass_4
Fantasy Harmo_Pan Chorale Glasses Soundtrack Atmosphere Warm_Bell Funny_Vox
Echo_Bell Ice_Rain Oboe_2001 Echo_Pan DoctorSolo Schooldaze BellSinger SquareWave
Str_Sect_1 Str_Sect_2 Str_Sect_3 Pizzicato Violin_1 Violin_2 Cello_1 Cello_2
Contrabass Harp_1 Harp_2 Guitar_1 Guitar_2 Elec_Gtr_1 Elec_Gtr_2 Sitar
Acou_Bass1 Acou_Bass2 Elec_Bass1 Elec_Bass2 Slap_Bass1 Slap_Bass2 Fretless_1 Fretless_2
Flute_1 Flute_2 Piccolo_1 Piccolo_2 Recorder Pan_Pipes Sax_1 Sax_2
Sax_3 Sax_4 Clarinet_1 Clarinet_2 Oboe Engl_Horn Bassoon Harmonica
Trumpet_1 Trumpet_2 Trombone_1 Trombone_2 Fr_Horn_1 Fr_Horn_2 Tuba Brs_Sect_1
Brs_Sect_2 Vibe_1 Vibe_2 Syn_Mallet Windbell Glock Tube_Bell Xylophone
Marimba Koto Sho Shakuhachi Whistle_1 Whistle_2 Bottleblow Breathpipe
Timpani MelodicTom Deep_Snare Elec_Perc1 Elec_Perc2 Taiko Taiko_Rim Cymbal
Castanets Triangle Orche_Hit Telephone Bird_Tweet OneNoteJam WaterBells JungleTune"""
PATCHES = _PATCHES.split()


class SongError(ValueError):
    pass


def _number(data: bytes, at: int) -> tuple[int, int]:
    value = 0
    for _ in range(4):
        byte = data[at]
        at += 1
        value = value << 7 | byte & 127
        if byte < 128:
            return value, at
    raise SongError("a number of more than four bytes")


def _varlen(value: int) -> bytes:
    out = [value & 127]
    while value := value >> 7:
        out.append(value & 127 | 128)
    return bytes(reversed(out))


def read(data: bytes) -> tuple[int, list[tuple[int, bytes]]]:
    """Ticks a beat, and (tick, message) in order. A tempo is kept as its meta event."""
    if data[:4] != b"MThd" or data[8:12] != b"\0\0\0\1" or data[14:18] != b"MTrk":
        raise SongError("not a MIDI file of type 0")
    ticks = int.from_bytes(data[12:14], "big")
    if not 0 < ticks < 0x8000:
        raise SongError("time in frames, not in beats")
    at, end, now, status = 22, 22 + int.from_bytes(data[18:22], "big"), 0, 0
    events = []
    while at < min(end, len(data)):
        delta, at = _number(data, at)
        now += delta
        if data[at] & 128:
            status = data[at]
            at += 1
        if status == 0xFF:
            kind = data[at]
            size, at = _number(data, at + 1)
            if kind == 0x2F:
                break
            if kind == 0x51:
                events.append((now, b"\xff\x51\x03" + data[at : at + 3]))
            at += size
        elif status in (0xF0, 0xF7):
            size, at = _number(data, at)
            at += size
        elif status < 0x80:
            raise SongError(f"data without a status at {at}")
        else:
            size = 1 if status >> 4 in (0xC, 0xD) else 2
            events.append((now, bytes([status]) + data[at : at + size]))
            at += size
    return ticks, events


def _track(name: str, events: list[tuple[int, bytes]]) -> bytes:
    body = b"\0\xff\x03" + _varlen(len(name)) + name.encode("ascii")
    now = 0
    for tick, message in events:
        body += _varlen(tick - now) + message
        now = tick
    body += b"\0\xff\x2f\0"
    return b"MTrk" + len(body).to_bytes(4, "big") + body


def split(data: bytes, title: str) -> bytes:
    ticks, events = read(data)
    events = [((tick * TICKS + ticks // 2) // ticks, message) for tick, message in events]
    conductor = [(0, b"\xff\x58\x04\x04\x02\x18\x08")] + [e for e in events if e[1][0] == 0xFF]
    tracks = [_track(title, conductor)]
    for channel in range(16):
        mine = [e for e in events if e[1][0] != 0xFF and e[1][0] & 15 == channel]
        if not any(message[0] >> 4 == 9 and message[2] for _, message in mine):
            continue
        first = next((message[1] for _, message in mine if message[0] >> 4 == 0xC), None)
        name = "Rhythm" if channel == RHYTHM else PATCHES[first].replace("_", " ") if first is not None else "-"
        tracks.append(_track(name, mine))
    head = b"MThd\0\0\0\6\0\1" + len(tracks).to_bytes(2, "big") + TICKS.to_bytes(2, "big")
    return head + b"".join(tracks)


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], "rb") as f:
        song = split(f.read(1_000_000), argv[3])
    with open(argv[2], "wb") as f:
        f.write(song)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
