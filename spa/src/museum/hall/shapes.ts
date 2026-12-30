import type { Object3D } from 'three';
import type { StandingBoard } from './board';
import { meshesOf } from './component';
import { FURNITURE } from './guest';
import type { HallMachine } from './place';
import type { Thing } from './tour';

/** What to draw a line round for a thing one aims at; `machine` is the one it belongs to, `model` as it stands there now. */
export function shapesOf(thing: Thing | null, machine: HallMachine | null, boards: StandingBoard[], model: Object3D | null): Object3D[] {
  if (!thing) return [];
  if (thing.kind === 'board') return boards.filter(({ part }) => part === thing.part).map(({ target }) => target);
  if (!machine) return [];
  const { card, sign, guide, paper } = machine;
  if (thing.kind === 'manual') return guide?.shapes() ?? [];
  if (thing.kind === 'paper') return paper?.shapes() ?? [];
  if (thing.kind === 'away') return sign ? [sign] : [];
  if (thing.kind === 'card') return card ? [card.mesh] : [];
  if (thing.kind === 'apart' && !thing.body) return card?.buttons.filter(({ unit }) => unit === thing.unit).map(({ frame }) => frame) ?? [];
  const meant = model ? meshesOf(model, machine, thing.kind === 'apart' ? thing.unit : 'use') : [];
  if (meant.length) return meant;
  const printed = new Set<Object3D | undefined>([card?.mesh, ...card?.buttons.map(({ frame }) => frame) ?? []]);
  return machine.holder.children.filter((part) => !printed.has(part) && part.name !== FURNITURE);
}
