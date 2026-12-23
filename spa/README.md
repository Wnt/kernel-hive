# spa/ — The Kernel Hive (web app)

The React SPA of the OS gallery: a browsable "living computer museum" where each
exhibit is a retro/exotic OS you can watch and remote-control live. Streams come
from the Rust `streamhost` daemon (one instance per QEMU tile on the lab box)
over WebTransport and are decoded in-browser with WebCodecs. The legacy neko
transport has been removed. Browsers without WebCodecs retain the streamhost
platform WebRTC fallback in `src/three/webRtcFallbackClient.ts`.

Stack: Vite + React + TypeScript, three.js for the 3D museum, zustand
for state.

## Routes

- `/` — the walkable 3D museum (`src/museum/`), for every visitor: an entrance
  hall and a room for each era, a guided tour from machine to machine, and the
  machines used where they stand. Visitors with access to the shared stations
  get those, live; the others get a clone of the walk-in machines
  (`WalkinSeat.tsx`) and the stills of the rest. Its models are not in git: see
  [`blender/halls/README.md`](../blender/halls/README.md). `/museum` redirects here.
- `/grid` — the 2D collection (`src/ui/grid/GridView.tsx`); click a card to open a
  live `StreamView` with full keyboard/mouse control. A stranger gets the landing
  page (`src/landing/`) above it. A browser that cannot draw the museum comes here.
- `/os/:osId` — direct link to one tile's stream.

Rename the museum via `MUSEUM_NAME` in `src/config.ts` — it flows through the
whole UI.

## Develop / build

Prerequisite: Node.js with npm. The repository does not declare an `engines`
range; the fresh-clone path was verified with Node 22 and npm 10.

```bash
cd spa
npm ci
npm run dev        # Vite dev server on :5173
npm run lint       # ESLint (flat config, zero warnings tolerated)
npm run build      # tsc -b && vite build -> dist/
```

`predev`/`prebuild` run `scripts/ensure-credentials.mjs`, which copies
`src/data/credentials.example.ts` → `src/data/credentials.ts` if it is missing,
so a fresh clone builds out of the box. The real `credentials.ts` (per-OS VM
login hints shown by the password panel) is **gitignored — never commit it**;
provide it locally or ship the example placeholders.

The deployed bundle is served by `scripts/serve/osgallery-https-server.py` on
the lab box (`https://192.0.2.10:8443`).

## Data contract

The app consumes a manifest of VMs, fetched at runtime from
`/gallery-manifest.json` (rendered from `registry/stations/*.json`; the dev server
renders it per request, see `vite.config.ts`). Nothing is bundled as a fallback:
a bundled copy could only be a stale second answer, so a failed fetch leaves the
lineup empty and logs it. Placard fields (era software, period browser, iconic
apps, blurb) ride in the same document; poster prose is a second runtime fetch
of `/poster-docs.json`.

## Art pipeline

The application icons and retained showcase-poster source art live under
`public/assets/generated/`; its README lists the exact files. The reproducible
bitmap pipeline (poster tone matching and favicon/luma-key export) is
`scripts/process-mj-assets.sh` (+ `scripts/process_mj_assets.py`), reading raw
Midjourney masters from `$MJ_OUTPUT_DIR` (default `spa/mj-output/`, gitignored).

## Testing

Live end-to-end suites (Playwright against the real lab box) live in
`tests/e2e-live/` at the repo root — they are integration tests, not CI tests.
