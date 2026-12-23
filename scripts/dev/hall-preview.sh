#!/usr/bin/env bash
# The 3D museum alone, as a folder to open from any web server or send to somebody:
#     scripts/dev/hall-preview.sh <folder>
# It is built from the code of /museum and the packed hall (publish-hall.py pack).
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?usage: hall-preview.sh <folder>}")
version=$(python3 -c 'import json; print(json.load(open("spa/src/museum/hall/release.json"))["version"])')
hall=build/hall/$version
[ -d "$hall" ] || {
  echo "$hall is missing: scripts/dev/publish-hall.py pack" >&2
  exit 1
}

(cd spa && npx vite build --config vite.hall-preview.config.ts --outDir "$out")
python3 scripts/stations-registry.py emit gallery-manifest.json >"$out/gallery-manifest.json"
# Of each poster only its first picture comes along.
python3 scripts/stations-registry.py emit poster-docs.json | python3 -c '
import json, sys
docs = json.load(sys.stdin)
for doc in docs["posters"].values():
    doc.pop("gallery", None)
    doc["images"] = [image for image in doc["images"] if image["src"] == doc.get("hero")]
    doc["blocks"] = [block for block in doc["blocks"] if block["kind"] != "image"]
json.dump(docs, sys.stdout)' >"$out/poster-docs.json"
(cd spa/public && find posters \( -name desktop.webp -o -name screen.webp \) -print0 | xargs -0 cp --parents -t "$out")
cp -r spa/public/manuals "$out/"
mkdir -p "$out/hall/$version"
cp -r "$hall/." "$out/hall/$version/"
find "$out/hall" -name '*.gz' -exec mv {} {}.bin \;
du -sh "$out"
