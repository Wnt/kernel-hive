import { afterEach, describe, expect, it, vi } from 'vitest';
import { hush, isHushed, onHush } from './hush';
import { AudioPlayer } from './streamClient/audioPlayer';

type Inside = { audioCtx: unknown; audioGain: { gain: { value: number } } };
function player() {
  const one = new AudioPlayer(() => {});
  const inside = one as unknown as Inside;
  inside.audioCtx = { state: 'running', currentTime: 1, close: async () => {} };
  inside.audioGain = { gain: { value: 0 }, disconnect() {} } as Inside['audioGain'];
  return { one, gain: inside.audioGain.gain };
}

describe('the switch for every sound', () => {
  afterEach(() => hush(false));

  it('tells of a change once, until one has heard enough', () => {
    const heard = vi.fn();
    const stop = onHush(heard);
    hush(true);
    hush(true);
    expect(isHushed()).toBe(true);
    expect(heard).toHaveBeenCalledTimes(1);
    stop();
    hush(false);
    expect(heard).toHaveBeenCalledTimes(1);
  });

  it('silences a machine that sounds, and gives its sound back', () => {
    const { one, gain } = player();
    one.setEnabled(true);
    expect(gain.value).toBe(1);
    hush(true);
    expect(gain.value).toBe(0);
    one.setEnabled(true); // as every press at the machine does
    expect(gain.value).toBe(0);
    hush(false);
    expect(gain.value).toBe(1);
    one.dispose();
  });

  it('does not wake a machine whose own sound is off', () => {
    const { one, gain } = player();
    one.setEnabled(false);
    hush(true);
    hush(false);
    expect(gain.value).toBe(0);
    one.dispose();
  });
});
