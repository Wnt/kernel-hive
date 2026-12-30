import { Group } from 'three';
import { describe, expect, it } from 'vitest';
import { seenFrom } from './shell';

describe('the parts of the hall one sees', () => {
  const built = [new Group(), new Group(), null, new Group()];
  const seen = (part: number) => { seenFrom(part, built); return built.map((group) => group?.visible ?? null); };

  it('are all of them from the aula', () => expect(seen(0)).toEqual([true, true, null, true]));
  it('are the room itself and the aula from a room', () => expect(seen(3)).toEqual([true, false, null, true]));
});
