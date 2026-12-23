import { describe, expect, it } from 'vitest';
import { m477PortFlags } from '../ui/device/hpm477/hardware';
import type { M477State } from '../ui/device/hpm477/logic';
import { groupSheets } from '../ui/device/hpm477/sheets';
import { SPOTS } from './hall/printerParts';
import { callsOf, jobOf, leafOf, offerOf, sheetsFrom } from './printouts';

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

  it('reads the job out of a print notice, and the sender off a sheet', () => {
    expect(jobOf('2026-12-23T07:00:00#12')).toBe(12);
    expect(jobOf('odd')).toBeNull();
    const leaf = leafOf(sheets[1], () => 'IRIX');
    expect(leaf.words).toContain('IRIX');
    expect(leaf.pages).toEqual(['/mfp/hpm477/pages/c.png']);
  });
});
