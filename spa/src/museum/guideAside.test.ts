import { expect, it } from 'vitest';
import { roomFor } from './guideAside';

it('a guide beside a machine is wide enough to be read, or is not offered', () => {
  expect(roomFor(1440, 900) * 1440).toBeCloseTo(460.8);
  expect(roomFor(1280, 600) * 1280).toBeCloseTo(332.3, 1);
  expect(roomFor(844, 390)).toBe(0);
  expect(roomFor(390, 844)).toBe(0);
});
