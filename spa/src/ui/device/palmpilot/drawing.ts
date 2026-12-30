// ============================================================================
//  palmpilot/drawing — the PalmPilot Professional as a device drawing
//  ---------------------------------------------------------------------------
//  Geometry in tenths of a millimetre, from the measured 3D model
//  (blender/hq/machines/palm/unit.py): x from the case's left edge, y down
//  from its top. The picture is the station's whole 160x220 surface at one dot
//  pitch of 0.355 mm: the LCD is its upper 160 rows, and the 60 below are the
//  pen's printed strip, which carries no picture on the real machine either.
//  That print (`over`) lies on top of the picture and lets the pointer
//  through, so Applications, Menu, Calculator and Find are pen taps.
//
//  Keysyms: the four application buttons are F1-F4, the scroll buttons the
//  Up and Down arrows and power F8 — stations/palmos/palmos.keymap turns their
//  scancodes into the driver's own buttons. The HotSync button, F9, is on the
//  cradle that the PalmPilot stands in.
// ============================================================================

import type { DeviceDrawing, DeviceKey } from '../deviceTypes';
import { ART, BUTTON_Z, CRADLE, GLASS, H, mm, SYNC, W } from './geometry';
import { Outline } from './Outline';

const DOT = 0.355;
const [MID_X, MID_Z] = [1.24, 67.05];
const SCREEN = mm(MID_X - 80 * DOT, MID_Z - 110 * DOT, MID_X + 80 * DOT, MID_Z + 110 * DOT);
/** The print is a little larger than the opening of the case, which hides its rim. */
const PRINT = mm(-30.9, 25.2, 33.3, 49.3);

const ROUND = 5;
const round = (id: string, x: number, keysym: number, hint: string, code: string): DeviceKey => ({
  id, kind: 'key', keysym, hint, codes: [code], cap: 'none',
  box: mm(x - ROUND, BUTTON_Z - ROUND, x + ROUND, BUTTON_Z + ROUND),
});

const KEYS: DeviceKey[] = [
  round('date', -25.9, 0xffbe, 'Date Book', 'F1'),
  round('phone', -12.1, 0xffbf, 'Address Book', 'F2'),
  round('todo', 14, 0xffc0, 'To Do List', 'F3'),
  round('memo', 27.9, 0xffc1, 'Memo Pad', 'F4'),
  { id: 'up', kind: 'key', keysym: 0xff52, hint: 'Scroll up', codes: ['ArrowUp'], cap: 'none', box: mm(-4.4, 12.6, 6.2, 18.6) },
  { id: 'down', kind: 'key', keysym: 0xff54, hint: 'Scroll down', codes: ['ArrowDown'], cap: 'none', box: mm(-4.4, 5.7, 6.2, 11.7) },
  { id: 'power', kind: 'key', keysym: 0xffc5, hint: 'Power', codes: ['F8'], cap: 'none', box: mm(-40, 9.2, -33.4, 19.2) },
  {
    id: 'hotsync', kind: 'key', keysym: 0xffc6, hint: 'HotSync: exchange with the PC', codes: ['F9'], cap: 'none',
    box: { x: SYNC.x - SYNC.r, y: SYNC.y - SYNC.r, w: 2 * SYNC.r, h: 2 * SYNC.r },
  },
];

export const PALMPILOT_DRAWING: DeviceDrawing = {
  id: 'palmpilot-professional',
  name: 'PalmPilot Professional',
  viewBox: { w: W, h: H + CRADLE },
  touch: 'stream',
  buttons: true,
  screenPixels: { w: 160, h: 220 },
  screen: SCREEN,
  screenGround: '#bdbdaa',
  over: { src: `${ART}/silk.webp`, box: PRINT, within: GLASS },
  keys: KEYS,
  mods: {},
  Outline,
};
