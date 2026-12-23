"""What a concept needs to know about the machines: ids, eras, names, cabinets."""

import json
import subprocess
from pathlib import Path

import numpy as np

REGISTRY = Path(__file__).resolve().parents[2] / "scripts/stations-registry.py"
FIRST = (1980, 1984, 1990, 1995, 2000, 2010, 2020)  # the first year of era 1, 2, ...


def exact_models(folder):
    """Station id -> its entry in the manifest of the exact models."""
    manifest = json.loads((folder / "manifest.json").read_text())
    # A station that both a terminal and the whole installation name gets the installation.
    order = sorted(manifest["machines"], key=lambda model: "with" in model)
    return {station: model for model in order for station in model["stations"]}


def exact_pieces(folder):
    """Station id -> the far files its exact machine is put together from, each
    with its place: [(path, 4 x 4 frame in the machine's own coordinates)]."""
    models = {model["id"]: model for model in json.loads((folder / "manifest.json").read_text())["machines"]}
    pieces = {}
    for station, model in exact_models(folder).items():
        pieces[station] = [(folder / model["far"], np.eye(4))]
        for other in model.get("with", ()):
            c, s = np.cos(other["rotY"]), np.sin(other["rotY"])
            frame = np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])
            frame[:3, 3] = other["pos"]
            pieces[station].append((folder / models[other["model"]]["far"], frame))
    return pieces


def boxes(folder):
    """Station id -> the two corners of its exact machine's box."""
    return {station: model["box_m"] for station, model in exact_models(folder).items()}


def standing(folder):
    """Station id -> the box, two corners, of an exact machine too big for a table."""
    return {station: box for station, box in boxes(folder).items() if box[1][1] > 0.7}


def lineup():
    """Every station the gallery announces, oldest first. A showcase is only a poster."""
    manifest = json.loads(subprocess.check_output(["python3", REGISTRY, "emit", "gallery-manifest.json"]))
    listed = [entry for entry in manifest["entries"] if entry.get("listed") is not False and entry["transport"] != "showcase"]
    return sorted(listed, key=lambda entry: (entry["era_year"], entry["order"]))


class Helper:
    def __init__(self, out, exact=(), boxes=None, floor=None):
        """exact: the stations that have an exact model. The others need an old
        exhibit; a station with neither has no place in the hall yet.
        boxes: theirs; floor: the same for those that stand on the floor."""
        self.boxes, self.floor = boxes or {}, floor or {}
        self.cards = {}  # key -> where its card stands, if not beside it on the table
        index = json.loads((out / "exhibits-index.json").read_text())
        self.about, self.by_key = {}, {}
        for entry in lineup():
            station, year = entry["id"], entry["era_year"]
            if station in exact or station in index["exhibits"]:
                self.about[station] = self.by_key[station] = {
                    "id": station, "name": entry["displayName"], "year": year,
                    "room": sum(year >= first for first in FIRST)}
            else:
                print("no model yet:", station)
        self.machines = []  # (id, 4 x 4 frame), in the order they were placed
        self.placed = []  # their keys, in the same order
        self.scale = index["scale"]
        raw = np.memmap(out / "exhibits.bin", "u1", "r")
        self.towers = set()  # ids of machines with a cabinet standing on the floor
        for exhibit, parts in index["exhibits"].items():
            body = parts["body"]
            p = np.frombuffer(raw, "<i2", body["vertices"] * 4, body["offset"]).reshape(-1, 4)
            if exhibit not in exact and p[:, 1].min() / self.scale < 0.6:
                self.towers.add(exhibit)

    def keys(self, room):
        """The machines of one era, oldest first."""
        return [key for key, m in self.by_key.items() if m["room"] == room]

    def machine(self, kit, key, x, y, z, ry=0.0):
        """Stand a machine at x, z on a top at height y. It faces +z and is about
        1.2 m wide with its card, 0.8 deep and 0.4 high above the top. Those with
        a tower need free space down to y - 0.72 on their right, x 0.4 to 0.76."""
        # The exported machines are modelled as standing on a 0.72 m desk.
        with kit.at(x, y - 0.72, z, ry):
            frame = kit.stack[-1].copy()
        self.machines.append((self.by_key[key]["id"], frame))
        self.placed.append(key)
