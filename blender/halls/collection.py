"""What a concept needs to know about the machines: ids, eras, names, cabinets."""

import json

import numpy as np

# Stations whose year is about to change in the registry: id -> (year, name).
MOVED = {"solaris": (2005, None)}
FIRST = (1980, 1984, 1990, 1995, 2000, 2010, 2020)  # the first year of era 1, 2, ...


def exact_models(folder):
    """Station id -> its entry in the manifest of the exact models."""
    manifest = json.loads((folder / "manifest.json").read_text())
    return {station: model for model in manifest["machines"] for station in model["stations"]}


class Helper:
    def __init__(self, out):
        self.layout = json.loads((out / "layout.json").read_text())
        self.rooms = self.layout["museum"]["rooms"]
        machines = self.layout["museum"]["machines"]
        for machine in machines:
            if machine["id"] in MOVED:
                machine["year"], name = MOVED[machine["id"]]
                machine["name"] = name or machine["name"]
                if machine["room"] is not None:
                    machine["room"] = sum(machine["year"] >= year for year in FIRST)
        machines.sort(key=lambda m: m["year"])
        self.by_key = {m["key"]: m for m in machines}
        self.about = {m["id"]: m for m in machines}
        self.machines = []  # (id, 4 x 4 frame), in the order they were placed
        self.placed = []  # their keys, in the same order
        index = json.loads((out / "exhibits-index.json").read_text())
        self.scale = index["scale"]
        raw = np.memmap(out / "exhibits.bin", "u1", "r")
        self.towers = set()  # ids of machines with a cabinet standing on the floor
        for exhibit, parts in index["exhibits"].items():
            body = parts["body"]
            p = np.frombuffer(raw, "<i2", body["vertices"] * 4, body["offset"]).reshape(-1, 4)
            if p[:, 1].min() / self.scale < 0.6:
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
