// The HP Color LaserJet Pro MFP M477fdw as a device drawing (see deviceTypes.ts),
// in three views: the printer from the front with the live touch screen in its
// own drawn panel, the back, and the "Printer service" page. Geometry, parts
// and calls come from m477.json, which the emulator project exports together
// with the outline (Outline.tsx) — the drawing's own page there is built from
// the same two files. What the export has no data for (the panel keys and the
// live screen ON the front view) is composed here from the model's screenMini
// matrix, and drawn by M477Outline.tsx.
import type { DeviceDrawing, DevicePart, DeviceView } from '../deviceTypes';
import { FRONT_SCREEN, LAYOUT, onFrontPanel, PANEL_CLOSE_UP, placed, viewBox } from './geometry';
import model from './m477.json';
import { M477Outline } from './M477Outline';
import { PrintedPagesButton } from './PrintedPagesButton';
import { ServicePanel } from './ServicePanel';
import { SheetViewer } from './SheetViewer';

export const M477_VIEWS: DeviceView[] = [
  { id: 'front', label: 'Front', box: viewBox('front'), screen: true, zoom: { label: 'Panel close-up', box: PANEL_CLOSE_UP } },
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
// three panel keys are drawn on the panel view; the page has no panel view, so
// they sit on the front view's panel (onFrontPanel), which lies over the
// output bin: painted after it, they win there.
const isKey = (c: { kind: string }) => c.kind === 'key';
const PARTS: DevicePart[] = model.controls
  .filter((c) => c.kind !== 'screen')
  // A part that lies over another (model "over": the power button on the front
  // door's hit box, a stuck sheet in the open door; the panel keys on the bin)
  // must be painted after it, or the door would cover it. Stable: the rest keep
  // the model's order.
  .sort((a, b) => Number(!!(a as { over?: string[] }).over || isKey(a)) - Number(!!(b as { over?: string[] }).over || isKey(b)))
  .map((c) => ({
    id: c.id,
    attention: (model.attention as Record<string, string>)[c.id],
    states: c.states.map((s) => ({
      when: m477Offer(s.when, s.call),
      box: isKey(c) ? onFrontPanel(s.box) : placed(c.view, s.box),
      label: isKey(c) ? `${s.label} key` : s.label,
      action: { call: s.call, body: s.body as Record<string, unknown> },
    })),
  }));

/** Parts the page lays over another, beyond the model's own "over" list. */
export const M477_OVER: Record<string, string[]> = { 'key-back': ['bin'], 'key-home': ['bin'], 'key-help': ['bin'] };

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
  Tools: PrintedPagesButton,
  Overlay: SheetViewer,
  Outline: M477Outline,
};
