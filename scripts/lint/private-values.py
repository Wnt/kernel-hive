#!/usr/bin/env python3
"""A push must not carry a value of this installation (AGENTS.md rule 1).

The committed tree holds placeholders; the real values live in the gitignored
registry/local.env. This compares every added line and every commit message of
the given git ranges with those values and names what it found: the commit, the
file and the KEY, never the value.

    scripts/lint/private-values.py <range>...      e.g. origin/main..HEAD

Exit 0 = nothing found, or there is no local.env to compare with (said aloud).
Exit 1 = a value is there. Each commit counts, not only the last one: a value
that a later commit removes is still published.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
#: Published on purpose (AGENTS.md rule 1).
PUBLIC_KEYS = {"SH_GALLERY_HOST"}
#: One key that gave only false alarms, left out by the owner's decision of
#: 29 December 2026. Take it out of here when its value changes.
EXEMPT_KEYS = {"DEBIAN22_GALLERY_PASS"}
#: The isolated museum network's own plan is documented in the repo.
PUBLIC_VALUE = re.compile(r"10\.99\.\d{1,3}\.\d{1,3}")
MIN_LENGTH = 7


def git(*args: str) -> str:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True)
    return out.stdout.decode("utf-8", "replace")


def find_local_env() -> Path | None:
    """The main checkout's file: a worktree has none of its own."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    for base in (ROOT, common.parent, Path.home() / "kernel-hive", Path("/data/kernel-hive")):
        path = base / "registry" / "local.env"
        if path.is_file():
            return path
    return None


def tokens(text: str) -> dict[str, str]:
    """value -> KEY. A list value (`mac=ip mac=ip`) counts piece by piece."""
    found: dict[str, str] = {}
    for line in text.splitlines():
        key, eq, value = line.strip().partition("=")
        if not eq or key.startswith("#"):
            continue
        for token in re.split(r"[\s,=\"']+", value):
            if len(token) >= MIN_LENGTH and not PUBLIC_VALUE.fullmatch(token):
                found.setdefault(token.lower(), key.strip())
    return found


def private_values(local_env: str, example: str) -> dict[str, str]:
    known = tokens(example)
    return {v: k for v, k in tokens(local_env).items() if v not in known and k not in PUBLIC_KEYS | EXEMPT_KEYS}


def scan(log: str, values: dict[str, str]) -> list[str]:
    """Findings in the output of `git log -p`, as printable lines without the value."""
    if not values:
        return []
    # Whole tokens only: 192.0.2.1 is not in 192.0.2.10, a word is not in a longer word.
    wanted = re.compile("|".join(rf"(?<![\w.]){re.escape(v)}(?![\w]|\.\w)" for v in values), re.IGNORECASE)
    found, commit, where = [], "?", "commit message"
    for line in log.splitlines():
        if line.startswith("\x01"):
            commit, where = line[1:13], "commit message"
            continue
        if line.startswith("+++ "):
            where = line[4:].removeprefix("b/")
            continue
        if where != "commit message" and not line.startswith("+"):
            continue
        for m in wanted.finditer(line):
            hit = f"{commit} {where}: the value of {values[m.group(0).lower()]}"
            if hit not in found:
                found.append(hit)
    return found


def main(ranges: list[str]) -> int:
    path = find_local_env()
    if path is None:
        print("private-values: SKIPPED, no registry/local.env on this machine to compare with")
        return 0
    values = private_values(path.read_text(), (ROOT / "registry" / "local.env.example").read_text())
    found = []
    for r in ranges:
        limit = [] if ".." in r else ["--max-count=200"]
        found += scan(git("log", "-p", "-U0", "--no-color", "--format=%x01%H%n%B", *limit, r, "--"), values)
    for hit in found:
        print(f"private-values: {hit}")
    if found:
        print("private-values: use a placeholder (AGENTS.md rule 1), and rewrite the commit that has it")
        return 1
    print(f"private-values: ok, {len(values)} private value(s) are not in {' '.join(ranges)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["origin/main..HEAD"]))
