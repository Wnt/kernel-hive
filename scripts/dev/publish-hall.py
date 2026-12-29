#!/usr/bin/env python3
"""Pack, publish and check the 3D museum's models and baked light.

    scripts/dev/publish-hall.py pack <folder>    from blender/halls/assemble.py
    scripts/dev/publish-hall.py push             to the server, with a copy in the media archive
    scripts/dev/publish-hall.py check            is the committed release on the server, whole?

They are too big for git. pack writes build/hall/<version>/ (which `npm run dev`
serves too) and spa/src/museum/hall/release.json: the version, and the size and
sha256 of every file. The version is a digest of those sums, so a published
folder never changes and browsers may keep it for good. Older versions stay on
the server so that an open page keeps working: leave them there for at least three
days (1.1 GB each); scripts/dev/hall-models.py removes the older ones. pack also
draws floor.json, where a visitor can walk (blender/halls/floor.mjs): commit both.

push is safe to repeat. Run it BEFORE the SPA deploy that carries the new
release.json: serve-https-spa.sh runs check and refuses to deploy without.
"""

import argparse
import gzip
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RELEASE = REPO / "spa/src/museum/hall/release.json"
BUILD = REPO / "build/hall"
WEBROOT = "/data/vms/streamhost/serve/webroot/hall"
SQUEEZE = (".bin", ".glb")  # half the size; the page unpacks them itself


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(folder):
    ready = BUILD / "coming"
    shutil.rmtree(ready, ignore_errors=True)
    files = {}
    for source in sorted(folder.rglob("*")):
        if source.is_dir():
            continue
        name, data = source.relative_to(folder).as_posix(), source.read_bytes()
        if source.suffix in SQUEEZE:
            name, data = f"{name}.gz", gzip.compress(data, 9, mtime=0)
        target = ready / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        files[name] = {"size": len(data), "sha256": digest(data)}
    if "tour.json" not in files:
        sys.exit(f"{folder} has no tour.json: not what assemble.py writes")
    version = digest(json.dumps(files, sort_keys=True).encode())[:12]
    shutil.rmtree(BUILD / version, ignore_errors=True)
    ready.rename(BUILD / version)
    RELEASE.write_text(json.dumps({"version": version, "files": files}, indent=2) + "\n")
    print(version, len(files), "files,", round(sum(f["size"] for f in files.values()) / 1e6, 1), "MB")
    # Where one can walk between what stands there now: spa/src/museum/hall/floor.json.
    if subprocess.run(["node", str(REPO / "blender/halls/floor.mjs")], check=False).returncode:
        sys.exit("packed, but its floors are not drawn: run node blender/halls/floor.mjs before the commit")


def release():
    known = json.loads(RELEASE.read_text())
    return known["version"], known["files"]


def sums(files):
    return "".join(f"{about['sha256']}  {name}\n" for name, about in files.items())


def on_server(ssh, script, **how):
    return subprocess.run([*shlex.split(ssh), script], check=False, **how).returncode == 0


def check(ssh):
    version, files = release()
    if not version:
        print("no hall release yet: /museum will say that it is not set up")
        return
    script = f"cd {WEBROOT}/{version} && sha256sum --check --quiet --strict -"
    if not on_server(ssh, script, input=sums(files).encode()):
        sys.exit(f"hall {version} is missing or damaged on the server. Run scripts/dev/publish-hall.py push")
    print("hall", version, "is on the server,", len(files), "files")


def push(ssh, archive):
    version, files = release()
    local = BUILD / version
    for name, about in files.items():
        if not (local / name).is_file() or digest((local / name).read_bytes()) != about["sha256"]:
            sys.exit(f"{local / name} is missing or not the released one. Run pack again")
    there = f"{WEBROOT}/{version}"
    coming = f"{WEBROOT}/.{version}.coming"
    # The archive is content-addressed: what an earlier release already had costs nothing.
    keep = f"""
        . /data/kernel-hive/scripts/build-guests/lib/media-cache.sh
        while read -r _ name; do
          media_cache_put "{there}/$name" "hall/{version}/$name" "3D museum" || exit 1
        done < {there}/SHA256SUMS"""
    script = f"""set -e
        mkdir -p {WEBROOT}; rm -rf {coming}; mkdir {coming}
        tar xf - -C {coming}
        (cd {coming} && sha256sum --check --quiet --strict SHA256SUMS)
        chmod -R a+rX {coming}
        rm -rf {there}; mv {coming} {there}
        {keep if archive else ""}"""
    (local / "SHA256SUMS").write_text(sums(files))
    door = subprocess.Popen([*shlex.split(ssh), script], stdin=subprocess.PIPE)
    with tarfile.open(fileobj=door.stdin, mode="w|") as tar:
        for name in ("SHA256SUMS", *files):
            tar.add(local / name, name)
    door.stdin.close()
    if door.wait():
        sys.exit("push failed; the server still has what it had")
    check(ssh)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("do", choices=("pack", "push", "check"))
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--ssh", default="ssh lab", help="how to reach the server")
    parser.add_argument("--no-archive", action="store_true", help="push without the copy in the media archive")
    args = parser.parse_args()
    if args.do == "pack":
        if not args.folder:
            parser.error("pack needs the folder assemble.py wrote")
        pack(args.folder)
    elif args.do == "push":
        push(args.ssh, not args.no_archive)
    else:
        check(args.ssh)


if __name__ == "__main__":
    main()
