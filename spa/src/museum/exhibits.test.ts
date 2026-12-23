import { describe, expect, it } from 'vitest';
import listed from '../../../blender/halls/exhibits.json';
import type { Tour } from './hall/engine';
import { brochureOf, EXHIBITS, exhibitRows } from './exhibits';
import { inShort } from './hall/paper';

const tour = (machines: object[]) => ({ parts: [{ color: '#123456', machines }], stops: [], boards: [] }) as unknown as Tour;

describe('machines without a station', () => {
  it('join the lineup as machines nobody drives', () => {
    const rows = exhibitRows(tour([
      { key: 'c64', id: 'c64', name: 'Commodore 64', year: 1982 },
      { key: 'crayxmp', id: 'crayxmp', name: 'CRAY X-MP/48', year: 1984, station: false },
    ]));
    expect(rows.map(({ id, transport }) => [id, transport])).toEqual([['crayxmp', 'showcase']]);
    expect(brochureOf(rows[0])?.doc.subtitle).toBe('1984 · Cray Research');
  });

  it('have words that fit on their cards', () => {
    for (const [id, { short }] of Object.entries(EXHIBITS)) expect(inShort(short), id).not.toBe('');
  });

  it('all have their text and a picture', () => {
    const pictures = Object.keys(import.meta.glob('../../public/posters/*/desktop.webp'));
    const bare = listed.filter(({ id }) => !(id in EXHIBITS) || !pictures.includes(`../../public/posters/${id}/desktop.webp`));
    expect(bare).toEqual([]);
  });

  it('have the same year in the brochure as in their room', () => {
    for (const { id, year } of listed) expect(EXHIBITS[id].facts[0][1], id).toMatch(new RegExp(`^${year}`));
  });
});
