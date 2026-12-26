// palmpilot/geometry — the case of the PalmPilot in tenths of a millimetre (drawing.ts).

import type { Box } from '../deviceTypes';

export const W = 800;
export const H = 1192;
/** What shows of the HotSync cradle below the case. */
export const CRADLE = 150;
export const ART = '/assets/palmpilot';

/** A box from the model's millimetres: x from the middle, z up from the bottom. */
export const mm = (x0: number, z0: number, x1: number, z1: number): Box => ({
  x: 400 + x0 * 10, y: H - z1 * 10, w: (x1 - x0) * 10, h: (z1 - z0) * 10,
});

export const GLASS = mm(-29.7, 26.1, 32, 109.7);
export const BUTTON_Z = 14.2;
/** The cradle's HotSync button: its middle in the drawing, and half its width. */
export const SYNC = { x: 682, y: H + 70, r: 42 };
