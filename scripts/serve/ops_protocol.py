"""The wire between the serving process and its operations service.

One request per connection on a UNIX socket: a JSON object on one line in each
direction. The table below is the whole vocabulary. A call names a method from
it and passes plain values of the listed kinds; there is no way to name a path,
a command or an attribute.
"""

from __future__ import annotations

import json

#: Longest request line. A deploy hint carries the raw push payload (2 MiB cap,
#: base64); everything else is a few hundred bytes.
MAX_LINE = 3 * 1024 * 1024
MAX_TEXT = 200

TEXT, NUMBER, FLAG, MAYBE = "text", "number", "flag", "number or null"

#: The broker's surface, as `walkin_plane`, `walkin/routes`, `auth/anon_plane`,
#: `auth/walkin` and `signal_route` use it. Name -> the kinds of its arguments.
BROKER = {
    "pools": (),
    "state": (),
    "live_sessions": (),
    "close_sessions": (TEXT,),
    "kill_all_clones": (),
    "refill": (),
    "set_drain": (FLAG,),
    "set_withdrawn": (TEXT, FLAG),
    "claim": (TEXT, TEXT, MAYBE),
    "release": (TEXT, TEXT),
    "reset": (TEXT, TEXT),
    "note_input": (TEXT,),
    "own_of": (TEXT,),
    "holds_of": (TEXT,),
    "session_end": (TEXT,),
    "session_end_for_clone": (TEXT,),
    "ended_signal_of": (TEXT,),
    "wall_message": (TEXT, TEXT),
    "signal_entries": (),
    "retime": (TEXT, TEXT, NUMBER),
    "reassign": (TEXT, TEXT, NUMBER),
    "freeze": (TEXT, NUMBER),
    "is_frozen": (TEXT,),
    "ticket_ttl_for": (TEXT, NUMBER),
    "next_expiry": (),
    "tick": (),
}
ACCESS = ("closed", "invited", "open")


class BadCall(Exception):
    """A request outside the vocabulary."""


def _is(kind: str, value) -> bool:
    if kind == TEXT:
        return isinstance(value, str) and len(value) <= MAX_TEXT and value.isprintable()
    if kind == FLAG:
        return isinstance(value, bool)
    if value is None:
        return kind == MAYBE
    return isinstance(value, (int, float)) and not isinstance(value, bool) and abs(value) < 1e12


def check(kinds: tuple, args) -> list:
    if not isinstance(args, list) or len(args) != len(kinds):
        raise BadCall("wrong number of arguments")
    if not all(_is(kind, value) for kind, value in zip(kinds, args, strict=True)):
        raise BadCall("an argument of the wrong kind")
    return args


def encode(doc: dict) -> bytes:
    return json.dumps(doc, separators=(",", ":"), allow_nan=False).encode("utf-8") + b"\n"
