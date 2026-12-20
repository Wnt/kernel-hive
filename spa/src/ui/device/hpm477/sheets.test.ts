import { describe, expect, it } from 'vitest';
import { groupSheets, pageUrl, senderOf, sheetCaption, type PageRecord } from './sheets';
import { createSheetsStore } from './sheetsStore';

const B = '/mfp/hpm477';
const rec = (serial: number, o: Partial<PageRecord> = {}): PageRecord =>
  ({ serial, image: `p${String(serial).padStart(6, '0')}-cmyk.png`, state: 'delivered', taken: false, run: 1, sheet: serial, side: 1, duplex: false, ...o });

describe('groupSheets', () => {
  it('orders sheets newest first', () => {
    const s = groupSheets([rec(1), rec(2), rec(3)], B);
    expect(s.map((x) => x.newest)).toEqual([3, 2, 1]);
  });

  it('groups both sides of a duplex sheet into one sheet, front first', () => {
    const s = groupSheets([
      rec(1, { sheet: 1, duplex: true, face: 'back', side: 1 }),
      rec(2, { sheet: 1, duplex: true, face: 'front', side: 2 }),
      rec(3, { sheet: 2 }),
    ], B);
    expect(s).toHaveLength(2);
    expect(s[1].pages.map((p) => [p.serial, p.face])).toEqual([[2, 'front'], [1, 'back']]);
    expect(s[1].newest).toBe(2);
    expect(s[0].pages[0].face).toBeNull();
  });

  it('keeps sheets of different runs apart even with the same sheet number', () => {
    expect(groupSheets([rec(1, { run: 1, sheet: 1 }), rec(2, { run: 2, sheet: 1 })], B)).toHaveLength(2);
  });

  it('treats a page with no sheet as a lone sheet', () => {
    const s = groupSheets([rec(1, { sheet: null }), rec(2, { sheet: null })], B);
    expect(s.map((x) => x.key)).toEqual(['p2', 'p1']);
  });

  it('marks what is still in the bin, taken pages stay listed', () => {
    const s = groupSheets([rec(1, { taken: '2026-12-20' }), rec(2)], B);
    expect(s.map((x) => x.inBin)).toEqual([true, false]);
  });

  it('a duplex sheet is in the bin while either side is', () => {
    const s = groupSheets([rec(1, { sheet: 1, duplex: true, face: 'front', taken: 'x' }), rec(2, { sheet: 1, duplex: true, face: 'back' })], B);
    expect(s[0].inBin).toBe(true);
  });

  it('skips pages with no image (jammed) and survives null input', () => {
    expect(groupSheets([rec(1, { image: null, state: 'jammed' })], B)).toEqual([]);
    expect(groupSheets(null, B)).toEqual([]);
  });

  it('builds the image url under /pages/', () => {
    expect(groupSheets([rec(1)], B)[0].pages[0].url).toBe('/mfp/hpm477/pages/p000001-cmyk.png');
    expect(pageUrl(B, 'a b.png')).toBe('/mfp/hpm477/pages/a%20b.png');
  });
});

describe('sender (E6 hook)', () => {
  it('is undefined until the records carry one', () => {
    expect(senderOf(rec(1))).toBeUndefined();
    expect(groupSheets([rec(1)], B)[0].sender).toBeUndefined();
  });
  it('is read from the record once E6 adds it', () => {
    expect(groupSheets([rec(1, { sender: 'ubuntu' })], B)[0].sender).toBe('ubuntu');
  });
});

describe('sheetCaption', () => {
  it('names the position and the sides', () => {
    const [one, two] = groupSheets([rec(1), rec(2, { sheet: 5, duplex: true, face: 'front' }), rec(3, { sheet: 5, duplex: true, face: 'back' })], B);
    expect(sheetCaption(one, 0, 2)).toBe('Sheet 1 of 2, front and back');
    expect(sheetCaption(two, 1, 2)).toBe('Sheet 2 of 2');
  });
});

describe('sheets store', () => {
  it('lists from records and notifies only on change', () => {
    const st = createSheetsStore(B);
    let n = 0;
    st.subscribe(() => { n += 1; });
    st.setRecords([rec(1)]);
    st.setRecords([rec(1)]);
    expect(n).toBe(1);
    expect(st.snapshot().listing).toHaveLength(1);
  });

  it('opens, pages within bounds, ignores an empty open, and closes', () => {
    const st = createSheetsStore(B);
    st.setRecords([rec(1), rec(2)]);
    const all = st.snapshot().listing;
    st.open([], 0, 'taken');
    expect(st.snapshot().viewer).toBeNull();
    st.open(all, 9, 'list');
    expect(st.snapshot().viewer?.at).toBe(1);
    st.show(0);
    expect(st.snapshot().viewer?.at).toBe(0);
    st.show(2);
    expect(st.snapshot().viewer?.at).toBe(0);
    st.close();
    expect(st.snapshot().viewer).toBeNull();
  });
});
