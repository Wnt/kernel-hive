import { describe, expect, it } from 'vitest';
import type { Drive } from './machines';
import { Voice, type Kit } from './voice';

const param = () => ({ value: 1, setValueAtTime: () => {}, linearRampToValueAtTime: () => {}, cancelScheduledValues: () => {} });
const node = () => ({ connect: (to: unknown) => to });
const kit: Kit = { source: 'x', rpm: 5400, start: [0, 1], loop: [1, 1], stop: [2, 1], one: [[3, 0.05], [4, 0.05]] };

function made(own: Partial<Drive>, of = kit) {
  const sounds: { at: number; from: number; playbackRate: { value: number } }[] = [];
  const ctx = {
    createGain: () => ({ ...node(), gain: param() }),
    createBufferSource: () => {
      const start = (at: number, from: number) => { Object.assign(sound, { at, from }); };
      const sound = { ...node(), at: 0, from: 0, playbackRate: param(), stop: () => {}, start };
      sounds.push(sound);
      return sound;
    },
  } as unknown as BaseAudioContext;
  return { sounds, voice: new Voice(ctx, {} as AudioNode, {} as AudioBuffer, of, own, () => 0) };
}

describe('the voice of a drive', () => {
  it('turns as fast as this disk does, not the recorded one', () => {
    const { sounds, voice } = made({ rpm: 10800 });
    voice.turn(1, true);
    expect(sounds.map((sound) => sound.playbackRate.value)).toEqual([2, 2]);
    expect(sounds[1].at).toBeCloseTo(1.44);
  });

  it('lands when the arm of this disk is there, and has a pitch of its own', () => {
    const { sounds, voice } = made({ seek: [3, 12], head: 0.8 });
    voice.seek(1, 0, 1024 / 3);
    expect(sounds.map(({ at }) => at)).toEqual([1, expect.closeTo(1.012) as number]);
    expect(sounds[1].playbackRate.value).toBe(0.8);
  });

  it('steps at the pace of this drive', () => {
    const { sounds, voice } = made({ step: 20 }, { ...kit, one: undefined, step: [[3, 0.05]] });
    voice.seek(1, 0, 3);
    expect(sounds.map(({ at }) => at)).toEqual([1, expect.closeTo(1.02) as number, expect.closeTo(1.04) as number]);
  });
});
