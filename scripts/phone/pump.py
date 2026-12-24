"""The sound of a fax on a telephone line, made and heard with the spandsp library.

The museum's exchange speaks of frames, page data and tones at exact times; a machine whose
modem is software (the DataRover 840: Magic Cap runs V.21, V.27ter, V.29 and V.17 on its own
processor) speaks sound. `Speaker` turns frames and page data into samples, `Listener` turns
samples into frames, page data and dialled digits. Both work at LINE_RATE samples a second,
the DataRover's; spandsp works at 8000, so each has a resampler.

Needs libspandsp.so.2 (Debian: libspandsp2t64) and numpy.
"""

from __future__ import annotations

import ctypes as C
import itertools

import numpy as np

LINE_RATE = 7200
DSP_RATE = 8000
GAP = 600  # 75 ms of silence between two signals, in DSP samples (T.30)
V21, V21_CH2, SYNC = "v21", 1, 1
CARRIER_DOWN, CARRIER_UP, TRAINED, TRAIN_FAILED, FRAMING_OK, END_OF_DATA = -1, -2, -4, -5, -6, -7
GET_BIT = C.CFUNCTYPE(C.c_int, C.c_void_p)
PUT_BIT = C.CFUNCTYPE(None, C.c_void_p, C.c_int)
FRAME = C.CFUNCTYPE(None, C.c_void_p, C.POINTER(C.c_uint8), C.c_int, C.c_int)
TONES = {"dial": (350, 440), "ringback": (440, 480), "busy": (480, 620), "ced": (2100,), "cng": (1100,)}
CADENCE = {"ringback": (2.0, 4.0), "busy": (0.5, 0.5), "cng": (0.5, 3.0)}

_lib = None


class FskSpec(C.Structure):
    _fields_ = [
        ("name", C.c_char_p),
        ("freq_zero", C.c_int),
        ("freq_one", C.c_int),
        ("tx_level", C.c_int),
        ("min_level", C.c_int),
        ("baud_rate", C.c_int),
    ]


def lib():
    """spandsp, with the signatures of what is used here."""
    global _lib
    if _lib is not None:
        return _lib
    s = C.CDLL("libspandsp.so.2")
    p, i, sz = C.c_void_p, C.c_int, C.c_size_t
    for name, res, args in (
        ("v17_tx_init", p, [p, i, i, GET_BIT, p]),
        ("v17_tx_restart", i, [p, i, i, i]),
        ("v29_tx_init", p, [p, i, i, GET_BIT, p]),
        ("v27ter_tx_init", p, [p, i, i, GET_BIT, p]),
        ("v17_rx_init", p, [p, i, PUT_BIT, p]),
        ("v17_rx_restart", i, [p, i, i]),
        ("v29_rx_init", p, [p, i, PUT_BIT, p]),
        ("v29_rx_restart", i, [p, i, i]),
        ("v27ter_rx_init", p, [p, i, PUT_BIT, p]),
        ("v27ter_rx_restart", i, [p, i, i]),
        ("fsk_tx_init", p, [p, p, GET_BIT, p]),
        ("fsk_rx_init", p, [p, p, i, PUT_BIT, p]),
        ("hdlc_rx_init", p, [p, i, i, i, FRAME, p]),
        ("hdlc_rx_put_bit", None, [p, i]),
        ("dtmf_rx_init", p, [p, p, p]),
        ("dtmf_rx_get", sz, [p, C.c_char_p, i]),
        ("dtmf_rx", i, [p, p, i]),
    ):
        f = getattr(s, name)
        f.restype, f.argtypes = res, args
    for kind in ("v17", "v29", "v27ter", "fsk"):
        for way in ("tx", "rx"):
            f = getattr(s, f"{kind}_{way}")
            f.restype, f.argtypes = i, [p, p, i]
            getattr(s, f"{kind}_{way}_free").argtypes = [p]
    for way in ("hdlc_rx_free", "dtmf_rx_free"):
        getattr(s, way).argtypes = [p]
    _lib = s
    return s


def v21_spec():
    specs = (FskSpec * 2).in_dll(lib(), "preset_fsk_specs")
    return C.byref(specs[V21_CH2])


class Resampler:
    """A rational polyphase resampler that keeps its state between blocks."""

    def __init__(self, up: int, down: int, taps: int = 24) -> None:
        self.up, self.down = up, down
        n = np.arange(taps * up) - (taps * up - 1) / 2
        cut = 0.94 / max(up, down)
        h = np.sinc(n * cut) * cut * np.kaiser(taps * up, 7.0) * up
        self.bank = h.reshape(taps, up).T[:, ::-1]  # one row per phase, oldest sample first
        self.taps = taps
        self.hist = np.zeros(taps - 1)
        self.pos = 0  # in 1/up samples, from the first new sample

    def __call__(self, x) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        buf = np.concatenate((self.hist, x))
        end = len(x) * self.up
        at = np.arange(self.pos, end, self.down)
        self.pos = (self.pos + len(at) * self.down) - end
        if len(at) == 0:
            self.hist = buf[len(buf) - (self.taps - 1) :]
            return np.zeros(0, np.int16)
        idx, phase = at // self.up, at % self.up
        win = np.lib.stride_tricks.sliding_window_view(buf, self.taps)[idx]
        out = np.einsum("ij,ij->i", win, self.bank[phase])
        self.hist = buf[len(buf) - (self.taps - 1) :]
        return np.clip(np.rint(out), -32768, 32767).astype(np.int16)


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return ~crc & 0xFFFF


FLAG = (0, 1, 1, 1, 1, 1, 1, 0)


def reverse(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


REVERSED = bytes(reverse(b) for b in range(256))


def frame_bits(frame: bytes):
    """A frame with its check sequence and zero insertion, then one flag."""
    ones = 0
    for b in frame + crc16(frame).to_bytes(2, "little"):
        for k in range(8):
            bit = b >> k & 1
            yield bit
            ones = ones + 1 if bit else 0
            if ones == 5:
                yield 0
                ones = 0
    yield from FLAG


def data_bits(data: bytes):
    for b in data:
        for k in range(8):
            yield b >> k & 1


def rate_of(mod: str) -> int:
    return 300 if mod == V21 else int(mod.rsplit("-", 1)[1])


class Carrier:
    """One transmission. Bits come from a queue that may still grow (`add_*`) until `finish`;
    meanwhile a frame carrier sends flags. A page that comes slower than the line takes it
    gets T.4 fill: extra zeros inside an end-of-line code, where a fax machine allows them."""

    LOW_WATER_S = 0.25

    def __init__(self, mod: str, hdlc: bool, short: bool = False, lead: int = 0) -> None:
        s = lib()
        self.mod, self.hdlc = mod, hdlc
        self.parts: list = [itertools.chain.from_iterable(itertools.repeat(FLAG, lead))]
        self.finished = self.over = False
        self.pending = self.zeros = 0  # data bits not sent yet; zeros in a row just sent
        self.low = 0 if hdlc else int(rate_of(mod) * self.LOW_WATER_S)
        self._cb = GET_BIT(self._get_bit)
        kind = "fsk" if mod == V21 else mod.split("-")[0].replace("v27", "v27ter")
        if kind == "fsk":
            self.state = s.fsk_tx_init(None, v21_spec(), self._cb, None)
        else:
            self.state = getattr(s, f"{kind}_tx_init")(None, rate_of(mod), 0, self._cb, None)
            if short:
                s.v17_tx_restart(self.state, rate_of(mod), 0, 1)
        self._tx, self._free = getattr(s, f"{kind}_tx"), getattr(s, f"{kind}_tx_free")

    def _get_bit(self, _):
        if not self.hdlc:
            if not self.finished and self.zeros >= 11 and self.pending < self.low:
                return 0
            bit = self._next_bit()
            if bit >= 0:
                self.pending -= 1
                self.zeros = 0 if bit else self.zeros + 1
            return bit
        return self._next_bit()

    def _next_bit(self):
        while self.parts:
            for bit in self.parts[0]:
                return bit
            self.parts.pop(0)
        if self.finished:
            return END_OF_DATA
        if self.hdlc:
            self.parts.append(iter(FLAG))
            return self._next_bit()
        return 0

    def add_frame(self, frame: bytes) -> None:
        self.parts.append(frame_bits(frame))

    def add_data(self, data: bytes) -> None:
        self.pending = max(self.pending, 0) + 8 * len(data)
        self.parts.append(data_bits(data))

    def finish(self) -> None:
        if self.hdlc and not self.finished:
            self.parts.append(iter(FLAG))
        self.finished = True

    def samples(self, n: int) -> np.ndarray:
        buf = np.zeros(n, np.int16)
        got = self._tx(self.state, buf.ctypes.data, n)
        if got < n:
            self.over = True
        return buf

    def close(self) -> None:
        if self.state:
            self._free(self.state)
            self.state = None


class Speaker:
    """What the far end sends, as samples: a tone, a carrier or silence."""

    def __init__(self) -> None:
        self.resample = Resampler(LINE_RATE // 800, DSP_RATE // 800)
        self.carrier: Carrier | None = None
        self.queue: list[Carrier] = []  # they wait for the one before them
        self._gap = 0
        self.tone = ""
        self._phase = 0
        self._spare = np.zeros(0, np.int16)

    def set_tone(self, name: str) -> None:
        if name != self.tone:
            self.tone, self._phase = name, 0

    def start(self, mod: str, hdlc: bool, short: bool = False, lead: int = 0) -> Carrier:
        c = Carrier(mod, hdlc, short, lead)
        if self.carrier is None:
            self.carrier, self._gap = c, GAP
        else:
            self.queue.append(c)
        return c

    def stop(self) -> None:
        for c in filter(None, (self.carrier, *self.queue)):
            c.close()
        self.carrier, self.queue = None, []

    def _tone(self, n: int) -> np.ndarray:
        t = (np.arange(n) + self._phase) / DSP_RATE
        self._phase += n
        x = sum(np.sin(2 * np.pi * f * t) for f in TONES[self.tone]) * 4000 / len(TONES[self.tone]) * 1.4
        if self.tone in CADENCE:
            on, off = CADENCE[self.tone]
            x = np.where(t % (on + off) < on, x, 0)
        return x

    def _block(self, n: int) -> np.ndarray:
        if self._gap > 0:
            self._gap -= n
            return np.zeros(n)
        if self.carrier is not None:
            x = self.carrier.samples(n)
            if self.carrier.over:
                self.carrier.close()
                self.carrier = self.queue.pop(0) if self.queue else None
                self._gap = GAP if self.carrier else 0
            return x
        return self._tone(n) if self.tone else np.zeros(n)

    def read(self, n: int) -> np.ndarray:
        """The next `n` samples of the line."""
        out = [self._spare]
        have = len(self._spare)
        while have < n:
            x = self.resample(self._block(80))
            out.append(x)
            have += len(x)
        x = np.concatenate(out)
        self._spare = x[n:]
        return x[:n].astype(np.int16)


class Listener:
    """What the machine sends. `heard` collects (what, value):

    ("on", mod) a carrier, ("frame", bytes), ("data", bytes), ("off", mod), ("digit", str).
    V.21 is always listened for; `expect` names the fast modem that may come next, as its
    DCS said.
    """

    def __init__(self) -> None:
        s = lib()
        self.resample = Resampler(DSP_RATE // 800, LINE_RATE // 800)
        self.heard: list[tuple[str, object]] = []
        self.on = ""  # the carrier that is on the line
        self._keep: list = []
        self._frame_cb = FRAME(self._frame)
        self._v21_cb = PUT_BIT(self._v21_bit)
        self._fast_cb = PUT_BIT(self._fast_bit)
        self.hdlc = s.hdlc_rx_init(None, 0, 0, 5, self._frame_cb, None)
        self.v21 = s.fsk_rx_init(None, v21_spec(), SYNC, self._v21_cb, None)
        self.dtmf = s.dtmf_rx_init(None, None, None)
        self.digits = True
        self.fast = None
        self.fast_mod = ""
        self._acc, self._nacc, self._data = 0, 0, bytearray()

    def _frame(self, _, pkt, length, ok):
        if length < 0:
            if length == FRAMING_OK and not self.on:
                self.on = V21
                self.heard.append(("on", V21))
            return
        if ok and length:
            if not self.on:
                self.on = V21
                self.heard.append(("on", V21))
            self.heard.append(("frame", bytes(pkt[:length])))

    def _v21_bit(self, _, bit):
        lib().hdlc_rx_put_bit(self.hdlc, bit)
        if bit == CARRIER_DOWN and self.on == V21:
            self.on = ""
            self.heard.append(("off", V21))

    def _fast_bit(self, _, bit):
        if bit >= 0:
            if self.on == V21:
                return
            self._acc |= bit << self._nacc
            self._nacc += 1
            if self._nacc == 8:
                self._data.append(self._acc)
                self._acc = self._nacc = 0
        elif bit == TRAINED:
            self._acc = self._nacc = 0
            self._data.clear()
            self.on = self.fast_mod
            self.heard.append(("on", self.fast_mod))
        elif bit == CARRIER_DOWN and self.on == self.fast_mod and self.on:
            self._flush()
            self.on = ""
            self.heard.append(("off", self.fast_mod))

    def _flush(self) -> None:
        if self._data:
            self.heard.append(("data", bytes(self._data)))
            self._data.clear()

    def expect(self, mod: str, short: bool = False) -> None:
        """Listen for this fast modem from now on ("" for none)."""
        s = lib()
        if self.fast and mod != self.fast_mod:
            self._fast_free(self.fast)
            self.fast = None
        self.fast_mod = mod
        if not mod:
            return
        kind = mod.split("-")[0].replace("v27", "v27ter")
        if self.fast is None:
            self.fast = getattr(s, f"{kind}_rx_init")(None, rate_of(mod), self._fast_cb, None)
            self._fast_rx, self._fast_free = getattr(s, f"{kind}_rx"), getattr(s, f"{kind}_rx_free")
        else:
            getattr(s, f"{kind}_rx_restart")(self.fast, rate_of(mod), int(short))

    def write(self, samples) -> list[tuple[str, object]]:
        """Hear these samples; what they said."""
        x = self.resample(samples)
        s = lib()
        for k in range(0, len(x), 160):
            part = np.ascontiguousarray(x[k : k + 160])
            args = part.ctypes.data, len(part)
            if self.fast and self.on != V21:
                self._fast_rx(self.fast, *args)
            if not self.on or self.on == V21:
                s.fsk_rx(self.v21, *args)
            if self.digits:
                s.dtmf_rx(self.dtmf, *args)
                buf = C.create_string_buffer(33)
                if s.dtmf_rx_get(self.dtmf, buf, 32):
                    self.heard.append(("digit", buf.value.decode()))
        self._flush()
        heard, self.heard = self.heard, []
        return heard

    def close(self) -> None:
        s = lib()
        s.hdlc_rx_free(self.hdlc)
        s.fsk_rx_free(self.v21)
        s.dtmf_rx_free(self.dtmf)
        if self.fast:
            self._fast_free(self.fast)
