import { describe, expect, it } from 'vitest';
import { clientToPanel, SWIPE_MIN_PX, touchAction, touchBody } from './deviceTouch';

const PANEL = { w: 480, h: 272 };

describe('clientToPanel', () => {
  it('maps a rect of exactly the panel aspect (scaled 2x)', () => {
    const r = { left: 100, top: 50, width: 960, height: 544 };
    expect(clientToPanel(r, 100, 50, PANEL)).toEqual({ x: 0, y: 0 });
    expect(clientToPanel(r, 100 + 480, 50 + 272, PANEL)).toEqual({ x: 240, y: 136 });
    expect(clientToPanel(r, 100 + 959, 50 + 543, PANEL)).toEqual({ x: 479, y: 271 });
  });
  it('letterboxes: bars at the sides of a wide rect are not the panel', () => {
    const r = { left: 0, top: 0, width: 1000, height: 272 }; // scale 1, 260px bars each side
    expect(clientToPanel(r, 100, 100, PANEL)).toBeNull();
    expect(clientToPanel(r, 260, 0, PANEL)).toEqual({ x: 0, y: 0 });
    expect(clientToPanel(r, 500, 136, PANEL)).toEqual({ x: 240, y: 136 });
    expect(clientToPanel(r, 740, 10, PANEL)).toBeNull();
  });
  it('letterboxes: bars above and below a tall rect', () => {
    const r = { left: 0, top: 0, width: 480, height: 472 }; // scale 1, 100px bars
    expect(clientToPanel(r, 10, 50, PANEL)).toBeNull();
    expect(clientToPanel(r, 10, 100, PANEL)).toEqual({ x: 10, y: 0 });
    expect(clientToPanel(r, 10, 371, PANEL)).toEqual({ x: 10, y: 271 });
    expect(clientToPanel(r, 10, 372, PANEL)).toBeNull();
  });
  it('shrinks (a phone-sized picture) and rounds to whole pixels', () => {
    const r = { left: 0, top: 0, width: 240, height: 136 };
    expect(clientToPanel(r, 120.4, 68.2, PANEL)).toEqual({ x: 241, y: 136 });
  });
  it('refuses an empty rect and points outside', () => {
    expect(clientToPanel({ left: 0, top: 0, width: 0, height: 0 }, 0, 0, PANEL)).toBeNull();
    expect(clientToPanel({ left: 0, top: 0, width: 480, height: 272 }, -1, 5, PANEL)).toBeNull();
  });
});

describe('tap or swipe', () => {
  it('a small wobble is a tap at the release point', () => {
    expect(touchBody({ x: 100, y: 100 }, { x: 103, y: 104 })).toEqual({ x: 103, y: 104 });
  });
  it('the threshold is in panel pixels, inclusive of SWIPE_MIN_PX', () => {
    expect(touchBody({ x: 0, y: 0 }, { x: SWIPE_MIN_PX - 1, y: 0 })).toEqual({ x: SWIPE_MIN_PX - 1, y: 0 });
    expect(touchBody({ x: 0, y: 0 }, { x: SWIPE_MIN_PX, y: 0 })).toEqual({ x: 0, y: 0, x2: SWIPE_MIN_PX, y2: 0 });
  });
  it('a swipe carries both ends', () => {
    expect(touchAction({ x: 400, y: 130 }, { x: 80, y: 120 })).toEqual({
      call: 'touch', body: { x: 400, y: 130, x2: 80, y2: 120 },
    });
  });
});
