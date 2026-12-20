// ============================================================================
//  deviceScreenScale — the drawn screen's picture, sized in DEVICE pixels
//  ---------------------------------------------------------------------------
//  A device panel is a small framebuffer (the M477's 480x272) shown at whatever
//  size the drawing leaves its screen. StreamView pixelates every guest of at
//  most 800 px (crisp upscaling of retro framebuffers) — but nearest-neighbour
//  DOWNSCALING, or a non-integer upscale, drops and doubles pixel columns
//  unevenly, and a panel's thin text breaks up and cannot be read. So:
//   - when an integer multiple k >= 1 of the panel fits the drawn screen in
//     device pixels (within a hair), the picture is EXACTLY k x the panel,
//     placed on whole device pixels, nearest-neighbour: every panel pixel is a
//     k x k block;
//   - otherwise it fills the drawn screen and is scaled smoothly.
//  screenRender is pure, so the choice is testable without a browser.
// ============================================================================

import { useLayoutEffect, useState, type RefObject } from 'react';

export interface ScreenRender {
  /** Nearest-neighbour at an exact integer multiple; false = smooth scaling. */
  crisp: boolean;
  /** The picture's box inside the drawn screen, in CSS px. */
  x: number;
  y: number;
  w: number;
  h: number;
}

/** An integer multiple may overflow the drawn screen by this share (the bezel takes it). */
const OVERFLOW = 0.02;
/** ...or fall short of it by this share (a thin dark margin). */
const SHORTFALL = 0.12;

/** `box`: the drawn screen's client rect; `dpr`: devicePixelRatio; `px`: the panel's pixels. */
export function screenRender(
  box: { left: number; top: number; width: number; height: number },
  dpr: number,
  px: { w: number; h: number },
): ScreenRender {
  const fitW = Math.min(box.width, (box.height * px.w) / px.h);
  const fitH = (fitW * px.h) / px.w;
  const s = (fitW * dpr) / px.w;            // device pixels per panel pixel
  const k = Math.round(s);
  let w = fitW, h = fitH, crisp = false;
  if (k >= 1 && s > 0 && (k - s) / s <= OVERFLOW && (s - k) / s <= SHORTFALL) {
    w = (k * px.w) / dpr;
    h = (k * px.h) / dpr;
    crisp = true;
  }
  // On whole device pixels: a picture at a fractional offset is resampled.
  const snap = (at: number, free: number) => Math.round((at + free / 2) * dpr) / dpr - at;
  const x = crisp ? snap(box.left, box.width - w) : (box.width - w) / 2;
  const y = crisp ? snap(box.top, box.height - h) : (box.height - h) / 2;
  return { crisp, x, y, w, h };
}

/** The picture's box for the drawn screen `ref`, kept current through resizes,
 *  moves and a change of devicePixelRatio (a window dragged to another
 *  display). Null until measured, or without a DOM (tests). */
export function useScreenRender(ref: RefObject<HTMLElement | null>, px: { w: number; h: number }): ScreenRender | null {
  const [render, setRender] = useState<ScreenRender | null>(null);
  const { w, h } = px;
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || typeof window === 'undefined' || typeof ResizeObserver === 'undefined') return undefined;
    const measure = () => {
      const next = screenRender(el.getBoundingClientRect(), window.devicePixelRatio || 1, { w, h });
      setRender((prev) => (prev && JSON.stringify(prev) === JSON.stringify(next) ? prev : next));
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    window.addEventListener('resize', measure);
    let dpr = window.matchMedia?.(`(resolution: ${window.devicePixelRatio}dppx)`);
    const onDpr = () => {
      measure();
      dpr?.removeEventListener('change', onDpr);
      dpr = window.matchMedia?.(`(resolution: ${window.devicePixelRatio}dppx)`);
      dpr?.addEventListener('change', onDpr);
    };
    dpr?.addEventListener('change', onDpr);
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', measure);
      dpr?.removeEventListener('change', onDpr);
    };
  }, [ref, w, h]);
  return render;
}
