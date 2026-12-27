"""What /mfp/<station>/... lets through (mfp_route.py): the endpoints by name, and
for each POST the check of its body, which returns the clean dict that goes on to the
unit or raises ValueError.
"""

from __future__ import annotations

import re

# Keys of the front end (frontend.py DOORS / KEYS / JAM_*) — mirrored, not imported.
KEYS = ("back", "home", "help", "key2", "key4")
DOORS = ("front", "rear", "lower-right", "upper-left")
JAM_LOCS = (
    "input1",
    "input2",
    "input3",
    "registr2drum",
    "drum2fuser",
    "fuser2output",
    "paperoutput1",
    "duplexreverse",
    "duplexfeed",
    "duplexpickup",
)
JAM_KINDS = {
    "pickup": ("before-pick",),
    "registration": ("mid-transport",),
    "fuser": ("mid-transport", "after-fuser"),
    "output": ("mid-transport", "after-fuser"),
    "duplex": ("mid-transport", "after-fuser"),
    "door": ("before-pick", "mid-transport", "after-fuser"),
}
SUPPLY_PROFILES = ("ready-a4", "toner-low")
FEEDER_MAX = 50
# The scanner's library (frontend originals.py; NOTES station-5 §B): fixed, no uploads.
ORIGINALS = ("chart", "letter", "table", "drawing", "photo", "target")
ORIGINAL_PNG = re.compile(r"({})\.png\Z".format("|".join(ORIGINALS)))
WRITTEN_PNG = re.compile(r"sheet-[0-9]{1,12}-(?:p[0-9]{6,8}|paper)\.png\Z")
_PRINTED = re.compile(r"p[0-9]{6,8}-cmyk\.png\Z")
PENS = ("ball", "marker")
MARKS_MAX = 2000  # strokes on a side
POINTS_MAX = 16000  # and their points together
INK_FULL = 10000  # x and y of a page's far corner
SCAN_SOURCES = ("glass", "feeder")
SCAN_COLORS = ("color", "grey")
SCAN_RES = (75, 200, 300)


# ---- body validators: each returns the clean dict or raises ValueError --------
def _int(v, lo, hi, name):
    if type(v) is not int or not lo <= v <= hi:  # bool is an int subclass: refuse it
        raise ValueError(f"{name} must be an integer {lo}..{hi}")
    return v


def _bool(v, name):
    if type(v) is not bool:
        raise ValueError(f"{name} must be true or false")
    return v


def _enum(v, options, name):
    if not isinstance(v, str) or v not in options:
        raise ValueError(f"{name} must be one of {', '.join(options)}")
    return v


def _only(body, allowed, required=()):
    if not isinstance(body, dict):
        raise ValueError("body must be a JSON object")
    extra = sorted(set(body) - set(allowed))
    if extra:
        raise ValueError(f"unknown key {extra[0]!r}")
    for k in required:
        if k not in body:
            raise ValueError(f"missing {k!r}")
    return body


def _touch(b):
    _only(b, ("x", "y", "x2", "y2"), ("x", "y"))
    if ("x2" in b) != ("y2" in b):
        raise ValueError("x2 and y2 go together")
    out = {"x": _int(b["x"], 0, 479, "x"), "y": _int(b["y"], 0, 271, "y")}
    if "x2" in b:
        out["x2"], out["y2"] = _int(b["x2"], 0, 479, "x2"), _int(b["y2"], 0, 271, "y2")
    return out


def _phone(b):
    _only(b, ("cord", "hangup", "ring", "cng"))
    out = {}
    for k in ("cord", "hangup", "cng"):
        if k in b:
            out[k] = _bool(b[k], k)
    if "ring" in b:
        out["ring"] = _int(b["ring"], 0, 20, "ring")
    if not out:
        raise ValueError("nothing to do")
    return out


def _jam(b):
    _only(b, ("kind", "page", "point"))
    kind = _enum(b.get("kind", "output"), tuple(JAM_KINDS), "kind")
    out = {"kind": kind, "page": _int(b.get("page", 1), 1, 99, "page")}
    if "point" in b:
        out["point"] = _enum(b["point"], JAM_KINDS[kind], "point")
    return out


def _snmp(b):
    _only(b, ("s",), ("s",))
    s = b["s"]
    if type(s) not in (int, float) or not 0 <= s <= 120:
        raise ValueError("s must be a number of seconds 0..120")
    return {"s": s}


def _original(v, name):
    return _enum(v, ORIGINALS, name)


def _glass(b):
    _only(b, ("original",), ("original",))
    return {"original": None if b["original"] is None else _original(b["original"], "original")}


def _feeder(b):
    """{"sheets": N} (N sheets of the default image; 0 takes the document out) or
    {"documents": [NAME | {"front": NAME, "back": NAME}, ...]} (1..50, first fed first)."""
    _only(b, ("sheets", "documents"))
    if "documents" not in b:
        return {"sheets": _int(b.get("sheets", 1), 0, FEEDER_MAX, "sheets")}
    if "sheets" in b:
        raise ValueError("sheets or documents, not both")
    docs = b["documents"]
    if not isinstance(docs, list) or not 1 <= len(docs) <= FEEDER_MAX:
        raise ValueError(f"documents must be a list of 1..{FEEDER_MAX}")
    out = []
    for d in docs:
        if isinstance(d, dict):
            _only(d, ("front", "back"), ("front",))
            sheet = {"front": _original(d["front"], "front")}
            if d.get("back") is not None:
                sheet["back"] = _original(d["back"], "back")
            out.append(sheet)
        else:
            out.append(_original(d, "document"))
    return {"documents": out}


def _side(b, name):
    _only(b, ("page", "marks"), ("page",))
    if not isinstance(b["page"], str) or not _PRINTED.match(b["page"]):
        raise ValueError(f"{name}: not a printed page")
    marks = b.get("marks", [])
    if not isinstance(marks, list) or len(marks) > MARKS_MAX:
        raise ValueError(f"{name}: marks must be a list of at most {MARKS_MAX}")
    out, points = [], 0
    for m in marks:
        _only(m, ("pen", "at"), ("pen", "at"))
        at = m["at"]
        if not isinstance(at, list) or not at or len(at) % 2:
            raise ValueError("at must be pairs of numbers")
        points += len(at) // 2
        if points > POINTS_MAX:
            raise ValueError(f"{name}: too much writing")
        out.append({"pen": _enum(m["pen"], PENS, "pen"), "at": [_int(v, 0, INK_FULL, "at") for v in at]})
    return {"page": b["page"], "marks": out}


def _lay(b):
    """{"on": "glass"|"feeder", "front": {"page", "marks"}, "back": the same}: a printed sheet, written on."""
    _only(b, ("on", "front", "back"), ("on", "front"))
    out = {"on": _enum(b["on"], ("glass", "feeder"), "on"), "front": _side(b["front"], "front")}
    if b.get("back") is not None:
        if out["on"] == "glass":
            raise ValueError("only one side lies on the glass")
        out["back"] = _side(b["back"], "back")
    return out


def _scan(b):
    """{"dest": "copy"} (a copy at the panel) or a scan to the browser:
    {"dest": "browser", "source", "color", "res", "duplex"} (defaults: glass, color, 75, false: the front end's)."""
    _only(b, ("dest", "source", "color", "res", "duplex"), ("dest",))
    dest = _enum(b["dest"], ("browser", "copy"), "dest")
    if dest == "copy":
        _only(b, ("dest",))
        return {"dest": "copy"}
    out = {
        "dest": "browser",
        "source": _enum(b.get("source", "glass"), SCAN_SOURCES, "source"),
        "color": _enum(b.get("color", "color"), SCAN_COLORS, "color"),
        "res": b.get("res", 75),
        "duplex": _bool(b.get("duplex", False), "duplex"),
    }
    if type(out["res"]) is not int or out["res"] not in SCAN_RES:
        raise ValueError("res must be one of 75, 200, 300")
    if out["duplex"] and out["source"] != "feeder":
        raise ValueError("duplex needs source feeder")
    return out


# name -> (class, validator)
GET_ALLOWED = {
    "api/state": "json",
    "api/pages": "json",
    "api/line": "json",
    "api/screen.png": "png",
    "api/originals": "json",
    "api/scans": "json",
    "api/jobs": "jobs",
}
POST_ALLOWED = {
    "api/touch": ("touch", _touch),
    "api/key": ("touch", lambda b: {"key": _enum(_only(b, ("key",), ("key",))["key"], KEYS, "key")}),
    "api/door": (
        "hw",
        lambda b: {
            "name": _enum(_only(b, ("name", "open"), ("name", "open"))["name"], DOORS, "name"),
            "open": _bool(b["open"], "open"),
        },
    ),
    "api/tray": (
        "hw",
        lambda b: {
            "tray": _int(_only(b, ("tray", "out"), ("out",)).get("tray", 2), 2, 2, "tray"),
            "out": _bool(b["out"], "out"),
        },
    ),
    "api/paper": (
        "hw",
        lambda b: {
            "tray": _int(_only(b, ("tray", "level"), ("tray", "level"))["tray"], 1, 2, "tray"),
            "level": _int(b["level"], 0, 100, "level"),
        },
    ),
    "api/remove": (
        "hw",
        lambda b: {"what": _enum(_only(b, ("what",)).get("what", "all"), ("all",) + JAM_LOCS, "what")},
    ),
    "api/phone": ("hw", _phone),
    "api/take": ("hw", lambda b: _only(b, ()) and {}),
    "api/feeder": ("hw", _feeder),
    "api/glass": ("hw", _glass),
    "api/lay": ("hw", _lay),
    "api/power": ("hw", lambda b: {"on": _bool(_only(b, ("on",), ("on",))["on"], "on")}),
    "api/jam": ("hw", _jam),
    "api/supplies": (
        "hw",
        lambda b: {"profile": _enum(_only(b, ("profile",), ("profile",))["profile"], SUPPLY_PROFILES, "profile")},
    ),
    "api/snmp": ("hw", _snmp),
    "api/scan": ("scan", _scan),
    # Raw bytes, handled separately. A sheet that this printer did not print, such as another machine's printout,
    # is its picture: a zlib stream of the rows of an A4 page, which the front end checks by its length.
    "api/paper/glass": ("hw", None),
    "api/paper/feeder": ("hw", None),
    "api/print": ("print", None),
}

# The bodies larger than a handful of small keys, in bytes.
JSON_CAPS = {
    "api/feeder": 4096,  # 50 documents with a back each
    "api/lay": 512 << 10,  # a sheet written full on both sides
}
