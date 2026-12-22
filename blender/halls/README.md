# Hall prototypes

Three ways to lay out the museum, built to be compared before any of them goes
into the SPA. They show today's machine models; none of this is deployed.

| Hall | Idea | Moving |
|---|---|---|
| `museum` | An aula with one daylit room per era (the plan in `spa/src/museum/plan.ts`) | Walk from machine to machine |
| `spiral` | One ramp winding up a round tower at night | Glide along the ramp, or fly across the void |
| `house` | A doll's house with its front wall removed | Lean in: house, room, machine |

All light is computed once by Cycles and stored: large surfaces in a lightmap,
furniture and machines in their vertices. The page only multiplies colour by
light, so it runs on weak graphics hardware too.

```sh
scripts/dev/scene-v2-server.sh start 5250                 # the gallery with its machines
node blender/halls/export_exhibits.mjs exhibits.json      # machines as triangles + images
python3 blender/halls/make_textures.py out
node blender/halls/make_layout.mjs exhibits.json out      # where everything stands
blender -b --python blender/halls/pack_exhibits.py -- exhibits.json out
blender -b --python blender/halls/bake.py -- museum out --size 2048 --samples 32
blender/halls/assemble.sh out site                        # a folder to serve or publish
```

`bake.py` needs a Blender with OpenImageDenoise (the blender.org build has it,
the Ubuntu package does not). `halls.py` is where a hall's shape, materials and
lamps are written; `viewer/visits.js` is how one moves in it.

`concepts/` holds four looks for the `museum` hall as sketches, drawn by
`sketch.py`; see [concepts/README.md](concepts/README.md).
