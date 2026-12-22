#!/usr/bin/env bash
# Collect the viewer and the baked halls into one folder that can be served or
# published as it is.   blender/halls/assemble.sh <out-dir> <site-dir>
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=$(realpath "$1")
mkdir -p "$2/tex" "$2/plan"
site=$(realpath "$2")
cp "$here"/viewer/* "$site/"
cp "$out"/plan/{plan,walk,exhibitVariation}.js "$site/plan/"
cp "$out"/tex/*.jpg "$site/tex/"
cp "$out"/{layout,exhibits-index}.json "$out"/exhibits.bin "$site/"
python3 - "$out" "$site" <<'PY'
import shutil, sys
from pathlib import Path
from PIL import Image
out, site = map(Path, sys.argv[1:])
Image.MAX_IMAGE_PIXELS = None
def webp(name, quality):
    source, target = out / f"{name}.png", site / f"{name}.webp"
    if source.exists() and (not target.exists() or target.stat().st_mtime < source.stat().st_mtime):
        Image.open(source).convert("RGB").save(target, quality=quality, method=4)
webp("atlas", 90)
for hall in ("museum", "spiral", "house"):
    webp(f"{hall}-light", 90)
    for kind in ("json", "bin"):
        if (out / f"{hall}.{kind}").exists():
            shutil.copy(out / f"{hall}.{kind}", site)
PY
du -sh "$site"
