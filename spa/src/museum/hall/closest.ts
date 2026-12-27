// Which machines of the hall are there as their near versions. The one the visitor
// stands at or looks at comes first: a large machine's middle is further away than
// its small neighbour's, and a phone has room for one.
import type { Stop, Thing } from './tour';

/** Metres to the middle of a machine within which it is worth its near version. */
const NEAR = 6.5;
/** The same for the machine the visitor is at: the largest are looked at from further away. */
const FACED = 11;

type At = { part: number; station: string };

/** The machine that matters: on the way that of the goal, and at rest the one looked at. */
export function faced(moving: boolean, goal: Stop | null, thing: Thing | null): At | null {
  const seen = thing && thing.kind !== 'board' ? thing : null;
  const there = goal?.station ? { part: goal.part, station: goal.station } : null;
  return moving && goal ? there : seen ?? there;
}

interface Candidate { distance: number; first: boolean; loaded: boolean }
export interface Limits { most: number; kept: number }

/** `fetch`: whose near version is to come. `show`: whose is seen, a neighbour's until the first one's has come.
 *  `forget`: whose gives its memory back. `passing`: the visitor only walks by, and what is not the first is not fetched. */
export function closest<T extends Candidate>(all: T[], { most, kept }: Limits, passing: boolean) {
  const order = all.map((one) => ({ one, front: one.first && one.distance < FACED }))
    .sort((a, b) => Number(b.front) - Number(a.front) || a.one.distance - b.one.distance);
  const within = order.filter(({ one, front }) => front || one.distance < NEAR);
  return {
    fetch: within.slice(0, most).filter(({ front }) => front || !passing).map(({ one }) => one),
    show: within.filter(({ one }) => one.loaded).slice(0, most).map(({ one }) => one),
    forget: order.filter(({ one }) => one.loaded).slice(kept).map(({ one }) => one),
  };
}
