import { describe, expect, it } from 'vitest';
import exhibits from '../../../blender/halls/exhibits.json';
import type { Tour } from './hall/tour';
import { brochureOf, EXHIBITS, exhibitRows, yearOn } from './exhibits';
import { inShort } from './hall/paper';

const tour = (machines: object[]) => ({ parts: [{ color: '#123456', machines }], stops: [], boards: [] }) as unknown as Tour;

// Four of the first exhibits have got a station since, and with it a poster of their own. The list
// keeps them for their places on the floor.
const stations = Object.keys(import.meta.glob('../../../registry/stations/*.json'));
const listed = exhibits.filter(({ id }) => !stations.includes(`../../../registry/stations/${id}.json`));

// A station that is not open yet has no page of its own: its exhibit keeps its words until the listing goes.
const hidden = Object.entries(import.meta.glob<{ listing?: { state?: string } }>('../../../registry/stations/*.json', { eager: true, import: 'default' }))
  .filter(([, { listing }]) => listing?.state === 'hidden').map(([path]) => path);

describe('machines without a station', () => {
  it('join the lineup as machines nobody drives', () => {
    const rows = exhibitRows(tour([
      { key: 'c64', id: 'c64', name: 'Commodore 64', year: 1982 },
      { key: 'crayxmp', id: 'crayxmp', name: 'CRAY X-MP/48', year: 1984, station: false },
    ]));
    expect(rows.map(({ id, transport }) => [id, transport])).toEqual([['crayxmp', 'showcase']]);
    expect(brochureOf(rows[0])?.doc.subtitle).toBe('1984 · Cray Research');
  });

  it('say when a year is not known well, and still have a place among the years', () => {
    const [row] = exhibitRows(tour([{ key: 'consul254', id: 'consul254', name: 'Consul 254', year: 1972, station: false }]));
    expect([yearOn(row), row.era_year]).toEqual(['About 1972', 1972]);
  });

  it('have words that fit on their cards', () => {
    for (const [id, { short }] of Object.entries(EXHIBITS)) expect(inShort(short), id).not.toBe('');
  });

  it('have no brochure that would hide the poster of a station', () => {
    const open = exhibits.filter(({ id }) => !listed.some((one) => one.id === id) && !hidden.includes(`../../../registry/stations/${id}.json`));
    for (const { id } of open) expect(EXHIBITS[id], id).toBeUndefined();
  });

  it('all have their text and a picture', () => {
    const pictures = Object.keys(import.meta.glob('../../public/posters/*/desktop.webp'));
    const bare = listed.filter(({ id }) => !(id in EXHIBITS) || !pictures.includes(`../../public/posters/${id}/desktop.webp`));
    expect(bare).toEqual([]);
  });

  it('have the same year in the brochure as in their room', () => {
    for (const { id, year } of listed) expect(EXHIBITS[id].facts[0][1], id).toMatch(EXHIBITS[id].dated ? /^(Not known|Made from about)/ : new RegExp(`^${year}`));
  });
});
