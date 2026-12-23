import { describe, expect, it } from 'vitest';
import type { TourPart } from './place';
import { inOrder } from './tour';

describe('the machines of a room', () => {
  it('come by year, those of a year as they stand, without the ones that are gone', () => {
    const years = new Map([['win95', 1995], ['os2', 1996], ['fmtowns', 1995]]);
    const room = { machines: ['os2', 'win95', 'gone', 'fmtowns'].map((id) => ({ id })) } as Pick<TourPart, 'machines'>;
    expect(inOrder(room, (id) => years.get(id))).toEqual(['win95', 'fmtowns', 'os2']);
  });
});
