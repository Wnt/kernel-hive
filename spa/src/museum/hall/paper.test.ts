import { describe, expect, it } from 'vitest';
import { wrap } from './paper';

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
