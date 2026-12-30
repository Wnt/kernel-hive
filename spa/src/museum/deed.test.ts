import { expect, it } from 'vitest';
import { deedOf } from './deed';
import type { Thing } from './hall/tour';

const about = { name: 'System 1', room: '1984', units: 1, uses: () => true };
const machine: Thing = { kind: 'machine', part: 1, station: 'macsys1' };
const body: Thing = { kind: 'apart', part: 1, station: 'macsys1', unit: { unit: 'mac128k', name: 'Computer', open: 1 }, body: true };

it('says what a click on a machine does', () => {
  expect(deedOf(machine, about)).toEqual({ label: 'Use it', quiet: true, words: 'Use System 1' });
  expect(deedOf(machine, { ...about, uses: () => false }).label).toBe('Read about it');
  expect(deedOf(body, about)).toEqual({ label: 'Take it apart', quiet: true, words: 'Take System 1 apart' });
  expect(deedOf(body, { ...about, units: 2 }).label).toBe('Take apart: Computer');
});

it('leaves to a card what is written on it', () => {
  expect(deedOf({ ...machine, kind: 'card' }, about).label).toBeNull();
  expect(deedOf(null, about)).toEqual({ label: null, quiet: false, words: '' });
});
