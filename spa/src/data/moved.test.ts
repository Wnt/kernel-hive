import { describe, expect, it } from 'vitest';
import { nowAt } from './moved';

describe('a station another one took the place of', () => {
  it('leads to that one', () => expect(nowAt('irix')).toBe('indyr4400'));
  it.each(['indyr4400', 'win11', 'constructor', ''])('leaves %s alone', (id) => expect(nowAt(id)).toBe(id));
});
