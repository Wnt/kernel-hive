#!/usr/bin/env python3
"""Bring finished machine models into the 3D museum, a batch at a time.

    scripts/dev/hall-models.py <models>            what differs from the published hall
    scripts/dev/hall-models.py <models> --publish  put all of it on the live site

<models> is the folder of the exact models, with manifest.json. The building and
its light are taken from the published release, so nothing is baked: only a machine
that moves from a table to the floor has to wait for that. A machine's near, far and
open files always come from the folder together. --hold <model> keeps one as the
published hall has it, for a model that has to wait for its light or a check.

--publish checks the models, packs and pushes the hall, commits release.json, pushes
main through its gate, deploys the page and removes halls older than KEEP_DAYS from the server.
It needs a clean checkout.
"""

import argparse
import gzip
import json
import shlex
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RELEASE = REPO / "spa/src/museum/hall/release.json"
FLOOR = RELEASE.with_name("floor.json")  # where one can walk: packed with the release
UNITS = RELEASE.with_name("units.json")  # what comes apart: the same
BUILD = REPO / "build/hall"
WEBROOT = "/data/vms/streamhost/serve/webroot/hall"
SETTLED = 60  # seconds without a change: nobody is writing to the folder
KEEP_DAYS = 3  # a page may stand open that long; a hall takes 1.1 GB


def run(*command, **how):
    print("+", *command, flush=True)
    return subprocess.run([str(part) for part in command], check=True, cwd=REPO, **how)


def released(ssh):
    """The published hall as assemble.py wrote it, unpacked in a folder."""
    version = json.loads(RELEASE.read_text())["version"]
    packed = BUILD / version
    if not (packed / "tour.json").exists():
        packed.mkdir(parents=True, exist_ok=True)
        with subprocess.Popen(
            [*shlex.split(ssh), f"tar cf - -C {WEBROOT}/{version} ."], stdout=subprocess.PIPE
        ) as door:
            subprocess.run(["tar", "xf", "-", "-C", str(packed)], stdin=door.stdout, check=True)
    base = BUILD / "base"
    shutil.rmtree(base, ignore_errors=True)
    for source in packed.rglob("*"):
        if not source.is_file():
            continue
        target = base / source.relative_to(packed)
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix == ".gz":
            target.with_suffix("").write_bytes(gzip.decompress(source.read_bytes()))
        else:
            shutil.copy(source, target)
    return base


def document(path):
    """The JSON part of a .glb, which has to be whole."""
    data = path.read_bytes()
    magic, _, length = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or length != len(data):
        raise ValueError(f"{path.name}: not a whole .glb")
    (size,) = struct.unpack_from("<I", data, 12)
    return json.loads(data[20 : 20 + size])


def faults(site):
    """What would show as a broken machine in the hall."""
    found, names = [], {}
    for path in sorted((site / "hq").glob("*.glb")):
        try:
            names[path.name] = document(path)["nodes"]
        except (ValueError, struct.error, KeyError) as error:
            found.append(str(error))
    screens = {name for name, nodes in names.items() if any(node.get("name") == "screen" for node in nodes)}
    for machine in {m["id"]: m for m in machines(site) if "hq" in m}.values():
        shown = [other["model"] for other in machine.get("with", ()) if other.get("screen")] or [machine["hq"]]
        if machine.get("station") is False:
            shown = []  # no picture has to run on it
        found += [
            f"{machine['id']}: {model}.{kind}.glb has no screen"
            for model in shown
            for kind in ("near", "far")
            if f"{model}.{kind}.glb" not in screens
        ]
        for unit in machine.get("open", ()):
            whole = next((n for n in names.get(f"{unit['unit']}.open.glb", ()) if n.get("name") == "machine"), None)
            about = (whole or {}).get("extras", {}).get("hq", "{}")
            steps = (json.loads(about) if isinstance(about, str) else about).get("steps", ())
            if not 0 < unit["open"] <= len(steps):
                found.append(f"{machine['id']}: {unit['unit']}.open.glb has no step {unit['open']}")
    return sorted(set(found))


def machines(site):
    return [m for part in json.loads((site / "tour.json").read_text())["parts"] for m in part["machines"]]


def hold(before, after, names):
    """Leaves these models as the published hall has them, or out of it if they are new."""
    old = {m["id"]: m for m in machines(before)}
    tour = json.loads((after / "tour.json").read_text())
    for machine in (m for part in tour["parts"] for m in part["machines"] if m.get("hq") in names):
        was = old.get(machine["id"])
        if not was:
            sys.exit(f"{machine['id']} is not in the published hall, so it cannot stay as it was")
        year = machine["year"]
        machine.clear()
        machine.update(was, year=year)
    for name in names:
        for folder in ("hq", "phone/hq"):
            for new in (after / folder).glob(f"{name}.*.glb"):
                new.unlink()
            for published in (before / folder).glob(f"{name}.*.glb"):
                shutil.copy(published, after / folder)
    tour["phone"] = [f"hq/{path.name}" for path in sorted((after / "phone/hq").glob("*.glb"))]
    (after / "tour.json").write_text(json.dumps(tour))


def changes(before, after):
    """[(what is new, the machines it concerns)], by the names of the models."""
    old, new = ({m["id"]: m for m in machines(site)} for site in (before, after))
    models = {m["hq"]: m["machine"] for m in new.values() if "hq" in m}
    exact = {m["hq"] for m in old.values() if "hq" in m}
    opened = {m["hq"] for m in old.values() if m.get("open")}

    def differs(name):
        was, now = before / "hq" / name, after / "hq" / name
        return not was.exists() or was.read_bytes() != now.read_bytes()

    files = {}
    for m in new.values():
        if "hq" in m:
            belongs = [m["hq"], *(other["model"] for other in m.get("with", ()))]
            files[m["hq"]] = [f"{one}.{kind}.glb" for one in belongs for kind in ("near", "far")]
            files[m["hq"]] += [f"{unit['unit']}.open.glb" for unit in m.get("open", ())]
    opens = {m["hq"] for m in new.values() if m.get("open")}
    fresh = set(models) - exact
    opening = opens - opened - fresh
    changed = {name for name in set(models) - fresh - opening if any(map(differs, files[name]))}
    batch = [
        (title, sorted(models[name] for name in names))
        for title, names in (("new", fresh), ("now comes apart", opening), ("changed", changed))
        if names
    ]
    small = [{path.name: path.read_bytes() for path in (site / "phone/hq").glob("*.glb")} for site in (before, after)]
    if not batch and small[0] != small[1]:
        batch.append(("smaller pictures for phones", [f"{len(small[1])} files"]))
    return batch


def waiting(models, site):
    """Models of the folder that the hall cannot show yet, and why."""
    listed = json.loads((models / "manifest.json").read_text())["machines"]
    shown = {m["hq"] for m in machines(site) if "hq" in m}
    joined = {other["model"] for model in listed for other in model.get("with", ())}
    return [
        f"{model['machine']}: {'needs a new bake for its place' if model['stations'] else 'has no place yet'}"
        for model in listed
        if model["id"] not in shown | joined
    ]


def live():
    """The version that main has, which is the one on the site."""
    path = RELEASE.relative_to(REPO)
    return json.loads(subprocess.check_output(["git", "show", f"origin/main:{path}"], cwd=REPO))["version"]


def publish(site, batch, ssh, trailers):
    old = live()
    tool = REPO / "scripts/dev/publish-hall.py"
    run("nice", "-n19", tool, "pack", site)
    new = json.loads(RELEASE.read_text())["version"]
    run("nice", "-n19", tool, "push", "--ssh", ssh, stdout=subprocess.DEVNULL)
    words = "\n".join(f"{title}: {', '.join(names)}" for title, names in batch)
    if subprocess.run(["git", "diff", "--quiet", RELEASE], cwd=REPO, check=False).returncode:
        packed = (RELEASE, FLOOR, UNITS)
        run("git", "commit", "-q", "-m", f"Museum: a batch of machine models\n\n{words}", *trailers, *packed)
    for _ in range(6):  # others push to main too, and its gate takes a while
        run("git", "fetch", "-q", "origin", "main")
        run("git", "merge", "-q", "--no-edit", "origin/main")
        if (
            subprocess.run(["nice", "-n19", "git", "push", "origin", "HEAD:main"], cwd=REPO, check=False).returncode
            == 0
        ):
            break
    else:
        sys.exit("main moved on each time: push again, then deploy")
    run("nice", "-n19", REPO / "scripts/dev/box-deploy.sh", "--apply", stdout=subprocess.DEVNULL)
    run("nice", "-n19", "npm", "--prefix", "spa", "run", "build", stdout=subprocess.DEVNULL)
    run("nice", "-n19", REPO / "scripts/serve-https-spa.sh", "deploy", stdout=subprocess.DEVNULL)
    # A page that was open before the deploy still has the hall it was made for.
    run(
        *shlex.split(ssh),
        f"cd {WEBROOT} && find . -mindepth 1 -maxdepth 1 ! -name {old} ! -name {new}"
        f" -mmin +{KEEP_DAYS * 24 * 60} -exec rm -rf {{}} +",
    )
    for folder in BUILD.iterdir():
        if folder.name not in (old, new):
            shutil.rmtree(folder)
    print("live:", new)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", type=Path)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--hold", action="append", default=[], metavar="MODEL", help="leave this one as it is")
    parser.add_argument("--trailer", action="append", default=[], help="a last line for the commit message")
    parser.add_argument("--ssh", default="ssh lab", help="how to reach the server")
    args = parser.parse_args()
    if args.publish and subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO):
        sys.exit("commit or remove what is changed here first")
    newest = max(path.stat().st_mtime for path in args.models.iterdir())
    if time.time() - newest < SETTLED:
        sys.exit("somebody is writing to the models right now: try again in a minute")
    base, site = released(args.ssh), BUILD / "site"
    shutil.rmtree(site, ignore_errors=True)
    run("nice", "-n19", sys.executable, REPO / "blender/halls/assemble.py", base, site, "--hq", args.models)
    if max(path.stat().st_mtime for path in args.models.iterdir()) != newest:
        sys.exit("the models changed while they were read: run this again")
    hold(base, site, args.hold)
    batch = changes(base, site)
    for title, names in batch:
        print(f"{title} ({len(names)}): {', '.join(names)}")
    for line in waiting(args.models, site):
        print("waits:", line)
    if broken := faults(site):
        sys.exit("not fit to publish:\n  " + "\n  ".join(broken))
    run("git", "fetch", "-q", "origin", "main")
    fresh = json.loads(RELEASE.read_text())["version"] != live()  # a new bake, packed here
    if not batch and not fresh:
        print("the hall has everything")
    elif args.publish:
        publish(site, batch, args.ssh, [f"--trailer={line}" for line in args.trailer])


if __name__ == "__main__":
    main()
