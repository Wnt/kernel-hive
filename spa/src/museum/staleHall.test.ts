import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { HallGone } from './patiently';
import { renewPage } from './staleHall';

const gone = new HallGone('room3.json');
const replaceState = vi.fn();
const report = vi.fn();

const remember = (kept = new Map<string, string>()) => vi.stubGlobal('sessionStorage', {
  getItem: (key: string) => kept.get(key) ?? null,
  setItem: (key: string, value: string) => { kept.set(key, value); },
});

describe('a page whose hall is gone', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.stubGlobal('window', {
      location: { href: 'https://museum/?at=vt100&x=1' }, history: { state: null, replaceState }, __kernelHiveReportError: report,
    });
  });
  afterEach(() => vi.unstubAllGlobals());

  it('is loaded anew once, not for ever, and says each time what was missing', () => {
    remember();
    const reload = vi.fn();
    expect(renewPage(gone, undefined, reload)).toBe(true);
    expect(renewPage(gone, undefined, reload)).toBe(false);
    expect(reload).toHaveBeenCalledOnce();
    expect(replaceState).not.toHaveBeenCalled();
    expect(report.mock.calls.map(([{ source }]) => source)).toEqual(['room3.json', 'room3.json']);
  });

  it('comes back to the room the visitor is in', () => {
    remember();
    renewPage(gone, 'room:3', vi.fn());
    expect(String(replaceState.mock.calls[0][2])).toBe('https://museum/?at=room%3A3&x=1');
  });

  it('stays when the tab cannot remember that it was', () => {
    vi.stubGlobal('sessionStorage', { getItem: () => { throw new Error('blocked'); } });
    const reload = vi.fn();
    expect(renewPage(gone, 'room:3', reload)).toBe(false);
    expect(reload).not.toHaveBeenCalled();
    expect(replaceState).not.toHaveBeenCalled();
  });
});
