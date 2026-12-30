import { describe, expect, it } from 'vitest';
import { clean, groupJobs, groupSheets, originText, pageUrl, senderOf, sheetCaption, sheetsOut, type PageRecord } from './sheets';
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

describe('a sheet on its way out', () => {
  const unknown = (serial: number) => rec(serial, { state: 'unknown', sheet: undefined, run: 0 });
  const inside = (serial: number, sheet = serial) => rec(serial, { state: 'in-printer', sheet, run: 0 });
  const keys = (...of: Parameters<typeof sheetsOut>) => groupSheets(sheetsOut(...of), B).map(({ key }) => key);

  it('is the same sheet from its first picture to the bin', () => {
    expect(keys({ tray: [unknown(1)] })).toEqual(['p1']);
    expect(keys({ tray: [], in_printer: [inside(1)] })).toEqual(['p1']);
    expect(keys({ tray: [rec(1, { run: 0 })] })).toEqual(['p1']);
  });

  it('comes before the next one, and the other side of it is no sheet of its own', () => {
    expect(keys({ tray: [unknown(2)], in_printer: [inside(1)] })).toEqual(['p1']);
    expect(keys({ tray: [rec(1, { run: 0 }), unknown(2)] })).toEqual(['p2', 'p1']);
    const side = { run: 0, sheet: 1, duplex: true };
    expect(keys({ tray: [rec(2, { ...side, face: 'front' }), rec(1, { ...side, face: 'back' })] })).toEqual(['p1']);
  });

  it('does not come out while paper is stuck, and pages of a run that ended stay', () => {
    expect(keys({ tray: [rec(1)], in_printer: [inside(2)] }, true)).toEqual(['p1']);
    expect(keys({ tray: [1, 2].map((serial) => rec(serial, { state: 'unknown', run: null, sheet: undefined })) })).toEqual(['p2', 'p1']);
  });
});

describe('origin (E6)', () => {
  const titles: Record<string, string> = { freebsd411: 'FreeBSD 4.11', solaris: 'Solaris 9' };
  const titleOf = (id: string) => titles[id];
  const net = (o: Partial<PageRecord> = {}): Partial<PageRecord> =>
    ({ job: 4, source: 'network', sender: '10.99.0.35', station: 'freebsd411', proto: 'lpd', user: 'root', host: 'fbsd', name: 'motd', ...o });

  it('is undefined until the front end knows the job', () => {
    expect(senderOf(rec(1))).toBeUndefined();
    expect(senderOf(rec(1, { source: 'unknown' }))).toBeUndefined();
    expect(originText(groupSheets([rec(1)], B)[0].origin, titleOf)).toBeNull();
  });

  it('names the sending station, protocol, user@host and job name', () => {
    const [s] = groupSheets([rec(1, net())], B);
    expect(s.job).toBe(4);
    expect(originText(s.origin, titleOf)).toBe('Sent by FreeBSD 4.11 (LPD, root@fbsd, motd)');
    expect(originText(senderOf(rec(1, net({ proto: 'raw', user: null, host: null, name: null }))), titleOf))
      .toBe('Sent by FreeBSD 4.11 (raw 9100)');
    expect(originText(senderOf(rec(1, net({ station: null }))), titleOf)).toMatch(/^Sent by another computer on the network/);
    expect(originText(senderOf(rec(1, net({ station: 'nt4' }))), titleOf)).toMatch(/^Sent by nt4 /);
  });

  it('copies, faxes and reports', () => {
    expect(originText(senderOf(rec(1, { source: 'fax' })), titleOf)).toBe('Fax');
    expect(originText(senderOf(rec(1, { source: 'copy' })), titleOf)).toBe('Copy from the glass/feeder');
    expect(originText(senderOf(rec(1, { source: 'local' })), titleOf)).toBe('Printer report');
  });

  it('treats what a guest wrote as text: no control characters, cut short, odd ids and protocols dropped', () => {
    const o = senderOf(rec(1, net({ user: 'a\u0000b\u202e\n', name: 'x'.repeat(300), station: '../evil', proto: '<b>' })));
    const t = originText(o, titleOf) ?? '';
    expect(t).toContain('a b@fbsd');
    expect([...t].some((c) => c.charCodeAt(0) < 32 || c === '\u202e')).toBe(false);
    expect(t).toContain('…');
    expect(t.length).toBeLessThan(120);
    expect(t).toMatch(/^Sent by another computer on the network \(a b@fbsd/);
    expect(clean('<script>alert(1)</script>', 100)).toBe('<script>alert(1)</script>'); // React escapes it
  });

  it('groups consecutive sheets of one job', () => {
    const sheets = groupSheets([rec(1, net({ job: 1 })), rec(2, net({ job: 2 })), rec(3, net({ job: 2 })), rec(4)], B);
    expect(groupJobs(sheets).map((g) => [g.job, g.sheets.length, g.first])).toEqual([[null, 1, 0], [2, 2, 1], [1, 1, 3]]);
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
