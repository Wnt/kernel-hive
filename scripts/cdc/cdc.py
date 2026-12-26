#!/usr/bin/env python3
"""Programs and tapes for the museum's CDC 6600: python3 cdc.py <deadstart tape> <out directory>.

Nothing that translates a program came down to us with the Chippewa Operating System, so this
does it. Two small translators write the machine's own instructions:

  Peripheral  an assembler for a peripheral processor (12-bit words), jobs/*.pp
  Central     a compiler for the central processor (60-bit words) from a few constructs of
              Python's grammar, jobs/*.cp. As in FORTRAN a name that begins with I to N is an
              integer and any other a floating-point number. All names are global.

The rest puts the peripheral program in the library of the system tape, as the reference manual
of 1965 (60134400, appendix A) tells one to, and each job on a job tape of its own.
"""

import ast
import sys
from pathlib import Path

HERE = Path(__file__).parent
CODE = {c: i for i, c in enumerate(":ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+-*/()$= ,.")}
M60 = (1 << 60) - 1


def display(text, length=10):
    """Up to ten characters in display code, left in a word, zeros after them."""
    v = 0
    for i in range(length):
        v = v << 6 | (CODE[text[i]] if i < len(text) else 0)
    return v << (60 - 6 * length)


# --- the peripheral processor -------------------------------------------------------------
PP = [  # by operation code, eight a line
    "PSN", "LJM", "RJM", "UJN", "ZJN", "NJN", "PJN", "MJN",
    "SHN", "LMN", "LPN", "SCN", "LDN", "LCN", "ADN", "SBN",
    "LDC", "ADC", "LPC", "LMC", "-", "-", "EXN", "RPN",
    "LDD", "ADD", "SBD", "LMD", "STD", "RAD", "AOD", "SOD",
    "LDI", "ADI", "SBI", "LMI", "STI", "RAI", "AOI", "SOI",
    "LDM", "ADM", "SBM", "LMM", "STM", "RAM", "AOM", "SOM",
    "CRD", "CRM", "CWD", "CWM", "AJM", "IJM", "FJM", "EJM",
    "IAN", "IAM", "OAN", "OAM", "ACN", "DCN", "FAN", "FNC",
]  # fmt: skip
LONG = {
    "LJM",
    "RJM",
    "LDM",
    "ADM",
    "SBM",
    "LMM",
    "STM",
    "RAM",
    "AOM",
    "SOM",
    "CRM",
    "CWM",
    "AJM",
    "IJM",
    "FJM",
    "EJM",
    "IAM",
    "OAM",
    "FNC",
}


def peripheral(source, name):
    """12-bit words of a program that runs from 1000, behind the five of its header. Numbers are octal."""
    lines, names, at = [], {}, 0o1000
    for raw in source.splitlines():
        text = raw.split("*")[0].rstrip()
        if not text:
            continue
        label = "" if text[0] == " " else text.split()[0]
        rest = text[len(label) :].split()
        if rest and rest[0] == "EQU":
            names[label] = int(rest[1], 8)
            continue
        if label:
            names[label] = at
        if rest:
            lines.append((at, rest[0], rest[1].split(",") if len(rest) > 1 else []))
            at += 2 if rest[0] in LONG or rest[0] in ("LDC", "ADC", "LPC", "LMC") else 1

    def value(word):
        total = 0
        for part in word.replace("+", " ").split():
            total += names[part] if part in names else int(part, 8)
        return total

    out = []
    for here, op, args in lines:
        v = [value(a) for a in args] or [0]
        if op == "CON":  # a word as it is
            out.append(v[0])
            continue
        code = PP.index(op) << 6
        if op in ("LDC", "ADC", "LPC", "LMC"):
            out += [code | v[0] >> 12, v[0] & 0o7777]
        elif op in LONG:
            out += [code | (v[1] if len(v) > 1 else 0), v[0]]
        elif op in ("UJN", "ZJN", "NJN", "PJN", "MJN"):
            step = v[0] - here
            assert -31 <= step <= 31 and step, (name, oct(here), op, args)
            out.append(code | (step if step > 0 else 63 + step))
        else:
            assert 0 <= v[0] < 64, (name, op, args)
            out.append(code | v[0])
    out += [0] * (-len(out) % 5)
    head = display(name, 3) | (len(out) // 5 + 1)
    return [head >> s & 0o7777 for s in (48, 36, 24, 12, 0)] + out


# --- the central processor ----------------------------------------------------------------
class Central:
    """One program. Every statement leaves nothing in registers; an expression climbs X1 to X5."""

    def __init__(self, source, name, field):
        self.name, self.field = name, field
        self.words, self.parts, self.room = [], [], 60
        self.fix = []  # (word, shift, symbol, offset)
        self.at = {}  # symbol -> address
        self.arrays, self.data, self.scalars, self.count = {}, [], [], 0
        self.jump_out = []
        self.words = [0, 0]  # the loader's two words, then no parameters
        self.gen("NO")
        self.align()
        body = ast.parse(source).body
        subs = [s for s in body if isinstance(s, ast.FunctionDef)]
        self.subs = {s.name for s in subs}
        self.block([s for s in body if not isinstance(s, ast.FunctionDef)])
        self.request("END")
        self.label("END.")
        self.branch(0o0400, "END.")
        for s in subs:
            self.align()
            self.at["F." + s.name] = len(self.words)
            self.words.append(0)
            self.jump_out.append("R." + s.name)
            self.block(s.body)
            self.label("R." + s.name)
            self.branch(0o0400, "F." + s.name)
            self.jump_out.pop()
        self.align()
        for sym, values in self.data:
            self.at[sym] = len(self.words)
            self.words += values
        for sym in self.scalars:
            self.at[sym] = len(self.words)
            self.words.append(0)
        length = len(self.words)
        for sym, size in self.arrays.items():
            self.at[sym] = length
            length += size
        assert length <= field, f"{name}: {length:o} words of {field:o}"
        for word, shift, sym, off in self.fix:
            self.words[word] |= (self.at[sym] + off & 0o777777) << shift
        self.words[0] = display(name, 7) | field
        self.words[1] = len(self.words) << 42 | len(self.words) << 24
        self.length = length

    # instructions into words
    def align(self):
        while self.room not in (0, 60):
            self.put(0o46000, 15)
        self.room = 60

    def put(self, value, bits):
        if self.room == 60:
            self.words.append(0)
        elif self.room < bits:
            self.align()
            self.words.append(0)
        self.room -= bits
        self.words[-1] |= value << self.room
        if self.room == 0:
            self.room = 60

    def gen(self, op, *r):
        """Short instructions by the names of the manual, with register numbers."""
        table = {
            "NO": 0o460, "BX": 0o10, "AND": 0o11, "OR": 0o12, "XOR": 0o13, "NOT": 0o14, "LX": 0o20,
            "AX": 0o21, "NX": 0o24, "UX": 0o26, "PX": 0o27, "FA": 0o30, "FS": 0o31, "IA": 0o36,
            "IS": 0o37, "FM": 0o40, "DM": 0o42, "MX": 0o43, "FD": 0o44,
        }  # fmt: skip
        if op == "NO":
            return self.put(0o46000, 15)
        i, j, k = (*r, 0, 0)[:3]
        if op in ("LX", "AX", "MX"):  # the count takes the place of j and k
            j, k = j >> 3, j & 7
        elif op == "BX":
            k = j
        elif op in ("NX", "UX", "PX"):  # B0 is j
            j, k = 0, j
        elif op == "NOT":
            j, k = j, j
        return self.put(table[op] << 9 | i << 6 | j << 3 | k, 15)

    def long(self, op9, sym, off=0):
        self.put(op9 << 21, 30)
        self.fix.append((len(self.words) - 1, 0 if self.room == 60 else self.room, sym, off))

    def branch(self, op12, sym):
        self.put(op12 << 18, 30)
        self.fix.append((len(self.words) - 1, 0 if self.room == 60 else self.room, sym, 0))
        self.align()

    def label(self, sym):
        self.align()
        self.at[sym] = len(self.words)

    def new(self):
        self.count += 1
        return f"L.{self.count}"

    # names
    def var(self, n):
        if n not in self.scalars:
            self.scalars.append(n)
        return n

    def const(self, value):
        value &= M60
        for sym, values in self.data:
            if sym[0] == "K" and values == [value]:
                return sym
        self.data.append((f"K.{len(self.data)}", [value]))
        return self.data[-1][0]

    @staticmethod
    def real(v):
        """A normalized floating-point word: 11 bits of biased exponent, 48 of an integer."""
        if v == 0:
            return 0
        a, e = abs(v), 0
        while a >= 1 << 48:
            a, e = a / 2, e + 1
        while a < 1 << 47:
            a, e = a * 2, e - 1
        e = e + 0o2000 if e >= 0 else e + 0o1777
        w = e << 48 | int(a)
        return w if v > 0 else w ^ M60

    # expressions
    def kind(self, e):
        if isinstance(e, ast.Constant):
            return "i" if isinstance(e.value, int | str) else "f"
        if isinstance(e, ast.UnaryOp):
            return self.kind(e.operand)
        if isinstance(e, ast.BinOp):
            return (
                "i" if self.kind(e.left) == "i" and self.kind(e.right) == "i" and not isinstance(e.op, ast.Div) else "f"
            )
        if isinstance(e, ast.Call):
            return {"FLOAT": "f", "SQRT": "f"}.get(e.func.id, "i")
        n = e.value.id if isinstance(e, ast.Subscript) else e.id
        return "i" if n[0] in "IJKLMN" else "f"

    def fold(self, e):
        """A number that is known now, or None."""
        try:
            v = eval(compile(ast.Expression(e), "", "eval"), {"__builtins__": {}}, {})
        except NameError:
            return None
        return v if isinstance(v, int | float) else None

    def ex(self, e, d=1, want=None):
        """The value of an expression in Xd."""
        assert d <= 5, f"{self.name}: too deep at line {e.lineno}"
        v = self.fold(e) if not isinstance(e, ast.Constant) else e.value
        if isinstance(v, str):
            return self.put_const(display(v), d)
        if v is not None:
            if want == "f" or isinstance(v, float):
                return self.put_const(self.real(float(v)), d)
            if abs(v) < 1 << 17:
                return self.put((0o71 << 24 | d << 21) | (v if v >= 0 else v - 1 & 0o777777), 30)
            return self.put_const(v if v >= 0 else (-v) ^ M60, d)
        if isinstance(e, ast.Name):
            self.long(0o510 | d, self.var(e.id))
        elif isinstance(e, ast.Subscript):
            i = self.fold(e.slice)
            if i is not None:
                self.long(0o510 | d, e.value.id, i)
            else:
                self.ex(e.slice, d)
                self.array(0o52, d, d, e.value.id)
        elif isinstance(e, ast.UnaryOp):
            self.ex(e.operand, d, want)
            self.gen("NOT", d, d)
        elif isinstance(e, ast.Call):
            self.call(e, d)
        else:
            self.binary(e, d)
        if want == "f" and self.kind(e) == "i":
            self.gen("PX", d, d)
            self.gen("NX", d, d)
        return None

    def put_const(self, v, d):
        self.long(0o510 | d, self.const(v))

    def array(self, op, i, j, sym):
        """SAi Xj+array."""
        self.put((op << 6 | i << 3 | j) << 18, 30)
        self.fix.append((len(self.words) - 1, 0 if self.room == 60 else self.room, sym, 0))

    def binary(self, e, d):
        op, two = type(e.op), d + 1
        if op in (ast.LShift, ast.RShift):
            self.ex(e.left, d)
            return self.gen("LX" if op is ast.LShift else "AX", d, self.fold(e.right))
        kind = self.kind(e)
        self.ex(e.left, d, kind)
        self.ex(e.right, two, kind)
        if op in (ast.BitAnd, ast.BitOr, ast.BitXor):
            return self.gen({ast.BitAnd: "AND", ast.BitOr: "OR", ast.BitXor: "XOR"}[op], d, d, two)
        if kind == "i":
            if op is ast.Mult:
                self.gen("PX", d, d)
                self.gen("PX", two, two)
                self.gen("DM", d, d, two)
                return self.gen("UX", d, d)
            return self.gen({ast.Add: "IA", ast.Sub: "IS"}[op], d, d, two)
        self.gen({ast.Add: "FA", ast.Sub: "FS", ast.Mult: "FM", ast.Div: "FD"}[op], d, d, two)
        return self.gen("NX", d, d)

    def call(self, e, d):
        f = e.func.id
        if f == "FLOAT":
            self.ex(e.args[0], d)
            self.gen("PX", d, d)
            self.gen("NX", d, d)
        elif f == "INT":  # towards zero: unpack, then shift by the exponent
            self.ex(e.args[0], d, "f")
            self.put(0o26 << 9 | d << 6 | 7 << 3 | d, 15)  # UXd B7,Xd
            self.put(0o22 << 9 | d << 6 | 7 << 3 | d, 15)  # LXd B7,Xd
        elif f == "ADDR":
            self.long(0o710 | d, e.args[0].id)
        elif f == "LEN":
            self.ex(ast.Constant(len(dict(self.data)[e.args[0].id])), d)
        else:
            raise SyntaxError(f"{self.name}: {f} at line {e.lineno}")

    # statements
    def store(self, target, d=1):
        self.gen("BX", 6, d)
        if isinstance(target, ast.Name):
            return self.long(0o516, self.var(target.id))
        i = self.fold(target.slice)
        if i is not None:
            return self.long(0o516, target.value.id, i)
        self.ex(target.slice, d + 1)
        return self.array(0o52, 6, d + 1, target.value.id)

    def test(self, e, sym):
        """Go to a label unless the condition holds."""
        if isinstance(e, ast.BoolOp):
            if isinstance(e.op, ast.And):
                for v in e.values:
                    self.test(v, sym)
                return
            yes = self.new()
            for v in e.values[:-1]:
                no = self.new()
                self.test(v, no)
                self.branch(0o0400, yes)
                self.label(no)
            self.test(e.values[-1], sym)
            self.label(yes)
            return
        assert isinstance(e, ast.Compare), e.lineno
        a, b, op = e.left, e.comparators[0], type(e.ops[0])
        if op in (ast.Gt, ast.LtE):  # a > b is b < a
            a, b, op = b, a, {ast.Gt: ast.Lt, ast.LtE: ast.GtE}[op]
        kind = "f" if "f" in (self.kind(a), self.kind(b)) else "i"
        self.ex(a, 1, kind)
        if self.fold(b) != 0:
            self.ex(b, 2, kind)
            self.gen("FS" if kind == "f" else "IS", 1, 1, 2)
            if kind == "f":
                self.gen("NX", 1, 1)
        self.branch({ast.Lt: 0o0321, ast.GtE: 0o0331, ast.Eq: 0o0311, ast.NotEq: 0o0301}[op], sym)

    def request(self, name, arg=None):
        """A word for the monitor in RA+1, once the last one has been taken."""
        wait = self.new()
        self.label(wait)
        self.put(0o5110000001 | 0, 30)
        self.branch(0o0311, wait)
        self.put_const(display(name, 3), 2)
        if arg is not None:
            self.long(0o713, arg)
            self.gen("IA", 6, 2, 3)
        else:
            self.gen("BX", 6, 2)
        self.put(0o5160000001, 30)
        if name == "RCL":
            wait = self.new()
            self.label(wait)
            self.put(0o5110000001, 30)
            self.branch(0o0311, wait)

    def block(self, body):
        for s in body:
            self.statement(s)

    def statement(self, s):
        if isinstance(s, ast.Assign):
            t, v = s.targets[0], s.value
            if isinstance(v, ast.Call) and v.func.id == "ARRAY":
                self.arrays[t.id] = self.fold(v.args[0])
            elif isinstance(v, ast.Call) and v.func.id == "WORDS":
                self.data.append((t.id, [self.datum(t.id, x) for x in v.args]))
            elif isinstance(v, ast.Call) and v.func.id == "TEXT":
                self.data.append((t.id, picture(v)))
            elif isinstance(v, ast.Call) and v.func.id == "CARDS":
                self.data.append((t.id, cards(ast.literal_eval(a) for a in v.args)))
            else:
                self.ex(v, 1, "f" if self.kind(t) == "f" else None)
                if self.kind(t) == "i":
                    assert self.kind(v) == "i", f"{self.name}: INT() is missing at line {s.lineno}"
                self.store(t)
        elif isinstance(s, ast.If):
            other, end = self.new(), self.new()
            self.test(s.test, other)
            self.block(s.body)
            if s.orelse:
                self.branch(0o0400, end)
            self.label(other)
            if s.orelse:
                self.block(s.orelse)
                self.label(end)
        elif isinstance(s, ast.While):
            top, end = self.new(), self.new()
            self.label(top)
            self.loops = [*getattr(self, "loops", []), end]
            if not isinstance(s.test, ast.Constant):
                self.test(s.test, end)
            self.block(s.body)
            self.branch(0o0400, top)
            self.label(end)
            self.loops.pop()
        elif isinstance(s, ast.For):  # FOR I IN RANGE(A, B)
            a, b = s.iter.args if len(s.iter.args) == 2 else (ast.Constant(0), s.iter.args[0])
            now = ast.Name(s.target.id, ast.Load())
            step = ast.BinOp(now, ast.Add(), ast.Constant(1))
            loop = ast.While(ast.Compare(now, [ast.Lt()], [b]), [*s.body, ast.Assign([s.target], step)], [])
            for new in (ast.Assign([s.target], a), loop):
                self.statement(ast.fix_missing_locations(ast.copy_location(new, s)))
        elif isinstance(s, ast.Break):
            self.branch(0o0400, self.loops[-1])
        elif isinstance(s, ast.Return):
            self.branch(0o0400, self.jump_out[-1])
        elif isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
            f, args = s.value.func.id, s.value.args
            if f == "REQUEST":
                self.request(args[0].value, args[1].id if len(args) > 1 else None)
            else:
                assert f in self.subs, f"{self.name}: no {f}, line {s.lineno}"
                self.align()
                self.branch(0o0100, "F." + f)
        elif not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)):
            raise SyntaxError(f"{self.name}: line {s.lineno}")

    def datum(self, sym, x):
        v = self.fold(x) if not isinstance(x, ast.Constant) else x.value
        if isinstance(v, str):
            return display(v)
        return self.real(float(v)) if sym[0] not in "IJKLMN" else (v if v >= 0 else (-v) ^ M60)


def picture(call):
    """TEXT((x, y, "words"), ...): places and characters as the console's channel wants them."""
    out = []
    for a in call.args:
        x, y, words = ast.literal_eval(a)
        out += [0o6000 | x, 0o7000 | y]
        words += " " * (len(words) % 2)
        out += [CODE[words[i]] << 6 | CODE[words[i + 1]] for i in range(0, len(words), 2)]
        out += [0o6000 | x] * (-len(out) % 5)
    return [sum(w << 48 - 12 * k for k, w in enumerate(out[i : i + 5])) for i in range(0, len(out), 5)]


# --- tapes --------------------------------------------------------------------------------
def block(bytes12):
    """One block of a tape image: two 12-bit words in three bytes, the length before and after."""
    if len(bytes12) % 2:
        bytes12 = [*bytes12, 0]
    raw = b"".join((a << 12 | b).to_bytes(3, "big") for a, b in zip(bytes12[::2], bytes12[1::2], strict=True))
    size = len(raw).to_bytes(4, "little")
    return size + raw + size


def record(words):
    """A logical record: blocks of 512 words, and one that is shorter to end it."""
    flat = [w >> s & 0o7777 for w in words for s in (48, 36, 24, 12, 0)]
    cut = [flat[i : i + 2560] for i in range(0, len(flat), 2560)]
    if not cut or len(cut[-1]) == 2560:
        cut.append([0, 0, 0, 0])
    return b"".join(block(c) for c in cut)


def cards(lines):
    """Coded cards: ten characters a word, the last word of a card with twelve zero bits at its end."""
    out = []
    for line in lines:
        padded = line + "\0" * (10 - len(line) % 10 if len(line) % 10 <= 8 else 11)
        for i in range(0, len(padded), 10):
            out.append(sum((CODE[c] if c != "\0" else 0) << 54 - 6 * k for k, c in enumerate(padded[i : i + 10])))
    return out


MARK = bytes(4)


def main(deadstart, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tape = Path(deadstart).read_bytes()
    at = 0
    while size := int.from_bytes(tape[at : at + 4], "little"):
        at += size + 8
    library = b""
    for f in sorted((HERE / "jobs").glob("*.pp")):
        name = f.stem.upper()
        words = peripheral(f.read_text(), name)
        print(f"{name}: {len(words)} words for a peripheral processor")
        library += record(
            [sum(w << 48 - 12 * k for k, w in enumerate(words[i : i + 5])) for i in range(0, len(words), 5)]
        )
    (out / "ds.tap").write_bytes(tape[:at] + library + tape[at:])
    for f in sorted((HERE / "jobs").glob("*.cp")):
        source = f.read_text()
        name = f.stem.upper()
        job = [line[2:].strip() for line in source.splitlines() if line.startswith("#$")]
        program = Central(source, name, int(job.pop(0), 8))
        print(f"{name}: {len(program.words)} words of program, {program.length} in all")
        (out / f"{f.stem}.tap").write_bytes(record(cards(job)) + record(program.words) + MARK + MARK)


if __name__ == "__main__":
    main(*sys.argv[1:])
