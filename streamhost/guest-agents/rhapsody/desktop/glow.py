# glow round the bright lines
import sys, numpy as np
from PIL import Image, ImageFilter

m = Image.open(sys.argv[1]).convert("RGB")
a = np.asarray(m).astype(float) / 255
mx = a.max(2)
sat = mx - a.min(2)
w = np.clip((mx - 0.86) / 0.12, 0, 1) * np.clip((a[..., 2] - 0.62) / 0.2, 0, 1)
b = Image.fromarray((a * w[..., None] * 255).astype("uint8"))
k = m.width / 1600
out = a
for s, g in ((3, 0.35), (11, 0.45), (34, 0.5)):
    q = np.asarray(b.filter(ImageFilter.GaussianBlur(s * k))).astype(float) / 255 * g * 1.3
    out = 1 - (1 - out) * (1 - np.clip(q, 0, 1))
out = np.clip(out * 255 + np.random.default_rng(1).uniform(-0.5, 0.5, a.shape), 0, 255)
Image.fromarray(out.round().astype("uint8")).save(sys.argv[2])
