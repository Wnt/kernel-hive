// The HP Color LaserJet Pro MFP M477fdw as a device drawing (see deviceTypes.ts):
// the control panel with the live touch screen, the whole printer from the
// front, and the back. Geometry, parts and calls come from m477.json, which the
// emulator project exports together with the outline (Outline.tsx) — the
// drawing's own page there is built from the same two files.
import type { Box, DeviceDrawing, DevicePart } from '../deviceTypes';
import model from './m477.json';
import { HpM477Outline } from './Outline';
import { ServicePanel } from './ServicePanel';
import { SheetViewer } from './SheetViewer';

/** The drawing's three views laid side by side (the model's "wide" layout). */
const LAYOUT = model.layouts.wide;
type View = keyof typeof LAYOUT.place;

const placed = (view: string, b: Box): Box => {
  const at = LAYOUT.place[view as View];
  return { x: at.x + b.x, y: at.y + b.y, w: b.w, h: b.h };
};

/** A call that only acts on a running unit (model.api[call].needs) is offered
 *  only then: the part's state flag AND the call's flag must hold. The port
 *  publishes the conjunction under this name. */
export const m477Offer = (when: string, call: string): string => {
  const needs = (model.api as Record<string, { needs?: string }>)[call]?.needs;
  return needs ? `${when}&${needs}` : when;
};

// Every hardware part a visitor may handle — all of them, the power button
// included: the model's role "admin" on it is the emulator project's own split,
// reversed here by the operator's decision of 2026-12-20 (every feature of the
// printer is open to every invited visitor). The touch screen is the live
// picture itself (pointer input goes to the guest like any station's).
const PARTS: DevicePart[] = model.controls
  .filter((c) => c.kind !== 'screen')
  // A part that lies over another (model "over": the power button on the front
  // door's hit box, a stuck sheet in the open door) must be painted after it,
  // or the door would cover it. Stable: the rest keep the model's order.
  .sort((a, b) => Number(!!(a as { over?: string[] }).over) - Number(!!(b as { over?: string[] }).over))
  .map((c) => ({
    id: c.id,
    attention: (model.attention as Record<string, string>)[c.id],
    states: c.states.map((s) => ({
      when: m477Offer(s.when, s.call),
      box: placed(c.view, s.box),
      label: s.label,
      action: { call: s.call, body: s.body as Record<string, unknown> },
    })),
  }));

export const HPM477_DRAWING: DeviceDrawing = {
  id: 'hpm477',
  name: model.name,
  // The panel is an absolute pointer of the emulator (hp-neptune-panel
  // abs-input): a tap or drag on the screen rides the stream's own pointer.
  touch: 'stream',
  // Ready is not usable yet: for about a minute after it the firmware is
  // still computing and a touch takes seconds. The front end's
  // `/api/state.responsive` says when it keeps up (hardware.ts).
  screenReady: { flag: 'panelResponsive', starting: 'panelStarting', label: 'Starting…' },
  screenPixels: model.screen.pixels,
  viewBox: { w: LAYOUT.w, h: LAYOUT.h },
  // The 4.3-inch touch screen: 480 x 272 pixels, drawn at exactly that aspect.
  screen: placed(model.screen.view, model.screen),
  // No keyboard: the three panel keys are parts (call "key"), not keysyms.
  keys: [],
  mods: {},
  parts: PARTS,
  Service: ServicePanel,
  Overlay: SheetViewer,
  Outline: HpM477Outline,
};
