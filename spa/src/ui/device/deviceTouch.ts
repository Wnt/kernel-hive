// ============================================================================
//  deviceTouch — a click/tap/swipe on a drawn screen as a panel touch
//  ---------------------------------------------------------------------------
//  The interim touch path of a drawing with `touch: 'hardware'`: until the
//  stream's own pointer reaches the panel, a gesture on the drawn screen is one
//  `touch` call of the hardware port, in the PANEL's pixel space (480x272 for
//  the M477), not the browser's. Pure functions so the mapping and the
//  tap-or-swipe decision are testable without a DOM.
// ============================================================================

import type { DeviceAction } from './deviceTypes';

export interface PanelSize { w: number; h: number }
export interface PanelPoint { x: number; y: number }
export interface ClientRect { left: number; top: number; width: number; height: number }

/** A move of at least this many PANEL pixels between down and up is a swipe. */
export const SWIPE_MIN_PX = 12;

/** Client coordinates -> panel pixel, for a picture shown 'contain'-style (scaled
 *  uniformly, centred, letterboxed) in `rect`. Null when the point is on the
 *  letterbox bars or outside the rect. Rounded and clamped to the panel. */
export function clientToPanel(rect: ClientRect, cx: number, cy: number, panel: PanelSize): PanelPoint | null {
  if (rect.width <= 0 || rect.height <= 0) return null;
  const scale = Math.min(rect.width / panel.w, rect.height / panel.h);
  const shownW = panel.w * scale;
  const shownH = panel.h * scale;
  const x0 = rect.left + (rect.width - shownW) / 2;
  const y0 = rect.top + (rect.height - shownH) / 2;
  const px = (cx - x0) / scale;
  const py = (cy - y0) / scale;
  if (px < 0 || py < 0 || px >= panel.w || py >= panel.h) return null;
  const clamp = (v: number, max: number) => Math.min(max - 1, Math.max(0, Math.round(v)));
  return { x: clamp(px, panel.w), y: clamp(py, panel.h) };
}

/** Tap or swipe, from where the gesture went down and where it came up. */
export function touchBody(down: PanelPoint, up: PanelPoint): { x: number; y: number; x2?: number; y2?: number } {
  if (Math.hypot(up.x - down.x, up.y - down.y) < SWIPE_MIN_PX) return { x: up.x, y: up.y };
  return { x: down.x, y: down.y, x2: up.x, y2: up.y };
}

export const touchAction = (down: PanelPoint, up: PanelPoint): DeviceAction => ({
  call: 'touch',
  body: touchBody(down, up),
});
