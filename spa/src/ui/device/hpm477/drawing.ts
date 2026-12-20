// The HP Color LaserJet Pro MFP M477fdw as a device drawing (see deviceTypes.ts),
// in three views: the printer from the front with the live touch screen in its
// own drawn panel, the back, and the "Printer service" page. Geometry, parts
// and calls come from m477.json, which the emulator project exports together
// with the outline (Outline.tsx) — the drawing's own page there is built from
// the same two files. The one thing composed here is the page's own 2x growth
// of the front view's panel (geometry.ts), applied to the export's boxes
// (screenMini.box, mini-key-*, panelCloseUp) and drawn by M477Outline.tsx.
import type { Box, DeviceDrawing, DevicePart, DeviceView } from '../deviceTypes';
import { FRONT_REGION, FRONT_SCREEN, LAYOUT, onFrontPanel, PANEL_BOX, PANEL_CLOSE_UP, placed, viewBox } from './geometry';
import model from './m477.json';
import { M477Outline } from './M477Outline';
import { ServicePanel } from './ServicePanel';
import { M477Overlay } from './Overlay';
import { M477Tools } from './Tools';

export const M477_VIEWS: DeviceView[] = [
  { id: 'front', label: 'Front', box: FRONT_REGION, screen: true, zoom: { label: 'Panel close-up', box: PANEL_CLOSE_UP } },
  { id: 'back', label: 'Back', box: viewBox('rear') },
  { id: 'service', label: 'Service' },
];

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
// picture itself (pointer input goes to the guest like any station's). The
// three panel keys are the export's mini-key-* controls on the front view's
// own panel, grown with it (onFrontPanel); the panel view's key-* controls
// have no place on a page without a panel view. The grown panel
// lies over the left end of the output bin and of the raised lid: what of a
// part's box it covers is not that part's any more (underPanel).
const isKey = (c: { kind: string }) => c.kind === 'key';
const underPanel = (b: Box): Box => {
  const right = PANEL_BOX.x + PANEL_BOX.w;
  const covered = b.x < right && b.y < PANEL_BOX.y + PANEL_BOX.h && PANEL_BOX.y < b.y + b.h;
  return covered && b.x + b.w > right ? { ...b, x: right, w: b.x + b.w - right } : b;
};
const PARTS: DevicePart[] = model.controls
  .filter((c) => c.kind !== 'screen' && c.view !== 'panel')
  // A part that lies over another (model "over": the power button on the front
  // door's hit box, a stuck sheet in the open door) must be painted after it,
  // or the door would cover it. Stable: the rest keep the model's order.
  .sort((a, b) => Number(!!(a as { over?: string[] }).over) - Number(!!(b as { over?: string[] }).over))
  .map((c) => ({
    id: c.id,
    // the model's front and panel parts are the page's Front view; its rear, the Back
    view: c.view === 'rear' ? 'back' : 'front',
    attention: (model.attention as Record<string, string>)[c.id],
    states: c.states.map((s) => ({
      when: m477Offer(s.when, s.call),
      box: isKey(c) ? onFrontPanel(s.box) : c.view === 'front' ? underPanel(placed(c.view, s.box)) : placed(c.view, s.box),
      label: isKey(c) ? `${s.label} key` : s.label,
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
  // The 4.3-inch touch screen: 480 x 272 pixels, on the front view's panel.
  screen: FRONT_SCREEN,
  views: M477_VIEWS,
  // No keyboard: the three panel keys are parts (call "key"), not keysyms.
  keys: [],
  mods: {},
  parts: PARTS,
  Service: ServicePanel,
  Tools: M477Tools,
  Overlay: M477Overlay,
  Outline: M477Outline,
};
