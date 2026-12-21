"""Registry `launchers`: stage-menu rows that start a program in the guest by typing.

A launcher is the desktop-OS sibling of `demoProgram`. The menu row presses a few
key chords that open the guest's own command box (Windows 95: Ctrl+Esc, then R for
Start > Run), types a command and presses ENTER. Nothing reaches the guest that a
visitor could not have typed. What the command does is the guest's business; on
win95 it is a shortcut in C:\\WINDOWS that performs an Office 97 easter egg's ritual
(streamhost/guest-agents/win9x/eggs.au3).

The registry names keys; the SPA gets set1 scancodes, so the name table lives here
and nowhere else.
"""

from __future__ import annotations

import json
from collections import OrderedDict
from typing import Any

from .validate_schema import fail
from .validate_typein import SPA_DEFAULT_PER_CHAR_MS, drain_ms

# PC set1 make codes, the vocabulary of StreamControlHandle.typeChord().
_ROWS = ("1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm")
_ROW_BASE = (0x02, 0x10, 0x1E, 0x2C)
KEY_SCANCODES: dict[str, int] = {
    "esc": 0x01,
    "tab": 0x0F,
    "enter": 0x1C,
    "ctrl": 0x1D,
    "shift": 0x2A,
    "alt": 0x38,
    "space": 0x39,
    **{f"f{n}": 0x3A + n for n in range(1, 11)},
    **{ch: base + i for row, base in zip(_ROWS, _ROW_BASE, strict=True) for i, ch in enumerate(row)},
}
LAUNCHER_KEYS = {"label", "keys", "command", "hint", "keyDelayMs", "perCharMs"}
LABEL_MAX = 40
HINT_MAX = 120
COMMAND_MAX = 60


def chord(spec: str) -> list[int] | None:
    """`ctrl+esc` -> [0x1D, 0x01]; None when a name is unknown or repeated."""
    names = spec.split("+")
    if not all(name in KEY_SCANCODES for name in names) or len(set(names)) != len(names):
        return None
    return [KEY_SCANCODES[name] for name in names]


def _bad(entry: Any) -> str | None:
    if not isinstance(entry, dict):
        return "must be an object"
    extra = sorted(set(entry) - LAUNCHER_KEYS)
    if extra:
        return f"unknown key(s) {extra}"
    label, command, hint = entry.get("label"), entry.get("command"), entry.get("hint", "")
    if not isinstance(label, str) or not label.strip() or len(label) > LABEL_MAX:
        return f"label must be 1-{LABEL_MAX} characters"
    if not isinstance(command, str) or not command or len(command) > COMMAND_MAX:
        return f"command must be 1-{COMMAND_MAX} characters"
    if any(not " " <= ch <= "~" for ch in command) or command != command.strip():
        return "command must be printable ASCII without leading or trailing spaces (the typist adds ENTER)"
    if not isinstance(hint, str) or len(hint) > HINT_MAX:
        return f"hint must be at most {HINT_MAX} characters"
    keys = entry.get("keys")
    if not isinstance(keys, list) or not keys or any(not isinstance(k, str) or chord(k) is None for k in keys):
        return (
            "keys must be a non-empty list of chords such as 'ctrl+esc' or 'r' (names: "
            + " ".join(sorted(KEY_SCANCODES))
            + ")"
        )
    for field, low, high in (("keyDelayMs", 100, 10000), ("perCharMs", 1, 2000)):
        value = entry.get(field)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or not low <= value <= high):
            return f"{field} must be an integer {low}-{high}"
    return None


def validate_launchers(rows: list[dict[str, Any]], errors: list[str]) -> None:
    for row in rows:
        launchers = row.get("launchers")
        if launchers is None:
            continue
        if (row.get("stream") or {}).get("transport") != "streamhost":
            fail(errors, row, "launchers needs a station that streams (stream.transport=streamhost)")
        if not isinstance(launchers, list) or not launchers:
            fail(errors, row, "launchers must be a non-empty list")
            continue
        drain = drain_ms(row)
        for index, entry in enumerate(launchers):
            problem = _bad(entry)
            if problem:
                fail(errors, row, f"launchers[{index}] {problem}")
                continue
            budget = entry.get("perCharMs", SPA_DEFAULT_PER_CHAR_MS)
            if drain and budget < drain:
                fail(
                    errors,
                    row,
                    f"launchers[{index}].perCharMs={budget} is below the tile's typed drain rate ({drain} ms/char)",
                )
        labels = [entry.get("label") for entry in launchers if isinstance(entry, dict)]
        if len(set(labels)) != len(labels):
            fail(errors, row, "launchers labels must be unique: each is a menu row")


def render_launchers(rows: list[dict[str, Any]]) -> str:
    """The TypeScript block appended to spa/src/data/demoPrograms.ts."""
    table: OrderedDict[str, list[dict[str, Any]]] = OrderedDict()
    for row in sorted(rows, key=lambda r: r["id"]):
        if "launchers" not in row:
            continue
        table[row["id"]] = [
            {
                "label": entry["label"],
                **({"hint": entry["hint"]} if entry.get("hint") else {}),
                "chords": [chord(spec) for spec in entry["keys"]],
                "command": entry["command"],
                **{k: entry[k] for k in ("keyDelayMs", "perCharMs") if k in entry},
            }
            for entry in row["launchers"]
        ]
    encoded = json.dumps(table, indent=2, ensure_ascii=False)
    return (
        f"\nconst LAUNCHERS = {encoded} as const satisfies Record<string, readonly Launcher[]>;\n\n"
        "/** Stage-menu rows that start a program in the guest by typing; [] = none. */\n"
        "export function launchersFor(osId: string): readonly Launcher[] {\n"
        "  return LAUNCHERS[osId as keyof typeof LAUNCHERS] ?? [];\n"
        "}\n"
    )
