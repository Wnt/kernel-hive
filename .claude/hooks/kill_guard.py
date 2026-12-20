#!/usr/bin/env python3
"""PreToolUse(Bash) tripwire: no kill-by-name or kill-by-cmdline-pattern.

WHY. Rule 5 (AGENTS.md, docs/lab/OPERATING-RULES.md): `pkill -f X` sent as
`ssh lab 'pkill -f X'` matches the agent's OWN ssh/bash wrapper (its command
line contains X) and kills the session; on a shared box it also kills other
sessions' processes that merely mention X. The hpm477 print-client wave
(2026-12-20) still had two agents run `pkill` over `ssh lab` although every
brief repeated the rule. The operator asked for a hard stop, in the same shape
as mount-guard-pretooluse.sh.

POLICY (deny = exit 2; stderr goes back to the agent). In every command the
shell would run here, on labhost through `ssh lab '…'`, `bash -c '…'`,
`labrun -c '…'` or a `labrun <<EOF` heredoc:
  * deny bare `pkill` and `killall` as a command word;
  * deny `kill … $(pgrep -f …)` / backticks, and `pgrep -f … | xargs kill`.
ALLOWED: plain `kill <pid>`, `pgrep` for looking, `clone-guard`, and the
absolute paths (`/usr/bin/pkill`, `/usr/bin/pgrep`): typing the path is the
deliberate act the operator wants to remain possible. Commands typed INTO a
guest (`labctl exec`, `pct exec`, `station-drive`, `qmp-type`, quoted strings
to them) are not parsed: they run in the guest's own process table.

Escape: `touch .claude/kill-guard-ok` (gitignored, per clone) or
KH_ALLOW_PKILL=1 in the harness environment.

A tripwire, not a jail: it catches the observed mistake, not a determined
adversary.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

OPS = {";", "&&", "||", "|", "&", "(", ")", ";;", "|&"}
# words that run their arguments as a command
WRAPPERS = {"sudo", "nohup", "exec", "command", "time", "env", "setsid", "stdbuf", "chrt"}
WRAPPERS_WITH_ARG = {"nice": ("-n",), "ionice": ("-c", "-n"), "timeout": ()}
SSH_OPTS_WITH_ARG = set("bcDEeFIiJLlmOoPpQRSWw")
MESSAGE = (
    "kill-guard: BLOCKED — kill by name / by command-line pattern ({what}).\n"
    "Rule 5: `pkill -f X` over `ssh lab` matches your OWN ssh/bash wrapper and\n"
    "kills your session; on the shared box it also hits other sessions' processes.\n"
    "Use instead:\n"
    "  a clone/rig you started:   ssh lab 'clone-guard kill-pidfile <dir>/qemu.pid'\n"
    "  any process:               resolve it via /proc/<pid>/exe (never a cmdline\n"
    "                             grep), then `kill <pid>`\n"
    "  a station:                 systemctl stop streamhost@<id> / labctl\n"
    "If you really mean it, call the absolute path (/usr/bin/pkill) — deliberately.\n"
)


def _tokens(line: str) -> list[str] | None:
    lex = shlex.shlex(line, posix=True, punctuation_chars=";&|()")
    lex.whitespace_split = True
    lex.commenters = "#"
    try:
        return list(lex)
    except ValueError:
        return None


def _segments(toks: list[str]) -> list[list[str]]:
    segs, cur = [], []
    for t in toks:
        if t in OPS:
            segs.append(cur)
            segs.append([t])
            cur = []
        else:
            cur.append(t)
    segs.append(cur)
    return segs


def _strip_prefix(seg: list[str]) -> list[str]:
    i = 0
    while i < len(seg):
        w = seg[i]
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w):
            i += 1
        elif w in WRAPPERS:
            i += 1
            while i < len(seg) and seg[i].startswith("-"):
                i += 1
        elif w in WRAPPERS_WITH_ARG:
            takes = WRAPPERS_WITH_ARG[w]
            i += 1
            while i < len(seg) and seg[i].startswith("-"):
                i += 2 if seg[i] in takes else 1
            if w == "timeout" and i < len(seg):
                i += 1  # the duration
        else:
            break
    return seg[i:]


def _ssh_remote(args: list[str]) -> str | None:
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("-") and len(a) > 1:
            if a[-1] in SSH_OPTS_WITH_ARG and len(a) == 2:
                i += 2
            else:
                i += 1
            continue
        rest = args[i + 1 :]  # args[i] is the host
        return " ".join(rest) if rest else None
    return None


def _pgrep_f(seg: list[str]) -> bool:
    if not seg or seg[0] != "pgrep":
        return False
    return "--full" in seg or any(a.startswith("-") and not a.startswith("--") and "f" in a for a in seg[1:])


def check(cmd: str, depth: int = 0) -> str | None:
    """Return a description of the first forbidden use, or None."""
    if depth > 4:
        return None
    for line in cmd.splitlines():
        toks = _tokens(line)
        if toks is None:
            # unbalanced quotes (a multi-line string): fall back to a plain scan
            m = re.search(r"(?:^|[;&|(]\s*|ssh\s+\S*lab\S*\s+['\"])(pkill|killall)\b", line)
            if m:
                return m.group(1)
            continue
        segs = _segments(toks)
        for k, raw in enumerate(segs):
            seg = _strip_prefix(raw)
            if not seg:
                continue
            word = seg[0]
            if word in ("pkill", "killall"):
                return f"`{word}`"
            if word == "kill" and re.search(r"(\$\(|`)\s*pgrep\b[^)`]*\s-\w*f", " ".join(seg)):
                return "`kill $(pgrep -f …)`"
            if word == "xargs" and "kill" in seg[1:3]:
                # look back across the pipe for a `pgrep -f`
                if k >= 2 and segs[k - 1] == ["|"] and _pgrep_f(_strip_prefix(segs[k - 2])):
                    return "`pgrep -f … | xargs kill`"
            if word == "ssh":
                remote = _ssh_remote(seg[1:])
                if remote:
                    hit = check(remote, depth + 1)
                    if hit:
                        return hit
            if word in ("bash", "sh", "dash", "zsh") or word.endswith("labrun"):
                if "-c" in seg:
                    j = seg.index("-c")
                    if j + 1 < len(seg):
                        hit = check(seg[j + 1], depth + 1)
                        if hit:
                            return hit
    # command substitution inside a kill: `kill $(pgrep -f x)` split oddly by shlex
    if re.search(r"(?:^|[;&|\s])kill\b[^;&|\n]*(\$\(|`)\s*pgrep\s[^)`]*-\w*f", cmd):
        return "`kill $(pgrep -f …)`"
    return None


def main() -> int:
    if os.environ.get("KH_ALLOW_PKILL") == "1":
        return 0
    if os.path.exists(os.path.join(os.environ.get("CLAUDE_PROJECT_DIR", "."), ".claude", "kill-guard-ok")):
        return 0
    try:
        data = json.loads(sys.stdin.read() or "")
    except ValueError:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    cmd = (data.get("tool_input") or {}).get("command") or ""
    what = check(cmd)
    if not what:
        return 0
    sys.stderr.write(MESSAGE.format(what=what))
    return 2


if __name__ == "__main__":
    sys.exit(main())
