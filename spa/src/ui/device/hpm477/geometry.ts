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

/** The front view's small copy of the control panel: the model's screenMini
 *  matrix maps the panel's PIXELS (0..480 x 0..272, the screen's top left at
 *  model.screen x/y of the panel view) into the front view. */
const [MA, , , MD, ME, MF] = model.screenMini.matrix;
/** A box of the panel view -> the same thing on the front view's panel, placed. */
export const onFrontPanel = (b: Box): Box => placed('front', {
  x: ME + MA * (b.x - model.screen.x), y: MF + MD * (b.y - model.screen.y), w: MA * b.w, h: MD * b.h,
});
/** The SVG transform that draws panel-view geometry on the front view's panel. */
export const FRONT_PANEL_TRANSFORM = (() => {
  const at = LAYOUT.place.front;
  return `translate(${at.x} ${at.y}) matrix(${MA} 0 0 ${MD} ${ME - MA * model.screen.x} ${MF - MD * model.screen.y})`;
})();

/** The live screen on the front view: 480 x 272 at exactly the panel's aspect
 *  (the matrix scales x and y a hair apart; the width is the matrix's, the
 *  height follows, centred on the drawn frame). */
export const FRONT_SCREEN: Box = (() => {
  const drawn = onFrontPanel(model.screen);
  const h = (drawn.w * model.screen.pixels.h) / model.screen.pixels.w;
  return { x: drawn.x, y: drawn.y + (drawn.h - h) / 2, w: drawn.w, h };
})();

/** The close-up of the front view: the control panel, with a little of the
 *  bin and the scanner around it. In the front view's own units. */
export const PANEL_CLOSE_UP: Box = placed('front', { x: 4, y: 128, w: 296, h: 212 });
