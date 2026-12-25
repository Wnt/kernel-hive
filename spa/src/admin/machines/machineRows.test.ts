import { describe, expect, it } from 'vitest';
import { question, shownMachines } from './machineRows';
import type { Access, Machine } from './machinesApi';

const row = (id: string, access: Access): Machine => ({ id, access, movedAt: '', machine: 'active' });
const ROWS = [row('irix', 'everyone'), row('win11', 'invited'), row('aix432', 'everyone')];
const NAMES = new Map([['irix', 'IRIX'], ['aix432', 'IBM RS/6000'], ['win11', 'Windows 11']]);

describe('shownMachines', () => {
  it('puts what is not open to everyone first, then goes by name', () => {
    expect(shownMachines(ROWS, NAMES, '').map(({ id }) => id)).toEqual(['win11', 'aix432', 'irix']);
  });
  it('finds by name and by id', () => {
    expect(shownMachines(ROWS, NAMES, ' ibm').map(({ id }) => id)).toEqual(['aix432']);
    expect(shownMachines(ROWS, NAMES, 'AIX').map(({ id }) => id)).toEqual(['aix432']);
  });
});

describe('question', () => {
  it('is asked only when the move takes the machine from somebody', () => {
    expect(question('Lisa', 'everyone', 'nobody')).toContain('Lisa');
    expect(question('Lisa', 'invited', 'nobody')).toContain('Lisa');
    expect(question('Lisa', 'everyone', 'invited')).toContain('Lisa');
    expect(question('Lisa', 'nobody', 'invited')).toBeNull();
    expect(question('Lisa', 'invited', 'everyone')).toBeNull();
  });
});
