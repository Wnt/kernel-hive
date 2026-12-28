import { describe, expect, it, vi } from 'vitest';
import type { Drawn } from './hall/pages';
import { placeOf, rowsOf } from './hall/scanPicture';
import { MOST, nameOf, onItsWay, Pocket } from './pocket';

const page = (): Drawn => () => ({}) as HTMLCanvasElement;
const printout = (id: string, sheets = 1) => ({ id, leaves: Array.from({ length: sheets }, (_, i) => ({ key: `${id}/${i}`, pages: [page()], words: `Page ${i + 1}` })) });

describe('what a visitor carries', () => {
  it('is each printout once, and no more than two hands hold', () => {
    const pocket = new Pocket();
    const told = vi.fn();
    pocket.subscribe(told);
    expect([pocket.take(printout('one')), pocket.take(printout('one'))]).toEqual([true, true]);
    expect(pocket.snapshot()).toHaveLength(1);
    for (let i = 0; i < MOST - 1; i += 1) expect(pocket.take(printout(`more ${i}`))).toBe(true);
    expect(pocket.take(printout('last'))).toBe(false);
    pocket.leave('one');
    expect([pocket.has('one'), pocket.take(printout('last'))]).toEqual([false, true]);
    expect(told).toHaveBeenCalledTimes(MOST + 2);
  });

  it('is called by its first words, and says how many sheets there are', () => {
    expect(nameOf(printout('one'))).toBe('Page 1');
    expect(nameOf(printout('two', 3))).toBe('Page 1 (3 sheets)');
  });

  it('is in the scanner until the last of its sheets has gone through', () => {
    const two = { ...printout('two', 2), laid: ['sheet-1-paper', 'sheet-2-paper'] };
    expect(onItsWay(two, null, [{ front: 'sheet-2-paper' }])).toBe(true);
    expect(onItsWay(two, 'sheet-1-paper', [])).toBe(true);
    expect(onItsWay(two, 'letter', [])).toBe(false);
    expect(onItsWay({ ...printout('one'), going: true }, null, [])).toBe(true);
    // Written on since, it can be laid there again.
    expect(onItsWay({ ...two, anew: true }, null, [{ front: 'sheet-2-paper' }])).toBe(false);
  });

  it('comes back where it was when it was left behind by mistake', () => {
    const pocket = new Pocket();
    for (const id of ['one', 'two', 'three']) pocket.take(printout(id));
    pocket.leave('two');
    expect([pocket.has('two'), pocket.leftBehind()?.id]).toEqual([false, 'two']);
    pocket.takeBack();
    expect([pocket.snapshot().map(({ id }) => id), pocket.leftBehind()]).toEqual([['one', 'two', 'three'], null]);
  });

  it('keeps what is written on paper of any printer, and takes it along to another name of the sheet', () => {
    const { ink } = new Pocket();
    const pages = { write: vi.fn(), redo: vi.fn() } as never;
    const [own, other] = [page(), page()];
    expect(ink.pageOf(own)).toBe(own);
    ink.begin(pages, own, 'ball', 10, 20);
    ink.end();
    expect(ink.pageOf(own)).not.toBe(own);
    expect(ink.pageOf(other)).toBe(other);
    ink.copy(own, '/mfp/hpm477/pages/p000001-cmyk.png');
    expect(ink.marksOn('/mfp/hpm477/pages/p000001-cmyk.png').marks).toEqual([{ pen: 'ball', at: [10, 20] }]);
    ink.copy(other, own);
    expect(ink.pageOf(own)).toBe(own);
  });
});

describe('the picture of a sheet for the scanner', () => {
  it('fills an A4 page as far as its paper is like one', () => {
    expect(placeOf(1556, 2200)).toEqual([0, 0, 1240, 1753]);
    expect(placeOf(1280, 1600)).toEqual([0, 102, 1240, 1550]);
    expect(placeOf(1000, 3000)).toEqual([327, 0, 585, 1754]);
  });

  it('has white that is white and black that is black', () => {
    expect([...rowsOf(new Uint8ClampedArray([255, 255, 255, 255, 0, 7, 128, 255]))]).toEqual([255, 255, 255, 0, 0, 132]);
  });
});
