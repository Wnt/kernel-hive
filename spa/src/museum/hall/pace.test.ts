import { describe, expect, it } from 'vitest';
import { ladderFor, Pace } from './pace';

const draw = (pace: Pace, count: number, dt: number) => { for (let i = 0; i < count; i += 1) pace.saw(dt); };

describe('how finely a moving hall is drawn', () => {
  it('leaves out steps that a coarse screen would not show', () => {
    expect(ladderFor(1)).toEqual([{ ratio: 1, bare: false }, { ratio: 1, bare: true }, { ratio: 0.75, bare: true }]);
    expect(ladderFor(2)).toHaveLength(6);
  });

  it('begins a step below the finest and gets there on a computer that keeps up, through single hitches', () => {
    const pace = new Pace();
    expect(pace.moving.ratio).toBe(1.5);
    for (let i = 0; i < 60; i += 1) { draw(pace, 30, 1 / 60); pace.saw(0.4); if (i % 20 === 19) pace.saw(0.05); }
    expect(pace.moving).toEqual({ ratio: 2, bare: false });
  });

  it('gets coarser step by step until pictures come in time', () => {
    const pace = new Pace();
    draw(pace, 30, 1 / 30);
    expect(pace.moving.ratio).toBe(1.25);
    draw(pace, 30, 1 / 30);
    expect(pace.moving.ratio).toBe(1);
    draw(pace, 100, 1 / 60);
    expect(pace.moving.ratio).toBe(1);
    expect(pace.resting).toEqual({ ratio: 2, bare: false });
  });

  it('ends without the extras, moving or not', () => {
    const pace = new Pace();
    draw(pace, 1000, 1 / 20);
    expect(pace.moving).toEqual({ ratio: 0.75, bare: true });
    expect(pace.resting).toEqual({ ratio: 1.5, bare: true });
  });

  it('goes by the time of the graphics card where it is known', () => {
    const pace = new Pace();
    for (let i = 0; i < 100; i += 1) pace.saw(1 / 30, 9);
    expect(pace.moving.ratio).toBe(1.5);
    for (let i = 0; i < 30; i += 1) pace.saw(1 / 60, 22);
    expect(pace.moving.ratio).toBe(1.25);
  });

  it('does not take a room on its way for too fine a picture', () => {
    const pace = new Pace();
    for (let i = 0; i < 100; i += 1) pace.saw(1 / 30, null, true);
    expect(pace.moving.ratio).toBe(1.5);
  });

  it('tries once more what was too slow, and then no more', () => {
    const pace = new Pace();
    const seen: number[] = [];
    for (let i = 0; i < 10000; i += 1) {
      const { ratio } = pace.moving;
      if (ratio !== seen[seen.length - 1]) seen.push(ratio);
      pace.saw(1 / 60, ratio > 1.25 ? 20 : 10);
    }
    expect(seen).toEqual([1.5, 1.25, 1.5, 1.25]);
  });
});
