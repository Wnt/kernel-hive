// ============================================================================
//  SCENE V2 — project-original parametric machine models
//  ---------------------------------------------------------------------------
//  Each entry declares its real-world target size; NormalizedModel measures
//  the file's actual bounds at load and rescales/grounds it, so authoring
//  scale never matters.
// ============================================================================

export interface MachineModel {
  url: string;
  /** Real-world height in meters the model gets scaled to. */
  targetH: number;
  /** When set, scale by WIDTH instead (flat things: keyboards, mice, cases). */
  targetW?: number;
  /**
   * Documented body width represented by targetW when cables, docks, mounting
   * ears, or detached peripherals make the complete GLB bounds wider.
   */
  sourceW?: number;
  /** Extra yaw (radians) if the model's "front" isn't -Z…+Z aligned. */
  yaw?: number;
  /** True when the file already includes monitor+case+peripherals. */
  combo?: boolean;
  /**
   * Viewable glass in normalized-model space. The plane faces +Z; rot tilts
   * it around local X (radians). Values include the model's yaw/scale/ground
   * transform, so screen placement never depends on source authoring units.
   */
  screen?: {
    center: [number, number, number];
    size: [number, number];
    rot?: number;
    /** Local-normal offset from a curved glass panel's rim to its apex. */
    surfaceOffset?: number;
  };
}

const BASE = '/assets/models/v2';

export const MODELS = {
  c64A: {
    url: `${BASE}/param/c64-a.glb`, targetH: 0.075, targetW: 0.404,
  },
  amigaA: {
    url: `${BASE}/param/amiga-a.glb`, targetH: 0.065, targetW: 0.47,
  },
  eightBitWedgeA: {
    url: `${BASE}/param/8bitwedge-a.glb`, targetH: 0.076, targetW: 0.4,
  },
  homeCrtA: {
    url: `${BASE}/param/homecrt-a.glb`, targetH: 0.32,
    screen: {
      center: [0, 0.172, 0.144], size: [0.264, 0.198], surfaceOffset: 0.016,
    },
  },
  homeCrtB: {
    url: `${BASE}/param/homecrt-b.glb`, targetH: 0.324,
    screen: {
      center: [-0.022, 0.19, 0.158], size: [0.25, 0.188], surfaceOffset: 0.016,
    },
  },
  homeCrtC: {
    url: `${BASE}/param/homecrt-c.glb`, targetH: 0.307,
    screen: {
      center: [-0.01, 0.172, 0.088], size: [0.236, 0.177], surfaceOffset: 0.026,
    },
  },
  homeCrtD: {
    url: `${BASE}/param/homecrt-d.glb`, targetH: 0.27,
    screen: {
      center: [-0.018, 0.145, 0.111], size: [0.25, 0.188], surfaceOffset: 0.019,
    },
  },
  homeCrtE: {
    url: `${BASE}/param/homecrt-e.glb`, targetH: 0.34,
    screen: {
      center: [-0.01, 0.205, 0.129], size: [0.274, 0.206], surfaceOffset: 0.014,
    },
  },
  lcdA: {
    url: `${BASE}/param/lcd-a.glb`, targetH: 0.3467,
    screen: { center: [0, 0.205, 0.067], size: [0.304, 0.228] },
  },
  lcdB: {
    url: `${BASE}/param/lcd-b.glb`, targetH: 0.398,
    screen: { center: [0, 0.245, 0.026], size: [0.527, 0.297] },
  },
  lcdC: {
    url: `${BASE}/param/lcd-c.glb`, targetH: 0.384,
    screen: { center: [0, 0.227, 0.051], size: [0.338, 0.27] },
  },
  compactA: {
    url: `${BASE}/param/compact-a.glb`, targetH: 0.296,
    screen: {
      center: [0, 0.194, 0.115], size: [0.18, 0.135], surfaceOffset: 0.018,
    },
  },
  keyboardA: { url: `${BASE}/param/keyboard-a.glb`, targetH: 0.04, targetW: 0.46 },
  keyboardB: { url: `${BASE}/param/keyboard-b.glb`, targetH: 0.044, targetW: 0.466 },
  keyboardD: { url: `${BASE}/param/keyboard-d.glb`, targetH: 0.038, targetW: 0.485 },
  keyboardE: { url: `${BASE}/param/keyboard-e.glb`, targetH: 0.025, targetW: 0.458 },
  keyboardF: { url: `${BASE}/param/keyboard-f.glb`, targetH: 0.024, targetW: 0.442 },
  keyboardG: { url: `${BASE}/param/keyboard-g.glb`, targetH: 0.016, targetW: 0.279 },
  keyboardH: { url: `${BASE}/param/keyboard-h.glb`, targetH: 0.044, targetW: 0.51 },
  towerA: { url: `${BASE}/param/tower-a.glb`, targetH: 0.38 },
  paramTower: { url: `${BASE}/param/tower-b.glb`, targetH: 0.42 },
  towerC: { url: `${BASE}/param/tower-c.glb`, targetH: 0.48 },
  towerD: { url: `${BASE}/param/tower-d.glb`, targetH: 0.491 },
  towerE: { url: `${BASE}/param/tower-e.glb`, targetH: 0.377 },
  crtA: {
    url: `${BASE}/param/crt-a.glb`, targetH: 0.305,
    screen: {
      center: [0, 0.1855, 0.1615], size: [0.244, 0.183], surfaceOffset: 0.01,
    },
  },
  paramCrt: {
    url: `${BASE}/param/crt-b.glb`, targetH: 0.325,
    screen: {
      center: [0, 0.2027, 0.1649], size: [0.2581, 0.1936], surfaceOffset: 0.009,
    },
  },
  crtC: {
    url: `${BASE}/param/crt-c.glb`, targetH: 0.343,
    screen: {
      center: [0, 0.2132, 0.1778], size: [0.2721, 0.2036], surfaceOffset: 0.007,
    },
  },
  crtD: {
    url: `${BASE}/param/crt-d.glb`, targetH: 0.28,
    screen: {
      center: [-0.025, 0.157, 0.122], size: [0.244, 0.183], surfaceOffset: 0.03,
    },
  },
  crtE: {
    url: `${BASE}/param/crt-e.glb`, targetH: 0.426,
    screen: {
      center: [0, 0.258, 0.174], size: [0.32, 0.24], surfaceOffset: 0.027,
    },
  },
  // The only PORTRAIT tube in the kit: the Xerox Alto's page display. Its
  // viewable area is derived rather than chosen — 606 x 808 pixels at roughly
  // 72 dots to the inch is 8.5 x 11 inches, a sheet of paper standing up.
  crtF: {
    url: `${BASE}/param/crt-f.glb`, targetH: 0.532,
    screen: {
      center: [0, 0.305, 0.2155], size: [0.216, 0.279], surfaceOffset: 0.008,
    },
  },
  paramKeyboard: { url: `${BASE}/param/keyboard-c.glb`, targetH: 0.048, targetW: 0.492 },
  pizzaBoxA: { url: `${BASE}/param/pizzabox-a.glb`, targetH: 0.147, targetW: 0.5 },
  pizzaBoxB: { url: `${BASE}/param/pizzabox-b.glb`, targetH: 0.074, targetW: 0.31 },
  pizzaBoxC: { url: `${BASE}/param/pizzabox-c.glb`, targetH: 0.071, targetW: 0.409 },
  pizzaBoxD: { url: `${BASE}/param/pizzabox-d.glb`, targetH: 0.115, targetW: 0.36 },
  pizzaBoxE: { url: `${BASE}/param/pizzabox-e.glb`, targetH: 0.09, targetW: 0.318 },
  pizzaBoxF: { url: `${BASE}/param/pizzabox-f.glb`, targetH: 0.128, targetW: 0.45 },
  terminalA: {
    url: `${BASE}/param/terminal-a.glb`, targetH: 0.362, targetW: 0.4572, sourceW: 0.4572,
    screen: {
      center: [-0.026, 0.22, 0.0206], size: [0.292, 0.219], surfaceOffset: 0.008,
    },
  },
  terminalB: {
    url: `${BASE}/param/terminal-b.glb`, targetH: 0.283, targetW: 0.333, sourceW: 0.333,
    screen: {
      center: [0, 0.221, 0.0555],
      size: [0.232, 0.174],
      rot: -0.0698,
      surfaceOffset: 0.008,
    },
  },
  terminalC: {
    url: `${BASE}/param/terminal-c.glb`, targetH: 0.32, targetW: 0.36, sourceW: 0.36,
    screen: {
      center: [0, 0.2052, 0.0918],
      size: [0.235, 0.15],
      rot: -0.2269,
      surfaceOffset: 0.007,
    },
  },
  paramMouseA: {
    url: `${BASE}/param/mouse-a.glb`, targetH: 0.04, targetW: 0.063, sourceW: 0.063, yaw: Math.PI,
  },
  paramMouseB: {
    url: `${BASE}/param/mouse-b.glb`, targetH: 0.038, targetW: 0.06, sourceW: 0.06, yaw: Math.PI,
  },
  paramMouseC: {
    url: `${BASE}/param/mouse-c.glb`, targetH: 0.0345, targetW: 0.07, sourceW: 0.07, yaw: Math.PI,
  },
  paramMouseD: {
    url: `${BASE}/param/mouse-d.glb`, targetH: 0.039, targetW: 0.068, sourceW: 0.068, yaw: Math.PI,
  },
  paramMouseE: {
    url: `${BASE}/param/mouse-e.glb`, targetH: 0.038, targetW: 0.062, sourceW: 0.062, yaw: Math.PI,
  },
  paramMouseF: {
    url: `${BASE}/param/mouse-f.glb`, targetH: 0.022, targetW: 0.057, sourceW: 0.057, yaw: Math.PI,
  },
  paramMouseG: {
    url: `${BASE}/param/mouse-g.glb`, targetH: 0.05, targetW: 0.08, sourceW: 0.08, yaw: Math.PI,
  },
  phoneA: {
    url: `${BASE}/param/phone-a.glb`, targetH: 0.1177, targetW: 0.0605, sourceW: 0.0605,
    screen: { center: [0, 0.1069, 0.0018], size: [0.0404, 0.0544], rot: -0.3491 },
  },
  phoneB: {
    url: `${BASE}/param/phone-b.glb`, targetH: 0.1379, targetW: 0.0692, sourceW: 0.0692,
    screen: { center: [0, 0.0961, 0.0042], size: [0.0596, 0.1124], rot: -0.4189 },
  },
  phoneC: {
    url: `${BASE}/param/phone-c.glb`, targetH: 0.14, targetW: 0.079, sourceW: 0.079,
    screen: { center: [-0.0023, 0.0908, 0.0048], size: [0.0584, 0.1024], rot: -0.3491 },
  },
  // PalmPilot-class PDA. No PDA mesh was authored for the hall, so this is the
  // phone-a handheld shell at the PalmPilot Professional's own height (119.4 mm
  // vs phone-a's 117.7), scaled uniformly so the proven body geometry is not
  // distorted, with the screen rectangle carried through that same 1.0144x and
  // its height nudged to the exhibit's exact 160:220 surface ratio. A distinct
  // ModelKey (not a reuse of phoneA) because machines.test.ts requires every
  // tile's body|monitor|keyboard|mouse signature to be unique.
  palmPda: {
    url: `${BASE}/param/phone-a.glb`, targetH: 0.1194, targetW: 0.0614, sourceW: 0.0605,
    screen: { center: [0, 0.1085, 0.0018], size: [0.0410, 0.0564], rot: -0.3491 },
  },
  // Google Pixel 3 (android): the phone-b slab at the Pixel's own height
  // (145.6 mm vs 137.9), scaled uniformly with its screen rectangle, until a
  // dedicated model lands. A distinct ModelKey for the same reason as palmPda:
  // sailfishos already holds phoneB's signature.
  pixelPhone: {
    url: `${BASE}/param/phone-b.glb`, targetH: 0.1456, targetW: 0.0731, sourceW: 0.0692,
    screen: { center: [0, 0.1015, 0.0044], size: [0.0629, 0.1187], rot: -0.4189 },
  },
  modernTower: { url: `${BASE}/param/modern-a.glb`, targetH: 0.46 },
  modernMini: { url: `${BASE}/param/modern-b.glb`, targetH: 0.042, targetW: 0.18 },
  industrialBox: {
    url: `${BASE}/param/modern-c.glb`, targetH: 0.0675, targetW: 0.22, sourceW: 0.22,
  },
  modernD: { url: `${BASE}/param/modern-d.glb`, targetH: 0.46 },
  atariSt: { url: `${BASE}/param/atarist.glb`, targetH: 0.06, targetW: 0.47 },
  amstradCpc: { url: `${BASE}/param/amstradcpc.glb`, targetH: 0.06, targetW: 0.53 },
  acornA3000: { url: `${BASE}/param/acorn.glb`, targetH: 0.064, targetW: 0.49 },
  officeChairA: { url: `${BASE}/param/props-office-chair-a.glb`, targetH: 0.899 },
  officeChairB: { url: `${BASE}/param/props-office-chair-b.glb`, targetH: 0.899 },
  chairTubularRed: {
    url: `${BASE}/param/props-chair-tubular-red.glb`, targetH: 0.82,
  },
  chairPlywoodOrange: {
    url: `${BASE}/param/props-chair-plywood-orange.glb`, targetH: 0.79,
  },
  chairTaskBlue: {
    url: `${BASE}/param/props-chair-task-blue.glb`, targetH: 0.88,
  },
  deskPedestalWood: {
    url: `${BASE}/param/props-desk-pedestal-wood.glb`, targetH: 0.72,
  },
  cableRun: {
    url: `${BASE}/param/props-cable-run.glb`, targetH: 0.76,
  },
  shelfUnit: {
    url: `${BASE}/param/props-shelf-unit.glb`, targetH: 1.899,
  },
  deskClutter: {
    url: `${BASE}/param/props-desk-clutter.glb`,
    targetH: 0.117, targetW: 0.39, sourceW: 0.39,
  },
} satisfies Record<string, MachineModel>;

export type ModelKey = keyof typeof MODELS;

// Phones retain their authored real-world dimensions in MODELS. The repairable
// phoneC handset needs a larger museum-display dock presentation to read from
// the rail and in the diagnostic lineup.
export const PHONE_DOCK_DISPLAY_SCALE: Partial<Record<ModelKey, number>> = {
  phoneC: 1.65,
};

export const MONITOR_MODEL_KEYS = [
  'homeCrtA', 'homeCrtB', 'homeCrtC', 'homeCrtD', 'homeCrtE',
  'lcdA', 'lcdB', 'lcdC', 'compactA',
  'crtA', 'paramCrt', 'crtC', 'crtD', 'crtE',
  'terminalA', 'terminalB', 'terminalC',
] as const satisfies readonly ModelKey[];

// Assembly archetypes: which parts sit on the desk and where.
type AssemblyKind =
  | 'combo' // a single all-inclusive set model
  | 'allInOne' // compact machine + keyboard + mouse
  | 'pizzaBox' // flat case with monitor on top + keyboard + mouse
  | 'towerSetup' // tower beside/under the desk + monitor + keyboard + mouse
  | 'homeMicro' // flat home computer with a CRT behind it on the desk
  | 'terminal' // one terminal GLB, including its own keyboard when detached
  | 'phoneDock' // one handset GLB with its integrated museum dock
  | 'industrial' // small embedded host beside a conventional monitor
  | 'covered'; // dust-covered placeholder (kept as authentic dressing)

export interface Assembly {
  kind: AssemblyKind;
  combo?: ModelKey;
  body?: ModelKey; // all-in-one machine / flat case / tower
  monitor?: ModelKey;
  keyboard?: ModelKey;
  mouse?: ModelKey;
}

// ASSEMBLIES_BY_TILE: split out to assembliesByTile.ts (ts-src 600-line hard
// cap; also removes a recurring per-tile-branch merge hazard — see there).
import { ASSEMBLIES_BY_TILE } from './assembliesByTile';
export { ASSEMBLIES_BY_TILE };

export function assemblyForTile(tileId: string): Assembly {
  return ASSEMBLIES_BY_TILE[tileId as keyof typeof ASSEMBLIES_BY_TILE] ?? { kind: 'covered' };
}

export function hasIntegratedKeyboard(assembly: Assembly): boolean {
  return assembly.kind === 'combo'
    || assembly.kind === 'homeMicro'
    || assembly.kind === 'terminal';
}
