#!/usr/bin/env python3
"""A push must not carry a value of this installation (AGENTS.md rule 1).

The committed tree holds placeholders; the real values live in the gitignored
registry/local.env. The server's has all of them, another checkout's only a few,
so every one that this machine can read counts. This compares every added line
and every commit message of the given git ranges with those values and names what
it found: the commit, the file and the KEY, never the value.

    scripts/lint/private-values.py <range>...      e.g. origin/main..HEAD

Exit 0 = nothing found, or there is no local.env to compare with (said aloud).
Exit 1 = a value is there. Each commit counts, not only the last one: a value
that a later commit removes is still published.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
#: The one checkout whose local.env has every value.
SERVER = Path("/data/kernel-hive")
#: Published on purpose (AGENTS.md rule 1).
PUBLIC_KEYS = {"SH_GALLERY_HOST"}
#: Keys that give only false alarms, left out by the owner's decisions of 29 and
#: 30 December 2026. Take one out of here when its value changes.
EXEMPT_KEYS = {"DEBIAN22_GALLERY_PASS", "DEBIAN22_ROOT_PASS"}
#: The isolated museum network's own plan is documented in the repo.
PUBLIC_VALUE = re.compile(r"10\.99\.\d{1,3}\.\d{1,3}")
MIN_LENGTH = 7


def git(*args: str) -> str:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True)
    return out.stdout.decode("utf-8", "replace")


def local_envs() -> list[Path]:
    """Every local.env this machine has: a worktree's, the main checkout's, the server's."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    found: dict[Path, None] = {}
    for base in (ROOT, common.parent, Path.home() / "kernel-hive", SERVER):
        path = base / "registry" / "local.env"
        if path.is_file() and os.access(path, os.R_OK):
            found.setdefault(path.resolve())
    return list(found)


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


def pattern(values: dict[str, str]) -> re.Pattern[str]:
    # Whole tokens only: 192.0.2.1 is not in 192.0.2.10, a word is not in a longer word.
    return re.compile("|".join(rf"(?<![\w.]){re.escape(v)}(?![\w]|\.\w)" for v in values), re.IGNORECASE)


def scan(lines: Iterable[str], values: dict[str, str]) -> list[str]:
    """Findings in the output of `git log -p`, as printable lines without the value."""
    found: dict[str, None] = {}
    commit, where, block = "?", "commit message", []

    def check() -> None:
        """Plain substring tests for the whole block; the slow pattern only where one hits."""
        text = "".join(block).lower()
        near = {v: k for v, k in values.items() if v in text}
        if near:
            for m in pattern(near).finditer(text):
                found.setdefault(f"{commit} {where}: the value of {near[m.group(0)]}")
        block.clear()

    for line in lines:
        if line.startswith("\x01"):
            check()
            commit, where = line[1:13], "commit message"
        elif where == "commit message":
            block.append(line)
            if line.endswith("\x02\n"):
                check()
                where = "?"
        elif line.startswith("diff --git "):
            check()
            where = "?"
        elif where == "?" and line.startswith("+++ "):
            where = line[4:].strip().removeprefix("b/")
        elif line.startswith("+"):
            block.append(line[1:])
    check()
    return list(found)


def log(rng: str) -> Iterator[str]:
    limit = [] if ".." in rng else ["--max-count=200"]
    cmd = ["git", "log", "-p", "-U0", "--no-color", "--no-renames", "--format=%x01%H%n%B%x02", *limit, rng, "--"]
    with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, encoding="utf-8", errors="replace") as p:
        assert p.stdout is not None
        yield from p.stdout
    if p.returncode:
        raise SystemExit(f"private-values: git log failed for {rng}")


def main(ranges: list[str]) -> int:
    paths = local_envs()
    if not paths:
        print("private-values: SKIPPED, no registry/local.env on this machine to compare with")
        return 0
    example = (ROOT / "registry" / "local.env.example").read_text()
    values: dict[str, str] = {}
    for path in paths:
        values = private_values(path.read_text(), example) | values
    if (SERVER / "registry" / "local.env").resolve() not in paths:
        print(f"private-values: WARNING, no full local.env (the server's) here: only {len(values)} value(s) to compare")
    found = [hit for r in ranges for hit in scan(log(r), values)]
    for hit in found:
        print(f"private-values: {hit}")
    if found:
        print("private-values: use a placeholder (AGENTS.md rule 1), and rewrite the commit that has it")
        return 1
    print(f"private-values: ok, {len(values)} private value(s) from {len(paths)} file(s) are not in {' '.join(ranges)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["origin/main..HEAD"]))
