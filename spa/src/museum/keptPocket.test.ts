import { describe, expect, it, vi } from 'vitest';
import type { Drawn } from './hall/pages';
import { keepPocket, type Shelf } from './keptPocket';
import { Pocket, written } from './pocket';

const pens = { write: vi.fn(), redo: vi.fn() } as never;
const page = (): Drawn => () => ({}) as HTMLCanvasElement;
const picture = () => Promise.resolve(new Blob(['paper']));
/** A listing of two sheets, as the BESM-6 prints them. */
const listing = (id = 'besm6/1') => ({ id, leaves: [0, 1].map((i) => ({ key: `${id}/${i}`, pages: [page()], words: `Sheet ${i + 1}` })) });

function shelf(): Shelf {
  const rows = { papers: new Map(), states: new Map(), table: new Map() };
  return {
    all: async (kind) => [...rows[kind].values()],
    put: async (kind, value) => { rows[kind].set(value.id, structuredClone(value)); },
    drop: async (kind, id) => { rows[kind].delete(id); },
  };
}
const write = (pocket: Pocket, sheet: number, x: number) => {
  pocket.ink.begin(pens, pocket.snapshot()[0].leaves[sheet].pages[0], 'marker', x, 100);
  pocket.ink.go(pens, x + 500, 100);
  pocket.ink.end();
};
const marks = (pocket: Pocket) => pocket.snapshot().map(({ leaves }) => leaves.map(({ pages }) => pocket.ink.strokesOn(pages[0])));

describe('what a visitor carries, kept', () => {
  it('has two sheets, written on both, on the way to the scanner and after the page is loaded anew', async () => {
    const store = shelf();
    const pocket = new Pocket();
    const first = await keepPocket(pocket, store, picture);
    pocket.take(listing());
    const [carried] = pocket.snapshot();
    const before = pocket.markedAs(carried.leaves);
    write(pocket, 0, 1000);
    write(pocket, 1, 2000);
    pocket.settle(carried, before);
    expect(pocket.has('besm6/1')).toBe(true);
    pocket.change('besm6/1', { going: true, laid: [], anew: false });
    pocket.change('besm6/1', { going: false, laid: ['sheet-1-paper', 'sheet-2-paper'] });
    expect(pocket.has('besm6/1')).toBe(true);
    await first.settled();

    const again = new Pocket();
    await (await keepPocket(again, store, picture)).settled();
    expect(marks(again)).toEqual([[[{ pen: 'marker', at: [1000, 100, 1500, 100] }], [{ pen: 'marker', at: [2000, 100, 2500, 100] }]]]);
    expect(again.snapshot()[0]).toMatchObject({ id: 'besm6/1', laid: ['sheet-1-paper', 'sheet-2-paper'], leaves: [{ words: 'Sheet 1' }, { words: 'Sheet 2' }] });
    // And what is written after that is kept, too.
    write(again, 0, 3000);
    await (await keepPocket(new Pocket(), store, picture)).settled();
    const third = new Pocket();
    await keepPocket(third, store, picture);
    expect(marks(third)[0][0]).toHaveLength(2);
  });

  it('is gone only when it was left behind and not taken back', async () => {
    const store = shelf();
    const pocket = new Pocket();
    const kept = await keepPocket(pocket, store, picture);
    pocket.take(listing());
    write(pocket, 0, 1000);
    pocket.leave('besm6/1');
    pocket.takeBack();
    await kept.settled();
    const back = new Pocket();
    await keepPocket(back, store, picture);
    expect(marks(back)[0][0]).toHaveLength(1);
    pocket.leave('besm6/1');
    await kept.settled();
    const empty = new Pocket();
    await keepPocket(empty, store, picture);
    expect(empty.snapshot()).toEqual([]);
  });

  it('keeps what is written on a sheet on the table, but not for another one with its name', async () => {
    const store = shelf();
    const URL = '/mfp/hpm477/pages/p000001-cmyk.png';
    const pocket = new Pocket();
    const kept = await keepPocket(pocket, store, picture);
    pocket.lie(new Map([[URL, '10:00']]));
    pocket.ink.begin(pens, URL, 'ball', 5, 5);
    pocket.ink.end();
    await kept.settled();
    const [same, other] = [new Pocket(), new Pocket()];
    await keepPocket(same, store, picture);
    same.lie(new Map([[URL, '10:00']]));
    expect(same.ink.strokesOn(URL)).toHaveLength(1);
    await keepPocket(other, store, picture);
    other.lie(new Map([[URL, '11:00']]));
    expect(other.ink.strokesOn(URL)).toHaveLength(0);
    same.lie(new Map([[URL, '11:00']]));
    expect(same.ink.strokesOn(URL)).toHaveLength(0);
  });

  it('is still carried where the browser keeps nothing', async () => {
    const said = vi.spyOn(console, 'warn').mockImplementation(() => {});
    const no = () => Promise.reject(new Error('no store'));
    const pocket = new Pocket();
    const kept = await keepPocket(pocket, { all: no, put: no, drop: no }, picture);
    pocket.take(listing());
    await kept.settled();
    expect(pocket.snapshot()).toHaveLength(1);
    expect(written(pocket.snapshot()[0].leaves[0]).words).toBe('Sheet 1');
    said.mockRestore();
  });
});
