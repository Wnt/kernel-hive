"""A model for phones: the same shapes, with pictures no larger than a phone keeps of them.

A phone shrinks what it fetches (spa/src/museum/hall/lean.ts: NEAR_SIZES), but Safari opens each picture
whole for that, 64 MB of graphics memory for one of 4096 x 4096, and iOS ends the page when that runs out.
"""

import io
import json
import struct

from PIL import Image

# As NEAR_SIZES for a phone that is not short of memory: pictures one sees, and those that only shape the shine.
COLOR, OTHER = 2048, 1024
JSON, BIN = 0x4E4F534A, 0x004E4942


def seen(gltf):
    """The images one sees as pictures."""
    textures = gltf.get("textures", [])
    found = set()
    for material in gltf.get("materials", []):
        for ref in (material.get("pbrMetallicRoughness", {}).get("baseColorTexture"), material.get("emissiveTexture")):
            if ref:
                texture = textures[ref["index"]]
                found.add(texture.get("extensions", {}).get("EXT_texture_webp", texture).get("source"))
    return found


def smaller(data, most):
    """The WebP picture with no side longer than most, or None if it is small enough."""
    picture = Image.open(io.BytesIO(data))
    if picture.format != "WEBP" or max(picture.size) <= most:
        return None
    share = most / max(picture.size)
    size = [max(1, round(length * share)) for length in picture.size]
    out = io.BytesIO()
    # Averaged, as in assemble.py: a sharper way would ring at the edges.
    picture.resize(size, Image.Resampling.BOX).save(out, "WEBP", quality=90, lossless=b"VP8L" in data[:64], method=6)
    return out.getvalue()


def chunks(glb):
    at = 12
    while at < len(glb):
        length, kind = struct.unpack_from("<II", glb, at)
        yield kind, glb[at + 8 : at + 8 + length]
        at += 8 + length


def padded(data, by):
    return data + by * (-len(data) % 4)


def for_phone(glb):
    """The model's bytes for a phone, or None if its pictures are small enough as they are."""
    parts = dict(chunks(glb))
    gltf, body = json.loads(parts[JSON]), parts[BIN]
    pictures = seen(gltf)
    changed = {}
    for i, image in enumerate(gltf.get("images", [])):
        if "bufferView" not in image:
            continue
        view = gltf["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        new = smaller(body[start : start + view["byteLength"]], COLOR if i in pictures else OTHER)
        if new:
            changed[image["bufferView"]] = new
    if not changed:
        return None
    packed = bytearray()
    for i, view in enumerate(gltf["bufferViews"]):
        # A packed view's bytes are where its extension says; its own place is in a buffer that is not there.
        place = view.get("extensions", {}).get("EXT_meshopt_compression", view)
        if place["buffer"] != 0:
            raise ValueError("a model with its bytes elsewhere")
        start = place.get("byteOffset", 0)
        data = changed.get(i, body[start : start + place["byteLength"]])
        place["byteOffset"], place["byteLength"] = len(packed), len(data)
        packed += padded(data, b"\0")
    gltf["buffers"][0]["byteLength"] = len(packed)
    about = padded(json.dumps(gltf, separators=(",", ":")).encode(), b" ")
    return b"".join((
        struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(about) + 8 + len(packed)),
        struct.pack("<II", len(about), JSON), about,
        struct.pack("<II", len(packed), BIN), bytes(packed),
    ))
