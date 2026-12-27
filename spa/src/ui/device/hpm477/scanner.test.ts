import { describe, expect, it, vi } from 'vitest';
import { createM477Hardware } from './hardware';
import {
  canScan, DEFAULT_SETTINGS, feederBody, glassBody, readLibrary, readScans, scanBody, scanCaption, scanProgress,
} from './scanner';
import { createScannerStore } from './scannerStore';

const B = '/mfp/hpm477';
const LIB = {
  dpi: 150, paper: 'A4',
  items: [
    { name: 'letter', title: 'A typed memo', w: 1240, h: 1754, preview: '/originals/letter.png' },
    { name: 'chart', title: 'A bar chart', preview: '/originals/chart.png' },
    { name: '../etc', title: 'not ours' },
  ],
  glass: { original: null, source: 'empty' }, feeder: [], runtime: true, notes: [],
};
const SCANS = {
  scans: [
    { id: 1, time: 't1', source: 'glass', color: 'grey', res: 75, duplex: false, original: 'chart',
      images: [{ file: 'scan-0001-1.jpg', url: '/scans/scan-0001-1.jpg', w: 620, h: 877, bytes: 9000 }], s: 8.3, jobs: 1 },
    { id: 2, source: 'feeder', color: 'color', res: 200, original: [{ front: 'letter' }, { front: 'chart' }, { front: 'table' }],
      images: [1, 2, 3].map((n) => ({ file: `scan-0002-${n}.jpg` })) },
    { id: 3, source: 'glass', original: 'x', images: [{ file: '../../secret.jpg' }] },
  ],
  keep: 20, running: false,
};

describe('scanner bodies', () => {
  it('lays a library document on the glass or takes it off', () => {
    expect(glassBody('letter')).toEqual({ original: 'letter' });
    expect(glassBody(null)).toEqual({ original: null });
    expect(() => glassBody('passwd')).toThrow();
  });

  it('stacks sheets for the feeder, one- or two-sided, and takes them out', () => {
    expect(feederBody([{ front: 'chart' }, { front: 'letter', back: 'table' }])).toEqual({
      documents: ['chart', { front: 'letter', back: 'table' }] });
    expect(feederBody([])).toEqual({ sheets: 0 });
    expect(() => feederBody([{ front: 'nope' }])).toThrow();
    expect(() => feederBody(Array.from({ length: 51 }, () => ({ front: 'chart' })))).toThrow();
  });

  it('asks for a scan to the browser, two-sided only from the feeder', () => {
    expect(scanBody(DEFAULT_SETTINGS)).toEqual({ dest: 'browser', source: 'glass', color: 'color', res: 200, duplex: false });
    expect(scanBody({ source: 'glass', color: 'grey', res: 75, duplex: true }).duplex).toBe(false);
    expect(scanBody({ source: 'feeder', color: 'grey', res: 300, duplex: true }))
      .toEqual({ dest: 'browser', source: 'feeder', color: 'grey', res: 300, duplex: true });
  });

  it('says why a scan cannot start', () => {
    expect(canScan(DEFAULT_SETTINGS, null, [], false)).toMatch(/glass first/);
    expect(canScan({ ...DEFAULT_SETTINGS, source: 'feeder' }, 'letter', [], false)).toMatch(/feeder first/);
    expect(canScan(DEFAULT_SETTINGS, 'letter', [], true)).toMatch(/running/);
    expect(canScan(DEFAULT_SETTINGS, 'letter', [], false)).toBeNull();
  });
});

describe('scanner answers', () => {
  it('reads the library under the station base and drops names it does not know', () => {
    const lib = readLibrary(LIB, B);
    expect(lib.map((o) => o.name)).toEqual(['letter', 'chart']);
    expect(lib[0]).toEqual({ name: 'letter', title: 'A typed memo', preview: '/mfp/hpm477/originals/letter.png' });
    expect(readLibrary(null, B)).toEqual([]);
  });

  it('reads the scans newest first with strict file names', () => {
    const s = readScans(SCANS, B);
    expect(s.map((x) => x.id)).toEqual([2, 1]);
    expect(s[1].images[0].url).toBe('/mfp/hpm477/scans/scan-0001-1.jpg');
    expect(s[0].images).toHaveLength(3);
    expect(s[0].what).toBe('3 sheets');
    expect(scanCaption(s[1])).toBe('Scan 1, from the glass (chart): 1 image, 75 dpi, grey');
    expect(scanCaption(s[1], readLibrary(LIB, B))).toBe('Scan 1, from the glass (A bar chart): 1 image, 75 dpi, grey');
    expect(scanCaption(s[0])).toBe('Scan 2, from the feeder (3 sheets): 3 images, 200 dpi');
  });

  it('words the progress of a scan and of a copy', () => {
    expect(scanProgress(null)).toBe('');
    expect(scanProgress({ dest: 'browser', state: 'running' })).toBe('Scanning…');
    expect(scanProgress({ dest: 'browser', state: 'running', images: 2 })).toBe('Scanning… 2 images so far.');
    expect(scanProgress({ dest: 'browser', state: 'running', note: 'the scanner is not ready yet, trying again' }))
      .toMatch(/warming up/);
    expect(scanProgress({ dest: 'browser', state: 'running', note: 'proving the scanner with a scan of the glass first' }))
      .toMatch(/quick scan of the glass/);
    expect(scanProgress({ dest: 'browser', state: 'done', images: 3, s: 25.6 })).toBe('Scanned 3 images in 26 s.');
    expect(scanProgress({ dest: 'browser', state: 'failed', error: 'no page' })).toBe('The scan failed: no page.');
    expect(scanProgress({ dest: 'copy', state: 'running', pages: 1 })).toBe('Copying… 1 page out so far.');
    expect(scanProgress({ dest: 'copy', state: 'done', pages: 1 })).toBe('The copy is in the output bin (1 page).');
  });
});

/** A front end in a box: answers the scanner's calls and records the POSTs. */
function fakeUnit() {
  const posts: { path: string; body: unknown }[] = [];
  const reply = (code: number, obj: unknown) =>
    Promise.resolve(new Response(JSON.stringify(obj), { status: code, headers: { 'Content-Type': 'application/json' } }));
  const call = vi.fn((path: string, init?: RequestInit) => {
    if (init?.method === 'POST') {
      const body = JSON.parse(String(init.body)) as Record<string, unknown>;
      posts.push({ path, body });
      if (path === '/api/scan') return reply(200, { dest: 'browser', id: 7, state: 'running' });
      if (path === '/api/glass' && body.original === 'photo') return reply(409, { error: 'the unit is not ready' });
      return reply(200, {});
    }
    if (path === '/api/originals') return reply(200, LIB);
    if (path === '/api/scans') return reply(200, SCANS);
    return reply(404, {});
  });
  return { call, posts };
}

describe('scannerStore', () => {
  it('loads the library and the scans, and follows the unit', async () => {
    const { call } = fakeUnit();
    const s = createScannerStore({ base: B, call, refresh: () => {} });
    s.setUnit({ models: false }, null);
    expect(call).not.toHaveBeenCalled();     // nothing to fetch for a unit without the scanner
    s.setUnit({ models: true, originals: true, glass: { original: 'letter' }, feeder: { documents: [{ front: 'chart' }] } }, null);
    await vi.waitFor(() => expect(s.snapshot().library).toHaveLength(2));
    await vi.waitFor(() => expect(s.snapshot().scans.map((x) => x.id)).toEqual([2, 1]));
    expect(s.snapshot()).toMatchObject({ ready: true, glass: 'letter', feeder: [{ front: 'chart' }] });
    const before = s.snapshot();
    s.setUnit({ models: true, originals: true, glass: { original: 'letter' }, feeder: { documents: [{ front: 'chart' }] } }, null);
    expect(s.snapshot()).toBe(before);  // the same object until something changed
  });

  it('puts a document on the glass and says why when the printer refuses', async () => {
    const { call, posts } = fakeUnit();
    const refresh = vi.fn();
    const s = createScannerStore({ base: B, call, refresh });
    s.open({ kind: 'glass' });
    expect(await s.putOnGlass('letter')).toBe(true);
    expect(posts[posts.length - 1]).toEqual({ path: '/api/glass', body: { original: 'letter' } });
    expect(s.snapshot().glass).toBe('letter');
    expect(refresh).toHaveBeenCalled();
    expect(await s.putOnGlass('photo')).toBe(false);
    expect(s.snapshot().error).toBe('the unit is not ready');
    s.close();
    expect(s.snapshot()).toMatchObject({ dialog: null, error: null });
  });

  it('loads the feeder and sets the scan to read it, two-sided when the sheets have backs', async () => {
    const { call, posts } = fakeUnit();
    const s = createScannerStore({ base: B, call, refresh: () => {} });
    await s.loadFeeder([{ front: 'letter', back: 'chart' }, { front: 'table' }]);
    expect(posts[posts.length - 1]).toEqual({ path: '/api/feeder', body: { documents: [{ front: 'letter', back: 'chart' }, 'table'] } });
    expect(s.snapshot().settings).toMatchObject({ source: 'feeder', duplex: true });
    await s.loadFeeder([]);
    expect(posts[posts.length - 1]).toEqual({ path: '/api/feeder', body: { sheets: 0 } });
  });

  it('opens its own scan in the viewer when the unit says it is done', async () => {
    const { call, posts } = fakeUnit();
    const s = createScannerStore({ base: B, call, refresh: () => {} });
    s.settle({ res: 300, color: 'grey' });
    expect(await s.scan()).toBe(true);
    expect(posts[posts.length - 1]).toEqual({ path: '/api/scan', body: { dest: 'browser', source: 'glass', color: 'grey', res: 300, duplex: false } });
    expect(s.snapshot().progress?.state).toBe('running');
    // the unit's list will hold scan 7 once it is done
    SCANS.scans.push({ id: 7, source: 'glass', color: 'grey', res: 300, duplex: false, original: 'letter',
      images: [{ file: 'scan-0007-1.jpg', url: '', w: 2480, h: 3508, bytes: 1 }], s: 8, jobs: 1, time: 't7' });
    try {
      s.setUnit({ models: true, originals: true }, { dest: 'browser', id: 7, state: 'done', images: 1, files: ['/scans/scan-0007-1.jpg'] });
      await vi.waitFor(() => expect(s.snapshot().dialog).toEqual({ kind: 'view', id: 7 }));
      expect(s.snapshot().scans[0].id).toBe(7);
    } finally {
      SCANS.scans.pop();
    }
  });
});

describe('a printed sheet for the scanner', () => {
  const page = { page: 'p000012-cmyk.png', marks: [{ pen: 'ball', at: [1, 2, 3, 4] }] };
  it('waits for the scanner that runs, and then knows its name', async () => {
    vi.useFakeTimers();
    try {
      const answers = [new Response('{"error":"the scanner is running"}', { status: 409 }), new Response('{"original":"sheet-1-p000012"}')];
      const call = vi.fn((_path: string, _init?: RequestInit) => Promise.resolve(answers.shift()!));
      const store = createScannerStore({ base: B, call, refresh: () => {} });
      const laid = store.lay('glass', page, page);
      await vi.runAllTimersAsync();
      expect(await laid).toBe(true);
      expect(call).toHaveBeenCalledTimes(2);
      // The glass has one side.
      expect(JSON.parse(call.mock.calls[1][1]!.body as string)).toEqual({ on: 'glass', front: page });
      expect(store.snapshot()).toMatchObject({ glass: 'sheet-1-p000012', error: null });
    } finally { vi.useRealTimers(); }
  });
});

describe('a sheet of another printer for the scanner', () => {
  it('goes there as its picture, and once more when it follows the last one too soon', async () => {
    vi.useFakeTimers();
    try {
      const answers = [new Response('{}', { status: 429 }), new Response('{"original":"sheet-2-paper","feeder":{"documents":[{"front":"sheet-2-paper"}]}}'), new Response('{"error":"the feeder is full"}', { status: 400 })];
      const call = vi.fn((_path: string, _init?: RequestInit) => Promise.resolve(answers.shift()!));
      const store = createScannerStore({ base: B, call, refresh: () => {} });
      const picture = new Blob(['rows']);
      const laid = store.layPicture('feeder', picture);
      await vi.runAllTimersAsync();
      expect(await laid).toBe('sheet-2-paper');
      expect(call.mock.calls[1]).toEqual(['/api/paper/feeder', { method: 'POST', body: picture }]);
      expect(store.snapshot().feeder).toEqual([{ front: 'sheet-2-paper' }]);
      expect(await store.layPicture('feeder', picture)).toBeNull();
      expect(store.snapshot().error).toBe('the feeder is full');
    } finally { vi.useRealTimers(); }
  });
});

describe('the drawing opens the scanner', () => {
  const state = { phase: 'ready', power: 'on', responsive: true, scanner: { models: true, originals: true, glass: { original: null }, feeder: { sheets: 0, loaded: false, documents: [] } } };
  const port = () => {
    const { call, posts } = fakeUnit();
    const fetchFn = vi.fn((url: string, init?: RequestInit) => {
      const path = url.slice(B.length);
      if (path === '/api/state') return Promise.resolve(new Response(JSON.stringify(state)));
      if (path === '/api/pages') return Promise.resolve(new Response('{"tray":[]}'));
      return call(path, init);
    }) as unknown as typeof fetch;
    return { hw: createM477Hardware({ base: B, fetchFn, pollMs: 60_000 }), posts };
  };

  it('lifting the lid chooses a document for the glass; the feeder part chooses its sheets', async () => {
    const { hw, posts } = port();
    const off = hw.subscribe(() => {});
    try {
      await vi.waitFor(() => expect(hw.scanner.snapshot().ready).toBe(true));
      hw.act({ call: 'ui', body: { lid: true } });
      expect(hw.scanner.snapshot().dialog).toEqual({ kind: 'glass' });
      expect(hw.snapshot().lidOpen).toBe(true);
      hw.scanner.close();
      hw.act({ call: 'feeder', body: { sheets: 1 } });
      expect(hw.scanner.snapshot().dialog).toEqual({ kind: 'feeder' });
      expect(posts).toEqual([]);           // nothing sent until the visitor chose
      hw.act({ call: 'feeder', body: { sheets: 0 } });   // take it out: straight to the unit
      await vi.waitFor(() => expect(posts[posts.length - 1]).toEqual({ path: '/api/feeder', body: { sheets: 0 } }));
    } finally {
      off();
    }
  });
});
