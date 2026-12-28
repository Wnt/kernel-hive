import { describe, expect, it } from 'vitest';
import { countCanPrint, matchesCanPrint, printChipLabel, printChipTitle } from './printPlane';

describe('printPlane', () => {
  it('labels a client and the printer, and nothing else', () => {
    expect(printChipLabel({ print: 'client' })).toBe('Prints');
    expect(printChipTitle({ print: 'client' })).toMatch(/museum’s HP printer/);
    expect(printChipLabel({ print: 'printer' })).toBe('Network printer');
    expect(printChipTitle({ print: 'printer' })).toMatch(/other machines print on/);
    expect(printChipLabel({})).toBeNull();
    expect(printChipTitle({})).toBeNull();
  });

  it('"Can print" matches clients only', () => {
    expect(matchesCanPrint({ print: 'client' })).toBe(true);
    expect(matchesCanPrint({ print: 'printer' })).toBe(false);
    expect(matchesCanPrint({})).toBe(false);
  });

  it('counts clients so the toggle can hide itself at zero', () => {
    expect(countCanPrint([{}, { print: 'printer' }])).toBe(0);
    expect(countCanPrint([{ print: 'client' }, {}, { print: 'client' }])).toBe(2);
  });
});
