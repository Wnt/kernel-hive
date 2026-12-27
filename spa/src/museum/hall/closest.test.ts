import { describe, expect, it } from 'vitest';
import { closest, faced } from './closest';
import type { Stop, Thing } from './tour';

const PHONE = { most: 1, kept: 1 };
const one = (name: string, distance: number, more: { first?: boolean; loaded?: boolean } = {}) => ({ name, distance, first: false, loaded: false, ...more });
const names = (list: { name: string }[]) => list.map(({ name }) => name);

describe('the near versions', () => {
  it('go to the machine one stands at, though its neighbour is closer', () => {
    const { fetch, show } = closest([one('nt4', 3, { loaded: true }), one('crayt3e', 5, { first: true })], PHONE, false);
    expect(names(fetch)).toEqual(['crayt3e']);
    expect(names(show)).toEqual(['nt4']);
  });

  it('give the neighbour up once the machine has come', () => {
    const { show, forget } = closest([one('nt4', 3, { loaded: true }), one('crayt3e', 5, { first: true, loaded: true })], PHONE, false);
    expect(names(show)).toEqual(['crayt3e']);
    expect(names(forget)).toEqual(['nt4']);
  });

  it('are not fetched for what one walks past', () => {
    const passed = [one('win95', 2), one('nt351', 3), one('crayt3e', 20, { first: true })];
    expect(closest(passed, PHONE, true).fetch).toEqual([]);
    expect(names(closest(passed, PHONE, false).fetch)).toEqual(['win95']);
  });

  it('are as many as there is room for, the closest first', () => {
    const all = [one('c', 4), one('a', 1), one('far', 9), one('b', 2), one('d', 6)];
    expect(names(closest(all, { most: 3, kept: 8 }, false).fetch)).toEqual(['a', 'b', 'c']);
  });
});

describe('the machine that matters', () => {
  const goal = { part: 5, station: 'crayt3e' } as Stop;
  const thing: Thing = { kind: 'card', part: 4, station: 'indigo2' };
  it('is the goal on the way and what one looks at once there', () => {
    expect(faced(true, goal, thing)).toEqual({ part: 5, station: 'crayt3e' });
    expect(faced(false, goal, thing)).toMatchObject({ part: 4, station: 'indigo2' });
    expect(faced(false, goal, { kind: 'board', part: 4 })).toEqual({ part: 5, station: 'crayt3e' });
    expect(faced(true, null, thing)).toMatchObject({ station: 'indigo2' });
    expect(faced(true, { ...goal, station: null }, thing)).toBeNull();
  });
});
