import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it } from 'vitest';
import type { DeviceHardware } from '../../deviceTypes';
import { SoundToggle } from './SoundToggle';
import type { SoundView } from './soundStore';

const drawn = (v: Partial<SoundView>) => {
  const view: SoundView = { on: true, volume: 0.6, waiting: false, supported: true, ...v };
  const sound = { subscribe: () => () => {}, snapshot: () => view, setOn: () => {}, setVolume: () => {} };
  return renderToStaticMarkup(createElement(SoundToggle, { hardware: { sound } as unknown as DeviceHardware }));
};
const words = (html: string) => html.replace(/<[^>]*>/g, '');

describe('the printer sound button', () => {
  it('says the same before and after the first press, so the row of buttons stands still', () => {
    expect(words(drawn({ waiting: true }))).toBe('Sound on');
    expect(words(drawn({ waiting: false }))).toBe('Sound on');
    expect(drawn({ waiting: true })).toContain('at your first click');
  });
  it('keeps the volume in its place while the sound is off', () => {
    expect(words(drawn({ on: false }))).toBe('Sound off');
    expect(drawn({ on: false })).toMatch(/type="range"[^>]*disabled/);
  });
});
