import { describe, expect, it } from 'vitest';
import { inShort, wrap } from './paper';

const measure = (text: string) => text.length;

describe('text on a card', () => {
  it('breaks between words', () => {
    expect(wrap(measure, 'one two three four', 9, 5)).toEqual(['one two', 'three', 'four']);
  });

  it('ends in an ellipsis where it does not fit, and never on a comma', () => {
    expect(wrap(measure, 'one two, three four', 9, 1)).toEqual(['one two…']);
    expect(wrap(measure, 'one two three four five six', 9, 2)).toEqual(['one two', 'three…']);
  });

  it('keeps the last line whole when all of it fits', () => {
    expect(wrap(measure, 'one two three', 9, 2)).toEqual(['one two', 'three']);
  });
});

describe('the few words on a card', () => {
  const long = 'and on it went '.repeat(12);

  it('are the whole note when it is short, or else its first sentence', () => {
    expect(inShort('The other Indy. Same case, faster chip.')).toBe('The other Indy. Same case, faster chip.');
    expect(inShort(`The other Indy. Same case, ${long}`)).toBe('The other Indy.');
  });

  it('stop at the dash when the sentence is long', () => {
    expect(inShort(`A desktop in 64 KB — ${long}`)).toBe('A desktop in 64 KB.');
    expect(inShort(`A phone running its own firmware: ${long}`)).toBe('A phone running its own firmware.');
  });

  it('are left out when they are too long or cut in the middle', () => {
    expect(inShort(long)).toBe('');
    expect(inShort(`A simulator (build 327. The last one). ${long}`)).toBe('');
  });
});
