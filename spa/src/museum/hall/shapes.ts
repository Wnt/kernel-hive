import type { Object3D } from 'three';
import type { StandingBoard } from './board';
import { FURNITURE } from './guest';
import type { HallMachine } from './place';
import type { Thing } from './tour';

/** What to draw a line round for a thing one aims at; `machine` is the one it belongs to. */
export function shapesOf(thing: Thing | null, machine: HallMachine | null, boards: StandingBoard[]): Object3D[] {
  if (!thing) return [];
  if (thing.kind === 'board') return boards.filter(({ part }) => part === thing.part).map(({ target }) => target);
  if (!machine) return [];
  const { card, sign, guide, paper } = machine;
  if (thing.kind === 'manual') return guide?.shapes() ?? [];
  if (thing.kind === 'paper') return paper?.shapes() ?? [];
  if (thing.kind === 'away') return sign ? [sign] : [];
  if (thing.kind === 'card') return card ? [card.mesh] : [];
  if (thing.kind === 'apart') return card?.buttons.filter(({ unit }) => unit === thing.unit).map(({ frame }) => frame) ?? [];
  const printed = new Set<Object3D | undefined>([card?.mesh, ...card?.buttons.map(({ frame }) => frame) ?? []]);
  return machine.holder.children.filter((part) => !printed.has(part) && part.name !== FURNITURE);
}
