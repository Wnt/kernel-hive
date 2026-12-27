import { describe, expect, it } from 'vitest';
import type { Point } from './capacityApi';
import { axisTop, hourTicks, nearest, percent, runs, values } from './chartScale';

const at = (t: number): Point => ({
  t, machines_wait: t < 100 ? null : 1, cpu_some: 1, io_some: 1, io_full: 0, memory_some: 0, memory_full: 0, cpu_used: 10, memory_used: 50,
});

describe('chartScale', () => {
  it('fits the axis to the values', () => {
    expect(axisTop([])).toBe(2);
    expect(axisTop([0.4, 3])).toBe(5);
    expect(axisTop([51])).toBe(100);
  });

  it('breaks the line where readings are missing', () => {
    expect(runs([at(0), at(60), at(600), at(660)], 60).map((run) => run.length)).toEqual([2, 2]);
    expect(runs([], 60)).toEqual([]);
  });

  it('leaves out what was not read', () => {
    expect(values([at(0), at(60), at(600)], 'machines_wait')).toEqual([{ t: 600, v: 1 }]);
    expect(percent(null)).toBe('–');
  });

  it('finds the reading pointed at, but not across a hole', () => {
    const points = [at(0), at(60), at(6000)];
    expect(nearest(points, 50, 60)?.t).toBe(60);
    expect(nearest(points, 3000, 60)).toBeNull();
  });

  it('marks whole hours', () => {
    for (const hours of [6, 12, 24, 48]) {
      const ticks = hourTicks(1766660000 - hours * 3600, 1766660000, hours);
      expect(ticks.length).toBeGreaterThanOrEqual(5);
      expect(ticks.length).toBeLessThanOrEqual(7);
    }
  });

  it('writes small shares with a decimal', () => {
    expect([percent(0.04), percent(9.96), percent(42.4)]).toEqual(['0.0 %', '10.0 %', '42 %']);
  });
});
