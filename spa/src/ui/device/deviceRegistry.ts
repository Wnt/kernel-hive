// ============================================================================
//  deviceRegistry — which stations present as a DEVICE DRAWING
//  ---------------------------------------------------------------------------
//  Keyed by the station's keyboard family (keyboardProfiles.OS_FAMILY), not by
//  its id: a device drawing is a picture of the KEYBOARD a family shares, so a
//  second station on the same hardware (a 9500 beside the 9300) gets it by
//  joining the family. A family with a drawing replaces the station page's
//  letterboxed picture and toggleable on-screen keyboard with the drawing
//  (StreamView); every other station is untouched.
//
//  A station that is not a keyboard machine at all (the HP M477 printer: a
//  touch screen, three keys, doors and trays) has no keyboard family; it is
//  keyed by its station id, and brings a HARDWARE PORT for its parts.
// ============================================================================

import { OS_FAMILY, type Family } from '../keyboard/keyboardProfiles';
import type { DeviceDrawing, DeviceHardware } from './deviceTypes';
import { HPM477_DRAWING } from './hpm477/drawing';
import { createM477Hardware } from './hpm477/hardware';
import { NOKIA9300_DRAWING } from './nokia9300/drawing';
import { PALMPILOT_DRAWING } from './palmpilot/drawing';

const DRAWINGS: Partial<Record<Family, DeviceDrawing>> = {
  nokia9300: NOKIA9300_DRAWING,
};

const STATION_DRAWINGS = new Map<string, DeviceDrawing>([
  ['hpm477', HPM477_DRAWING],
  ['palmos', PALMPILOT_DRAWING],
]);

/** PROPOSAL: where the browser reaches a station's hardware port — a gated
 *  route on the hive's own origin with a per-endpoint allowlist, in front of
 *  the unit's front end API (which listens on loopback of the unit's host). */
const hardwareBase = (osId: string) => `/mfp/${osId}`;

const STATION_HARDWARE = new Map<string, (osId: string) => DeviceHardware>([
  ['hpm477', (osId) => createM477Hardware({ base: hardwareBase(osId) })],
]);

/** The device drawing this station presents as, or null for the default page. */
export function deviceDrawingFor(osId: string): DeviceDrawing | null {
  const family = OS_FAMILY[osId];
  return STATION_DRAWINGS.get(osId) ?? ((family && DRAWINGS[family]) || null);
}

/** The hardware port behind this station's drawn parts, or null when its
 *  drawing has none (keys only). One port per call: the caller keeps it. */
export function deviceHardwareFor(osId: string): DeviceHardware | null {
  return STATION_HARDWARE.get(osId)?.(osId) ?? null;
}
