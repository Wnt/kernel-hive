// GENERATED shard 4/4 of ASSEMBLIES_BY_TILE — rows in registry lineup order, written by
// scripts/dev/spa-scene-rows.py (the index is ./assembliesByTile.ts). Edit a ROW here if you must;
// never the layout, and never add a row by hand — the rebuild places it.
import type { Assembly } from './machines';

export const ASSEMBLIES_BY_TILE_4 = {
  svi728: {
    kind: 'homeMicro', body: 'pizzaBoxC', monitor: 'homeCrtB',
  },
  svi738: {
    kind: 'homeMicro', body: 'pizzaBoxC', monitor: 'homeCrtE',
  },
  symbos: {
    kind: 'pizzaBox', body: 'pizzaBoxB', monitor: 'homeCrtD',
    mouse: 'paramMouseA',
  },
  // A second breadbin C64 on a different CRT, and no mouse: at the BASIC
  // prompt the machine is keyboard-only (the c64 scene keeps GEOS's mouse).
  c64basic: {
    kind: 'homeMicro', body: 'c64A', monitor: 'homeCrtB',
  },
  // hpm477: PROVISIONAL — the hall has no printer mesh. A flat case with a
  // small LCD on it is the nearest silhouette (a desktop laser MFP and its
  // panel); the station is hidden, so the hall does not draw it yet. The
  // device drawing (spa/src/ui/device/hpm477/) is the station's real picture.
  hpm477: { kind: 'pizzaBox', body: 'pizzaBoxA', monitor: 'lcdC' },
  olo: {
    kind: 'towerSetup', body: 'modernMini', monitor: 'lcdC',
    keyboard: 'keyboardG', mouse: 'paramMouseE',
  },
} as const satisfies Record<string, Assembly>;
