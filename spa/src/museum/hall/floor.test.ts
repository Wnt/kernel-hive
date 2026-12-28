// Walks between the machines of the released hall, on the floors that are in git.
import { describe, expect, it } from 'vitest';
import drawn from './floor.json';
import { loadFloors, type Gap } from './floor';
import { Ground, placed } from './ground';
import { files } from './release.json';

type Point = [number, number];
const floors = await loadFloors();
const ground = new Ground(floors.map(({ plan }) => plan), floors.map(({ floor }) => floor));
const ways = (gaps: Gap[]) => gaps.flatMap(({ at, wide, sides }) => (sides ? [{ at, wide, sides }] : []));
const lengthOf = (line: Point[]) => line.slice(1).reduce((sum, [x, z], i) => sum + Math.hypot(x - line[i][0], z - line[i][1]), 0);

/** Goes there as with the keys, always straight for the next point of the way. */
function stroll(from: Point, line: Point[]) {
  let at = from;
  for (const goal of line) {
    for (let n = 0; n < 80 && Math.hypot(goal[0] - at[0], goal[1] - at[1]) > 0.06; n += 1) {
      const far = Math.hypot(goal[0] - at[0], goal[1] - at[1]);
      const step = Math.min(0.05, far) / far;
      at = ground.slide(at, (goal[0] - at[0]) * step, (goal[1] - at[1]) * step);
    }
  }
  return at;
}

/** Milliseconds on a server that has forty other things to do. */
const SLOW = 60_000;
const STEP = 0.1;
/** All spots one gets to on foot from there, and whether one gets to another. */
function reached([x, z]: Point) {
  const seen = new Set(['0,0']);
  const todo: Point[] = [[0, 0]];
  for (let k = 0; k < todo.length; k += 1) {
    const [i, j] = todo[k];
    for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) {
      const name = `${a},${b}`;
      if (seen.has(name) || !ground.free(x + a * STEP, z + b * STEP)) continue;
      seen.add(name);
      todo.push([a, b]);
    }
  }
  return ([tx, tz]: Point) => {
    const [i, j] = [Math.round((tx - x) / STEP), Math.round((tz - z) / STEP)];
    return [-1, 0, 1].some((a) => [-1, 0, 1].some((b) => seen.has(`${i + a},${j + b}`)));
  };
}

describe('the floors of the released hall', () => {
  it('are drawn from what is in the release: if not, run node blender/halls/floor.mjs', () => {
    const release = files as Record<string, { sha256: string }>;
    const other = Object.entries(drawn.from).filter(([name, sum]) => !release[name]?.sha256.startsWith(sum)).map(([name]) => name);
    expect(other).toEqual([]);
  });

  it.each(floors.map(({ plan }) => [plan.file, plan] as const))('%s: one gets through between all things a person fits between', (_, plan) => {
    const move = placed(plan.place);
    const shut: string[] = [];
    for (const { at, wide, sides } of ways(plan.gaps)) {
      const [there, middle, back] = [sides[0], at, sides[1]].map(move);
      for (const [a, b] of [[there, back], [back, there]]) {
        // A click on the floor beyond it leads through, not round, unless one had to squeeze past a card.
        const line = ground.path(a, b);
        if (!line || (wide >= 0.6 && lengthOf(line) > 3.2)) shut.push(`no way at ${at.join()}`);
        const end = stroll(a, [middle, b]);
        if (Math.hypot(end[0] - b[0], end[1] - b[1]) > 0.1) shut.push(`stuck at ${at.join()}`);
      }
    }
    expect(shut).toEqual([]);
    // One as wide as a person that is shut would be a machine to move.
    expect(plan.gaps.filter((gap) => !gap.sides && gap.wide >= 0.5)).toEqual([]);
  });

  it('lead from the entrance to every machine, and never into a corner without a way out', () => {
    const home = placed(floors[0].plan.place)(floors[0].plan.walk.stops[0].stand);
    const there = reached(home);
    for (const { plan, floor } of floors) {
      const move = placed(plan.place);
      const spots = plan.walk.stops.map(({ stand }) => stand);
      // And from any other spot, a few hundred of each part.
      for (let at = 0; at < floor.room.length; at += 97) {
        if (floor.room[at] >= 1) spots.push([floor.x0 + (at % floor.w) * floor.cell, floor.z0 + Math.floor(at / floor.w) * floor.cell]);
      }
      expect(spots.filter((spot) => !there(move(spot))), plan.file).toEqual([]);
    }
  }, SLOW);

  it('let nobody into a machine or through a wall, however one pushes', () => {
    let seed = 7;
    const through: string[] = [];
    const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    for (const { plan } of floors) {
      const move = placed(plan.place);
      for (const { key, stand } of plan.walk.stops) {
        let at = move(stand);
        for (let turn = 0; turn < 12; turn += 1) {
          const way = random() * 2 * Math.PI;
          for (let step = 0; step < 40; step += 1) {
            // A long frame of a run is the longest step there is.
            at = ground.slide(at, Math.sin(way) * 0.56, Math.cos(way) * 0.56);
            if (!(ground.clearance(...at) > -0.04)) through.push(`${plan.file} ${key} ${at.join()}`);
          }
        }
      }
    }
    expect(through).toEqual([]);
  }, SLOW);
});
