#!/usr/bin/env python3
"""Cuts the sounds of the machines' printers from recordings of real ones (docs/lab/PRINTER-SOUNDS.md).

    scripts/dev/printer-sounds.py <folder with the recordings> [<name of a kit> ...]

The recordings are named as RECORDINGS says; where they come from is in
spa/src/museum/printers/kits/NOTICE.md. Needs numpy and ffmpeg.
"""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np

RATE = 32000
KITS = Path(__file__).resolve().parents[2] / "spa/src/museum/printers/kits"
RECORDINGS = {
    "old": "181420.ogg",
    "office": "320008.ogg",
    "star": "Star-LC-10-printer-01.ogg",
    "serial": "Matrix_van_een_printer_zonder_ponsband.ogg",
    "line": "Printer.ogg",
    "typewriter": "Smith-Corona_Prestige_Auto_12_typing.ogg",
    "laser": "758569.ogg",
    "small": "693696.ogg",
    "motor": "639711.ogg",
}
# Lines a second of the line printer in the recording: 1100 a minute.
LINES_S = 18.43
LOUD = 0.16
folder = Path()


def heard(name: str, start: float, end: float) -> np.ndarray:
    """A stretch of a recording, without what rumbles below 70 Hz."""
    command = ["ffmpeg", "-v", "error", "-i", str(folder / RECORDINGS[name]), "-ac", "1", "-ar", str(RATE)]
    raw = subprocess.run([*command, "-f", "f32le", "-"], capture_output=True, check=True).stdout
    sound = np.frombuffer(raw, np.float32).astype(float)
    pad = RATE // 2
    first = max(0, int(start * RATE) - pad)
    piece = sound[first : int(end * RATE) + pad]
    tones = np.fft.rfft(piece)
    tones *= np.clip((np.fft.rfftfreq(len(piece), 1 / RATE) - 40) / 30, 0, 1)
    piece = np.fft.irfft(tones, len(piece))
    begin = int(start * RATE) - first
    return piece[begin : begin + int((end - start) * RATE)]


def loudness(sound: np.ndarray) -> np.ndarray:
    ten = RATE // 100
    return np.sqrt((sound[: len(sound) // ten * ten].reshape(-1, ten) ** 2).mean(1))


def shaped(sound: np.ndarray, up: float, down: float) -> np.ndarray:
    """Fades in over 1/up of it, and out over 1/down."""
    return sound * np.minimum(1, np.linspace(0, up, len(sound))) * np.minimum(1, np.linspace(down, 0, len(sound)))


def quiet(sound: np.ndarray, near: float, around: float = 0.3) -> int:
    """Where the machine makes the least noise, in the middle of 40 ms."""
    levels = np.convolve(loudness(sound), np.ones(4) / 4, "same")
    low, high = max(0, int((near - around) * 100)), int((near + around) * 100) + 1
    return (low + int(np.argmin(levels[low:high]))) * (RATE // 100)


def loop(sound: np.ndarray, start: int, end: int, seam: float = 0.03) -> np.ndarray:
    """A piece that goes on without a seam: its end is blended into what came before its start."""
    over = int(seam * RATE)
    piece = sound[start:end].copy()
    up = np.linspace(0, 1, over)
    piece[-over:] = piece[-over:] * np.sqrt(1 - up) + sound[start - over : start] * np.sqrt(up)
    return piece


def between_lines(name: str, start: float, end: float) -> np.ndarray:
    sound = heard(name, start - 0.5, end + 0.5)
    return loop(sound, quiet(sound, 0.5), quiet(sound, end - start + 0.5))


def line_printer(start: float, lines: int) -> np.ndarray:
    sound = heard("line", start - 0.5, start + lines / LINES_S + 0.5)
    first = quiet(sound, 0.5, 0.03)
    return loop(sound, first, first + round(lines / LINES_S * RATE), 0.01)


def fast_line_printer() -> np.ndarray:
    """Twice as many lines: the recording over itself, half a line later."""
    lines = line_printer(203, 110)
    return lines + np.roll(line_printer(213, 110), round(RATE / LINES_S / 2))


def slow_line_printer() -> np.ndarray:
    """Single lines of the recording, seven a second, and the drum turning between them."""
    chance = np.random.default_rng(128)
    source = heard("line", 200, 230)
    room = heard("line", 32.8, 35.6)  # without a voice in it
    long, apart = round(RATE / LINES_S), RATE // 7
    made = np.tile(loop(room, RATE // 10, RATE // 10 + 7 * RATE // 3), 4)[: 7 * RATE]
    for line in range(49):
        if line % 17 == 16:
            continue  # an empty line
        near = 0.5 + chance.random() * 28
        first = quiet(source, near, 0.04)
        at = line * apart + int(chance.normal(0, 0.002) * RATE) + RATE // 100
        stroke = shaped(source[first : first + long], 12, 4)
        made[at : at + long] += stroke[: len(made) - at] * chance.uniform(0.85, 1.1)
    return made


def strokes() -> list[np.ndarray]:
    """Single strokes of the typewriter, 0.14 s each."""
    source = heard("typewriter", 18, 28)
    levels = loudness(source)
    peaks = [i for i in range(3, len(levels) - 14) if levels[i] == levels[i - 3 : i + 14].max()]
    found = [(i - 2) * (RATE // 100) for i in peaks if levels[i] > 0.35 * levels.max()]
    return [shaped(source[first : first + int(0.14 * RATE)], 30, 5) for first in found]


def typebars() -> np.ndarray:
    """Strokes at the ten a second of a console, and the carriage going back."""
    chance = np.random.default_rng(254)
    struck = strokes()
    back = shaped(heard("typewriter", 14.55, 15.45), 20, 20)
    made = np.zeros(10 * RATE)
    at = 0.03
    for line in (21, 34, 12):
        for column in range(line):
            if column % 6 != 5:
                stroke = struck[chance.integers(len(struck))]
                begin = int((at + chance.normal(0, 0.004)) * RATE)
                made[max(0, begin) : max(0, begin) + len(stroke)] += stroke * chance.uniform(0.75, 1)
            at += 0.1
        begin = int(at * RATE)
        made[begin : begin + len(back)] += 1.6 * back
        at += 0.75
    return made[: int(at * RATE)]


def last_sheet(name: str, start: float, end: float) -> np.ndarray:
    """The sheet falls into the tray, and the motors run down."""
    sound = heard(name, start, end)
    return shaped(sound, len(sound) / RATE / 0.02, len(sound) / RATE / 1.5)


def motor() -> np.ndarray:
    sound = heard("motor", 12.55, 14.7)
    return loop(sound, RATE // 5, 2 * RATE, 0.15)


MADE: dict[str, Callable[[], np.ndarray]] = {
    "matrix80": lambda: between_lines("old", 16, 24.4),
    "matrix120": lambda: between_lines("office", 0.9, 5.0),
    # A short printout is to be heard at once, so the loop starts where the needles do.
    "starlc10": lambda: np.roll(between_lines("star", 13.2, 22.4), -int(0.6 * RATE)),
    "serial": lambda: between_lines("serial", 6.1, 16.2),
    "line1100": lambda: line_printer(203, 110),
    "line2200": fast_line_printer,
    "line430": slow_line_printer,
    # One after another, for typewriters that tell of each stroke; STROKE_S in printers/typewriter.ts is their length.
    "strokes": lambda: np.concatenate(strokes()[:16]),
    "typebars": typebars,
    "laser": lambda: last_sheet("laser", 26.35, 37.5),
    "smalllaser": lambda: last_sheet("small", 7.4, 16.5),
    "motor": motor,
}


def keep(name: str, sound: np.ndarray) -> None:
    levels = loudness(sound)
    sound = sound * LOUD / np.percentile(levels, 95)
    # A stroke that stands out is rounded off, and not the rest made quieter for it.
    sound = np.where(np.abs(sound) > 0.6, np.sign(sound) * (0.6 + 0.35 * np.tanh((np.abs(sound) - 0.6) / 0.35)), sound)
    samples = np.round(sound * 32767).astype("<i2").tobytes()
    command = ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
    subprocess.run([*command, "-compression_level", "12", str(KITS / f"{name}.flac")], input=samples, check=True)
    print(f"{name}: {len(sound) / RATE:.2f} s, peak {np.abs(sound).max():.2f}")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for kit in sys.argv[2:] or MADE:
        keep(kit, MADE[kit]())
