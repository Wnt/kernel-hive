"""Which era's room a machine stands in, by the year the registry gives it."""

FIRST = (1980, 1984, 1990, 1995, 2000, 2010, 2020)  # the first year of era 1, 2, ...

TABLE = 0.72  # metres; nothing taller than a table stands on one


def year_of(entry):
    """A gallery entry's year. Without one a machine would end up in some room by chance."""
    year = entry.get("era_year")
    if type(year) is not int or not 1950 <= year <= 2100:
        raise ValueError(f"{entry.get('id')}: no usable era_year in the registry ({year!r})")
    return year


def room_of(year):
    return sum(year >= first for first in FIRST)


def on_floor(model):
    """Whether an exact model stands on the floor: a cabinet, or a desk of its own."""
    return model.get("floor", model["size_m"][1] > TABLE)


def set_years(parts, entries):
    """Gives baked machines the registry's years. Returns those that this puts in
    another room than they were baked in: [(station, baked year, right year)].

    parts: the machines of each part, the entrance hall first, as cook.py wrote them.
    A station that has left the lineup keeps its year: the page leaves it out.
    """
    placed = {entry["id"] for entry in entries if "room" in entry}  # by hand
    years = {entry["id"]: year_of(entry) for entry in entries}
    moved = []
    for room, machines in enumerate(parts, -1):
        for machine in machines:
            baked, machine["year"] = machine["year"], years.get(machine["id"], machine["year"])
            if room >= 0 and machine["id"] in years and machine["id"] not in placed and room != room_of(machine["year"]):
                moved.append((machine["id"], baked, machine["year"]))
    return moved
