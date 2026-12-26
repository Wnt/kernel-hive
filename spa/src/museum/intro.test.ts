import { describe, expect, it } from 'vitest';
import page from '../../index.html?raw';
import app from '../App.tsx?raw';

describe('the intro in index.html', () => {
  it('knows every address that is not the museum', () => {
    const [, others] = /\\\/\(([a-z|]+)\)\(/.exec(page)!;
    const routes = [...app.matchAll(/path="\/([a-z]+)/g)].map(([, first]) => first);
    const museum = ['museum'];
    expect(new Set(others.split('|'))).toEqual(new Set(routes.filter((one) => !museum.includes(one))));
  });
});
