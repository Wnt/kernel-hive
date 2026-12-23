#!/usr/bin/env python3
"""depot-fetch.py - fetch signed Genode depot archives and unpack them as a depot/.

usage: depot-fetch.py --keys <dir of <user>/pubkey> --out <dir> --pkgs <pkgs.txt>

Resolves every package in pkgs.txt through its `archives` file, downloads each
archive with its detached signature from https://depot.genode.org into
<out>/public, and refuses anything whose signature is not made by the public key
the Sculpt image itself ships for that provider (depot/<user>/pubkey in the
image's config tar). Only then is the archive unpacked into <out>/depot, the
layout Sculpt expects on its used file system. `src` archives resolve to their
x86_64 `bin` archive, as Sculpt does; an `index` line is the catalogue the "Add"
tab browses. Files already fetched are re-verified, not
re-downloaded. The bits are never committed.
"""

import argparse
import lzma
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

DEPOT = "https://depot.genode.org"


def provider_keys(gnupg: str, keydir: Path) -> dict[str, set[str]]:
    env = {**os.environ, "GNUPGHOME": gnupg}
    keys: dict[str, set[str]] = {}
    for pub in sorted(keydir.glob("*/pubkey")):
        subprocess.run(["gpg", "--batch", "--quiet", "--import", str(pub)], env=env, capture_output=True, check=False)
        out = subprocess.run(
            ["gpg", "--batch", "--show-keys", "--with-colons", str(pub)], env=env, capture_output=True, check=True
        ).stdout.decode(errors="replace")
        keys[pub.parent.name] = {ln.split(":")[9] for ln in out.splitlines() if ln.startswith("fpr:")}
    return keys


class Fetcher:
    def __init__(self, out: Path, gnupg: str, keys: dict[str, set[str]]) -> None:
        self.public, self.depot = out / "public", out / "depot"
        self.env = {**os.environ, "GNUPGHOME": gnupg}
        self.keys = keys
        self.seen: dict[str, int] = {}

    def fetch(self, rel: str) -> Path:
        """Download rel and rel.sig, and return the file only if the signature is good."""
        path = self.public / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        for suffix in ("", ".sig"):
            dst = Path(f"{path}{suffix}")
            if not dst.exists():
                part = f"{dst}.part"
                subprocess.run(["curl", "-sSf", "--retry", "3", "-o", part, f"{DEPOT}/{rel}{suffix}"], check=True)
                os.rename(part, dst)
        status = subprocess.run(
            ["gpg", "--batch", "--status-fd", "1", "--verify", f"{path}.sig", str(path)],
            env=self.env,
            capture_output=True,
            check=False,
        ).stdout.decode(errors="replace")
        signers = {ln.split()[2] for ln in status.splitlines() if " VALIDSIG " in ln}
        if not signers & self.keys.get(rel.split("/")[0], set()):
            sys.exit(f"depot-fetch: signature check FAILED for {rel}")
        return path

    def archive(self, rel: str) -> None:
        user, kind, *rest = rel.split("/")
        if kind == "index":
            packed = self.fetch(f"{rel}.xz")
            self.seen[rel] = packed.stat().st_size
            (self.depot / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.depot / rel).write_bytes(lzma.decompress(packed.read_bytes()))
            return
        if kind == "src":
            rel = "/".join([user, "bin", "x86_64", *rest])
        if rel in self.seen:
            return
        tarball = self.fetch(f"{rel}.tar.xz")
        self.seen[rel] = tarball.stat().st_size
        target = self.depot / rel
        if not target.is_dir():
            target.parent.mkdir(parents=True, exist_ok=True)
            with tarfile.open(tarball) as tar:
                tar.extractall(target.parent, filter="data")
        if kind == "pkg":
            for line in (target / "archives").read_text().splitlines():
                if line.strip():
                    self.archive(line.strip())


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--keys", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pkgs", type=Path, required=True)
    args = ap.parse_args()
    pkgs = [ln.strip() for ln in args.pkgs.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    with tempfile.TemporaryDirectory() as gnupg:
        fetcher = Fetcher(args.out, gnupg, provider_keys(gnupg, args.keys))
        for pkg in pkgs:
            fetcher.archive(pkg)
    print(f"depot-fetch: {len(fetcher.seen)} archives verified, {sum(fetcher.seen.values()) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
