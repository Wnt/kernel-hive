import { describe, expect, it, vi } from 'vitest';
import { m477PortFlags } from '../ui/device/hpm477/hardware';
import type { M477State } from '../ui/device/hpm477/logic';
import { groupSheets } from '../ui/device/hpm477/sheets';
import { SPOTS } from './hall/printerParts';
import { callsOf, jobOf, leafOf, offerOf, onScanner, refusalOf, sheetsFrom, type Going } from './printouts';

const running = (hw = {}, engine = {}) => m477PortFlags({ phase: 'ready', power: 'on', responsive: true, hw, engine, scanner: { models: true } } as M477State, null, {});
const spot = (name: string) => SPOTS.find((one) => one.name === name)?.parts;

describe('what the parts of the printer do', () => {
  it('opens a shut door and shuts an open one, wherever it is taken hold of', () => {
    expect(offerOf(spot('door'), running())?.action).toEqual({ call: 'door', body: { name: 'front', open: true } });
    const open = running({ doors: { front: true } });
    expect(offerOf(spot('door'), open)?.action.body).toEqual({ name: 'front', open: false });
    expect(offerOf(spot('tray1'), open)?.action.body).toEqual({ name: 'front', open: false });
    expect(offerOf(spot('tray1'), running())?.action).toEqual({ call: 'paper', body: { tray: 1, level: 100 } });
  });

  it('offers only the power button while the printer is off', () => {
    const off = m477PortFlags({ phase: 'stopped', power: 'off' } as M477State, null, {});
    const offered = SPOTS.filter(({ parts }) => offerOf(parts, off)).map(({ name }) => name);
    expect(offered).toEqual(['power', 'lid']);
  });

  it('names a use for every part of the station page there is on the model', () => {
    const known = new Set(SPOTS.flatMap(({ parts = [] }) => parts));
    for (const part of ['mini-key-home', 'power', 'bin', 'feeder', 'lid', 'tray1', 'tray2', 'paper2', 'rear-door', 'cord']) expect(known).toContain(part);
  });

  it('calls for the door that a paper jam is behind', () => {
    expect(callsOf(running({}, { stuck: [{ access: 'rear' }] }))).toEqual(['rear-door']);
    expect(callsOf(running())).toEqual([]);
  });
});

describe('whose sheets they are', () => {
  const sheets = groupSheets([
    { serial: 1, image: 'a.png', source: 'network', station: 'win95', job: 4 },
    { serial: 2, image: 'b.png', source: 'network', station: 'win95', job: 5 },
    { serial: 3, image: 'c.png', source: 'network', station: 'irix', job: 6 },
    { serial: 4, image: 'd.png' },
  ], '/mfp/hpm477');

  it('shows beside a machine only what was printed from it since', () => {
    expect(sheetsFrom(sheets, 'win95', new Set([5, 6])).map(({ job }) => job)).toEqual([5]);
  });

  it('shows there the copies and reports made at the printer since, too', () => {
    const more = groupSheets([
      { serial: 1, image: 'a.png', source: 'copy', job: 4 },
      { serial: 2, image: 'b.png', source: 'network', station: 'win2000', job: 5 },
      { serial: 3, image: 'c.png', source: 'copy', job: 6 },
      { serial: 4, image: 'd.png', source: 'network', station: 'irix', job: 7 },
      { serial: 5, image: 'e.png', source: 'local', job: 8 },
      { serial: 6, image: 'f.png' },
    ], '/mfp/hpm477');
    expect(sheetsFrom(more, 'win2000', new Set([5])).map(({ job }) => job)).toEqual([8, 6, 5]);
    expect(sheetsFrom(more, 'win2000', new Set())).toEqual([]);
  });

  it('reads the job out of a print notice, and the sender off a sheet', () => {
    expect(jobOf('2026-12-23T07:00:00#12')).toBe(12);
    expect(jobOf('odd')).toBeNull();
    const leaf = leafOf(sheets[1], () => 'IRIX');
    expect(leaf.words).toContain('IRIX');
    expect(leaf.pages).toEqual(['/mfp/hpm477/pages/c.png']);
  });
});

describe('what lies on the scanner', () => {
  const sheets = groupSheets([
    { serial: 1, image: 'p000001-cmyk.png' }, { serial: 2, image: 'p000002-cmyk.png' }, { serial: 12, image: 'p000012-cmyk.png' },
  ], '/mfp/hpm477');
  const going = (...all: [string, Going][]) => new Map(all);

  it('is found among the sheets by the page it was made of', () => {
    const { on, other } = onScanner(sheets, 'sheet-1735212345-p000012', [{ front: 'sheet-1735212346-p000001' }, { front: 'letter' }]);
    expect([...on]).toEqual([['p1', 'feeder'], ['p12', 'glass']]);
    expect(other).toBeNull();
  });

  it('is something else when it is a document, or a sheet that is gone from the list', () => {
    expect(onScanner(sheets, 'letter', [])).toEqual({ on: new Map(), other: 'letter' });
    expect(onScanner(sheets, 'sheet-1-p000099', []).other).toBe('sheet-1-p000099');
    expect(onScanner(sheets, 'letter', [], going(['letter', 'pile'])).other).toBeNull();
  });

  it('is what the visitor has just put there, before the printer says so', () => {
    expect([...onScanner(sheets, 'sheet-1-p000001', [], going(['p2', 'glass'])).on]).toEqual([['p2', 'glass']]);
    expect(onScanner(sheets, 'letter', [], going(['p2', 'glass']))).toEqual({ on: new Map([['p2', 'glass']]), other: null });
    expect(onScanner(sheets, 'sheet-1-p000001', [], going(['p1', 'pile']))).toEqual({ on: new Map(), other: null });
  });
});

describe('a sheet the scanner will not have', () => {
  it('is spoken of without the names of files or the insides of the printer', () => {
    const warn = vi.spyOn(console, 'warn').mockReturnValue();
    expect(refusalOf(null)).toBe('The scanner is busy');
    expect(refusalOf('the feeder is full')).toBe('The feeder is full');
    expect(refusalOf('too much writing for one page')).toBe('There is too much written on this sheet');
    expect(warn).not.toHaveBeenCalled();
    for (const said of ['p000001-cmyk.png: 1280 x 1600 is larger than A4', 'original sheet-1-p000001 at 150 dpi: no', 'no such page image']) {
      expect(refusalOf(said)).toBe('The scanner did not take the sheet');
    }
    expect(warn).toHaveBeenCalledTimes(3);
    warn.mockRestore();
  });
});
