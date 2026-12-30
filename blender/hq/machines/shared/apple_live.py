"""Small helpers of the Apple machines for `controls`: docs/lab/HQ-LIVE-PARTS.md."""


def middle(parts):
    """Centre of the box round placed objects."""
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def lamp(group, parts, on):
    if not parts:
        raise ValueError("a lamp without its lens")
    return {"of": group, "parts": parts, "at": middle(parts), "on": on}
