import { describe, expect, it } from 'vitest';
import { cardButtons } from './hall/paper';
import { pinch } from './input';
import { labelAt } from './labelAt';

const phone: [number, number] = [384, 760];

describe('the label of a part', () => {
  it('stands above the part, its line ending at its foot', () => {
    expect(labelAt([190, 400], [200, 60], phone)).toEqual({ left: 90, top: 276, end: [190, 336] });
  });

  it('goes below a part near the top, and stays in the picture', () => {
    const { left, top, end } = labelAt([380, 80], [200, 60], phone);
    expect([left, top]).toEqual([172, 144]);
    expect(end).toEqual([360, 144]);
  });
});

describe('the buttons of a card', () => {
  it('lie under each other without touching, on the card', () => {
    for (const count of [1, 2, 3, 4]) {
      const all = cardButtons(count);
      expect(all).toHaveLength(count);
      expect(all[count - 1].bottom).toBeLessThan(681);
      all.slice(1).forEach(({ top }, i) => expect(top).toBeGreaterThan(all[i].bottom));
    }
  });
});

describe('two fingers', () => {
  it('that move apart enlarge the picture round the point between them', () => {
    const fingers = new Map<number, [number, number]>([[1, [100, 100]], [2, [200, 100]]]);
    expect(pinch(fingers, { pointerId: 2, clientX: 300, clientY: 100 }))
      .toEqual({ by: 2, from: [150, 100], to: [200, 100] });
  });
});
