import { expect, it } from 'vitest';
import { hasPanel, panelOf, type Panel } from './lightPanels';

const lit = (panel: Panel) => Array.from({ length: 16 }, (_, i) => i).filter((i) => panel.isLit(`led_${i}`));

it('runs one lamp on at a time on the CM-5, and changes the pattern now and then', () => {
  const panel = panelOf('cm5', () => 0)!;
  expect(lit(panel)).toEqual([0, 1, 3, 7, 8, 12]);
  expect(panel.play(0.1)).toBe(false);
  expect(panel.play(0.1)).toBe(true);
  expect(lit(panel)).toEqual([1, 2, 4, 8, 9, 13]);
  for (let i = 0; i < 31; i += 1) panel.play(1);
  // Twice round, and node 0 has given its place to 2.
  expect(lit(panel)).toEqual([1, 2, 3, 7, 8, 12]);
  expect(panel.isLit('power')).toBe(false);
});

it('flickers on the CM-2', () => {
  let n = 0;
  const panel = panelOf('cm2', () => [0.2, 0.8][n++ % 2])!;
  expect(panel.isLit('leds_front_0')).toBe(true);
  expect(panel.isLit('leds_front_1')).toBe(false);
  expect(panel.play(1)).toBe(true);
  expect(panel.isLit('leds_rear_7')).not.toBe(panel.isLit('leds_rear_6'));
  expect(panelOf('win95')).toBeNull();
});

it('says which machines the hall keeps running by itself', () => {
  expect([hasPanel('cm2'), hasPanel('cm5'), hasPanel('crayt3e')]).toEqual([true, true, false]);
});
