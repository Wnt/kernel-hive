// How a key on a model goes down and comes up.
import { Color } from 'three';

const DOWN_S = 0.035;
const UP_S = 0.09;
/** What a key is tinted with while it is down. Darker than the key, so that its print stays readable. */
export const TINT = new Color('#7fa9dc');

/** How far down a key is, how far it was last wanted, and how far a press still has to get even if it was let go of
 *  meanwhile: a tap shorter than a picture is seen too, as the key gets down before it comes up. */
export interface Travel { depth: number; goal: number; due: number }

/** Moves a key on by dt seconds towards where it is wanted; false when it is there. */
export function travel(key: Travel, goal: number, dt: number): boolean {
  if (goal > key.goal) key.due = goal;
  key.goal = goal;
  const to = Math.max(key.due, goal);
  if (key.depth === to) return false;
  const step = dt / (to > key.depth ? DOWN_S : UP_S);
  key.depth = to > key.depth ? Math.min(to, key.depth + step) : Math.max(to, key.depth - step);
  if (key.depth >= key.due) key.due = 0;
  return true;
}
