"""Models for phones have smaller pictures and are otherwise the same (blender/halls/phone_model.py)."""

import io
import json
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender/halls"))

try:
    import phone_model
    from PIL import Image
except ImportError:  # a computer that makes no halls
    phone_model = None


def picture(side):
    out = io.BytesIO()
    Image.new("RGB", (side, side // 2), (200, 30, 90)).save(out, "WEBP")
    return out.getvalue()


def model(color, other):
    """A packed shape between two pictures: one that is seen, and one that shapes the shine."""
    body, views = b"", []
    for data in (picture(color), b"shapes", picture(other)):
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": len(data)})
        body += data + b"\0" * (-len(data) % 4)
    views[1] = {"buffer": 1, "byteLength": 48, "extensions": {"EXT_meshopt_compression": {**views[1], "count": 1}}}
    gltf = {
        "buffers": [{"byteLength": len(body)}, {"byteLength": 48}],
        "bufferViews": views,
        "images": [{"bufferView": 0}, {"bufferView": 2}],
        "textures": [{"extensions": {"EXT_texture_webp": {"source": i}}} for i in (0, 1)],
        "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "normalTexture": {"index": 1}}],
    }
    about = json.dumps(gltf).encode()
    about += b" " * (-len(about) % 4)
    head = struct.pack("<4sII", b"glTF", 2, 28 + len(about) + len(body))
    return head + struct.pack("<I4s", len(about), b"JSON") + about + struct.pack("<I4s", len(body), b"BIN\0") + body


@unittest.skipUnless(phone_model, "needs Pillow")
class PhoneModels(unittest.TestCase):
    def test_pictures_shrink_and_shapes_stay(self):
        small = phone_model.for_phone(model(4096, 2048))
        self.assertEqual(struct.unpack_from("<I", small, 8)[0], len(small))
        parts = dict(phone_model.chunks(small))
        gltf, body = json.loads(parts[phone_model.JSON]), parts[phone_model.BIN]
        places = [v.get("extensions", {}).get("EXT_meshopt_compression", v) for v in gltf["bufferViews"]]
        color, shapes, other = (body[p["byteOffset"] : p["byteOffset"] + p["byteLength"]] for p in places)
        self.assertEqual(Image.open(io.BytesIO(color)).size, (2048, 1024))
        self.assertEqual(shapes, b"shapes")
        self.assertEqual(Image.open(io.BytesIO(other)).size, (1024, 512))
        self.assertEqual(gltf["bufferViews"][1]["byteLength"], 48)

    def test_a_model_with_small_pictures_has_no_second_file(self):
        self.assertIsNone(phone_model.for_phone(model(2048, 1024)))


if __name__ == "__main__":
    unittest.main()
