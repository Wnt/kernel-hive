// Where things lie on the M477 outline, in its own coordinates: the views of
// the model's "wide" layout, and the front view's small copy of the control
// panel, where the page puts the live screen and the three panel keys.
import type { Box } from '../deviceTypes';
import model from './m477.json';

/** Where each view lies in the outline's coordinates (the model's "wide" layout).
 *  The page shows one view at a time, as a region of that one outline. */
export const LAYOUT = model.layouts.wide;
type ViewName = keyof typeof LAYOUT.place;
export const viewBox = (view: ViewName): Box => ({
  ...LAYOUT.place[view], w: model.views[view].w, h: model.views[view].h,
});

export const placed = (view: string, b: Box): Box => {
  const at = LAYOUT.place[view as ViewName];
  return { x: at.x + b.x, y: at.y + b.y, w: b.w, h: b.h };
};

/** The front view's small copy of the control panel is the export's own:
 *  `screenMini.box` is the 480:272 screen in front-view units (the matrix is
 *  one uniform scale), `mini-key-*` are the three keys and `panelCloseUp` the
 *  crop, all in front-view units, ungrown. */
const MINI = model.screenMini;

/** The page draws that panel assembly (the export's `front-panel` group) TWICE
 *  its size — a stylised exaggeration, so the live screen can be read without
 *  leaving the printer (operator, 2026-12-20). It grows about the middle of
 *  its right edge: out to the left, into space no part of the printer uses,
 *  and over the scanner's left end above and the body's top below. */
export const PANEL_SCALE = 2;
const PANEL_ANCHOR = { x: 273, y: 235 };
const grow = (b: Box): Box => ({
  x: PANEL_ANCHOR.x + PANEL_SCALE * (b.x - PANEL_ANCHOR.x),
  y: PANEL_ANCHOR.y + PANEL_SCALE * (b.y - PANEL_ANCHOR.y),
  w: PANEL_SCALE * b.w, h: PANEL_SCALE * b.h,
});
const GROW_TRANSFORM =
  `translate(${PANEL_ANCHOR.x} ${PANEL_ANCHOR.y}) scale(${PANEL_SCALE}) translate(${-PANEL_ANCHOR.x} ${-PANEL_ANCHOR.y})`;

/** A box of the front view's own (small) panel -> the same thing on the grown panel, placed. */
export const onFrontPanel = (b: Box): Box => placed('front', grow(b));
/** The SVG transform that draws the front view's own panel assembly grown. */
export const PANEL_ASSEMBLY_TRANSFORM = (() => {
  const at = LAYOUT.place.front;
  return `translate(${at.x} ${at.y}) ${GROW_TRANSFORM}`;
})();
/** The live screen on the front view: the export's screenMini.box, grown with
 *  the panel. Exactly 480:272 (the export's matrix is uniform). */
export const FRONT_SCREEN: Box = onFrontPanel(MINI.box);

/** The grown assembly's box (the export's front-panel group spans x 16..273,
 *  y 139..332 of the front view), placed. */
export const PANEL_BOX: Box = placed('front', grow({ x: 16, y: 139, w: 257, h: 193 }));

/** The close-up of the front view: the export's panelCloseUp crop (the panel
 *  with a 6 % margin), grown with the panel. */
export const PANEL_CLOSE_UP: Box = onFrontPanel(model.panelCloseUp.box);

/** The Front view: the front of the printer, widened to the left for the grown
 *  panel and its close-up crop. */
export const FRONT_REGION: Box = (() => {
  const front = viewBox('front');
  const left = Math.min(front.x, PANEL_BOX.x - 10, PANEL_CLOSE_UP.x);
  return { x: left, y: front.y, w: front.x + front.w - left, h: front.h };
})();
