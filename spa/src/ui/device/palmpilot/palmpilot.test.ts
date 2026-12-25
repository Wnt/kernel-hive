import { describe, expect, it } from 'vitest';
import keymap from '../../../../../streamhost/stations/palmos/palmos.keymap?raw';
import { deviceDrawingFor } from '../deviceRegistry';

const drawing = deviceDrawingFor('palmos')!;
const { screen, over, keys } = drawing;

describe('the PalmPilot', () => {
  it('takes a finger as its pen', () => {
    expect(drawing.touch).toBe('stream');
  });

  it('shows its picture and the pen strip at one dot pitch', () => {
    expect(screen.w / screen.h).toBeCloseTo(160 / 220, 3);
    // The print starts where the 160 rows of the LCD end.
    expect(Math.abs(over!.box.y - (screen.y + (screen.h * 160) / 220))).toBeLessThan(12);
  });

  it('has every button in the station\'s keymap', () => {
    const mapped = keymap.split('\n').filter((line) => line.startsWith('0x'));
    expect(mapped).toHaveLength(keys.length);
  });
});
