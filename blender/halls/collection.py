"""What a concept needs to know about the machines: ids, eras, names, cabinets."""

import json
import subprocess
from pathlib import Path

import numpy as np
from rooms import room_of, year_of

# Machines to look at, with no station: id (of the exact model), name, year, "open" for
# one that is walked round and so stands on the open floor of its room, and "behind" for the
# metres to keep free at the back of one whose rear opens. "room": the era it stands in, if not that
# of its year, as the parts of an installation that stand together.
EXHIBITS = Path(__file__).with_name("exhibits.json")
# Hidden stations that have their place already: the page leaves them out until they are listed.
COMING: set[str] = set()
# The same for stations that the registry does not have yet: id -> name and year.
RESERVED: dict[str, tuple[str, int]] = {"copland": ("Copland", 1996)}
# The same metres as "behind", for a machine with a station.
BEHIND = {"onyx2": 0.6}
REGISTRY = Path(__file__).resolve().parents[2] / "scripts/stations-registry.py"


def exact_models(folder):
    """Station id -> its entry in the manifest of the exact models."""
    manifest = json.loads((folder / "manifest.json").read_text())
    # A station that both a terminal and the whole installation name gets the installation.
    order = sorted(manifest["machines"], key=lambda model: "with" in model)
    found = {station: model for model in order for station in model["stations"]}
    for model in manifest["machines"]:
        if model["id"] in show():
            if model["id"] in found:
                raise ValueError(f"{model['id']}: both a station and an exhibit without one")
            found[model["id"]] = model
    return found


def show():
    """Id -> what exhibits.json says of a machine without a station."""
    return {entry["id"]: entry for entry in json.loads(EXHIBITS.read_text())}


def joined(station, model, alone=False):
    """The models that stand with a station's machine. One can be for some of the stations only:
    "stations" beside its place names them. alone: in the entrance hall, where an "extra", such
    as a printer, has no place; it stands in the machine's own room. What is itself marked "alone"
    is for the entrance hall only."""
    return [other for other in model.get("with", ()) if station in other.get("stations", [station])
            and not other.get("extra" if alone else "alone")]


def exact_pieces(folder, alone=False):
    """Station id -> the far files its exact machine is put together from, each
    with its place: [(path, 4 x 4 frame in the machine's own coordinates)]."""
    models = {model["id"]: model for model in json.loads((folder / "manifest.json").read_text())["machines"]}
    pieces = {}
    for station, model in exact_models(folder).items():
        pieces[station] = [(folder / model["far"], np.eye(4))]
        for other in joined(station, model, alone):
            c, s = np.cos(other["rotY"]), np.sin(other["rotY"])
            frame = np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])
            frame[:3, 3] = other["pos"]
            pieces[station].append((folder / models[other["model"]]["far"], frame))
    return pieces


def boxes(folder, alone=False):
    """Station id -> the two corners of its exact machine's box, with all that belongs to it."""
    models = {model["id"]: model for model in json.loads((folder / "manifest.json").read_text())["machines"]}
    found = {}
    for station, model in exact_models(folder).items():
        parts = [np.array(model["box_m"]), *(beside(models[other["model"]]["box_m"], other) for other in joined(station, model, alone))]
        found[station] = np.array([np.min(parts, axis=(0, 1)), np.max(parts, axis=(0, 1))]).tolist()
    return found


def beside(box, other):
    """The box of a model that stands beside another, in the coordinates of that one."""
    c, s = np.cos(other["rotY"]), np.sin(other["rotY"])
    x, y, z = np.array(box).T
    turned = np.array([[c * a + s * b, h, c * b - s * a] for a in x for h in y for b in z]) + other["pos"]
    return np.array([turned.min(0), turned.max(0)])


def solid_parts(folder, alone=False):
    """Station id -> the boxes of the parts of its exact machine that can hide a card."""
    models = {model["id"]: model for model in json.loads((folder / "manifest.json").read_text())["machines"]}

    def parts(model):
        for name, box in model.get("groups_m", {}).items():
            if name not in ("cables", "screen", "keys", "keyboard", "mouse") and box[1][1] > 0.06:
                yield np.array(box)

    found = {}
    for station, model in exact_models(folder).items():
        found[station] = list(parts(model))
        for other in joined(station, model, alone):
            found[station] += [beside(box, other) for box in parts(models[other["model"]])]
    return found


def clear_card(low, high, parts):
    """How far to move a card, whose box is given, so that nothing of its machine
    hides it from somebody in front: forwards, and to the right if there is room."""
    eye, move, wide = 1.2, np.zeros(3), high[0] - low[0]
    for (_, _, back), (right, top, front) in parts:
        hides = any(z > low[2] and right + 0.01 > low[0] * (eye - z) / (eye - low[2]) for z in (back, front))
        if hides if top > 0.1 else right > low[0] and back < high[2] and front > low[2]:  # a low one only if it runs into the card
            move[2] = max(move[2], min(front + 0.01 + high[2] - low[2], 0.29) - high[2])
            move[0] = max(move[0], min(0.80, right + 0.03 + wide) - high[0])
    return move


def loose_ends(folder):
    """Station id -> where the leads of its exact machine end on the table (x, z); see loose_ends.py."""
    found = json.loads((Path(__file__).parent / "loose-ends.json").read_text())
    return {station: found[model["id"]] for station, model in exact_models(folder).items() if model["id"] in found}


def standing(folder):
    """Station id -> the box, two corners, of an exact machine too big for a table."""
    return {station: box for station, box in boxes(folder).items() if box[1][1] > 0.7}


def lineup():
    """Every station the gallery announces and the machines without one, oldest first. A showcase is only a poster."""
    manifest = json.loads(subprocess.check_output(["python3", REGISTRY, "emit", "gallery-manifest.json"]))
    listed = [entry for entry in manifest["entries"] if entry.get("listed") is not False and entry["transport"] != "showcase"]
    # With the order they will have once they are listed: nothing may move then.
    listed += [entry for entry in manifest["entries"] if entry["id"] in COMING and entry not in listed]
    known = {entry["id"] for entry in manifest["entries"]}
    listed += [{"id": key, "displayName": name, "era_year": year, "order": 9999} for key, (name, year) in RESERVED.items() if key not in known]
    listed += [{"id": e["id"], "displayName": e["name"], "era_year": e["year"], "order": 10000 + i} | ({"room": e["room"]} if "room" in e else {})
               for i, e in enumerate(show().values())]
    return sorted(listed, key=lambda entry: (entry["era_year"], entry["order"]))


class Helper:
    def __init__(self, out, exact=(), boxes=None, floor=None, solid=None, ends=None):
        """exact: the stations that have an exact model. The others need an old
        exhibit; a station with neither has no place in the hall yet.
        boxes: theirs; floor: the same for those that stand on the floor;
        solid: the boxes of their parts."""
        self.solid = solid or {}
        self.ends = ends or {}  # where the leads of the exact ones end on the table
        self.boxes, self.floor = boxes or {}, floor or {}
        self.open = {station for station, entry in show().items() if entry.get("open")}
        self.behind = BEHIND | {station: entry["behind"] for station, entry in show().items() if "behind" in entry}
        self.cards = {}  # key -> where its card stands and its turn, if not beside it on the table
        index = json.loads((out / "exhibits-index.json").read_text())
        self.about, self.by_key = {}, {}
        for entry in lineup():
            station, year = entry["id"], year_of(entry)
            if station in exact or station in index["exhibits"]:
                self.about[station] = self.by_key[station] = {
                    "id": station, "name": entry["displayName"], "year": year,
                    "room": entry.get("room", room_of(year))}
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
