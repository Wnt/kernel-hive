import { expect, it } from 'vitest';
import { readingZoom, roomFor } from './guideAside';

it('a guide beside a machine is wide enough to be read, or is not offered', () => {
  expect(roomFor(1440, 900) * 1440).toBeCloseTo(460.8);
  expect(roomFor(1280, 600) * 1280).toBeCloseTo(332.3, 1);
  // Off the mouse, where that is under it.
  expect(roomFor(1280, 720, true) * 1280).toBeCloseTo(356.4, 1);
  expect(roomFor(844, 390)).toBe(0);
  expect(roomFor(390, 844)).toBe(0);
});

it('a whole page is enlarged to be read in a low window only', () => {
  // A phone on its side holds up a page 259 pixels wide.
  expect(readingZoom(844, 390) * 259.2).toBeCloseTo(520, 0);
  expect(readingZoom(568, 320) * 212.7).toBeCloseTo(440, 0);
  expect([readingZoom(390, 844), readingZoom(1440, 900), readingZoom(320, 480)]).toEqual([1, 1, 1]);
});
