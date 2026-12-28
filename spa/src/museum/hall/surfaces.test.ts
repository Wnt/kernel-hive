import { Group, Mesh, Texture } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { partOn } from './fit';
import { pieceOf, seatedAt, surfaceName, surfaceOf } from './surfaces';

const picture = (width: number, height: number) => new Texture({ width, height } as HTMLCanvasElement);
const window = picture(1920, 1080);

describe('one picture for the paper and the tube', () => {
  it('gives each its own part, side by side', () => {
    const [left, top, width, height] = partOn('pdp7', window);
    expect([left * 1920, top * 1080, width * 1920, height * 1080].map(Math.round)).toEqual([846, 6, 1068, 1068]);
    const paper = surfaceOf('pdp7', 'paper', window)!;
    expect(paper.print).toBe(true);
    expect(paper.area[0] + paper.area[2]).toBeLessThan(left);
    // A poster is a smaller copy.
    expect(partOn('pdp7', picture(640, 360))).toEqual([left, top, width, height]);
  });

  it('leaves a picture of another shape, and other machines, as they were', () => {
    expect(surfaceOf('pdp7', 'paper', picture(1440, 1080))).toBeNull();
    expect(partOn('pdp7', picture(1440, 1080))).toEqual([0, 0, 1, 1]);
    expect(surfaceOf('sculpt', 'screen', window)).toBeNull();
    expect(surfaceOf('constructor', 'screen', window)).toBeNull();
    expect(surfaceOf('pdp7', 'paper', null)).toBeNull();
  });

  it('knows the parts by name, also those of a group', () => {
    const mesh = new Mesh();
    mesh.name = 'paper';
    expect(surfaceName('pdp7', mesh)).toBe('paper');
    expect(surfaceName('besm6', mesh)).toBeNull();
    const screen = new Group();
    screen.name = 'screen';
    mesh.name = 'screen_1';
    screen.add(mesh);
    expect(surfaceName('besm6', mesh)).toBe('screen');
  });

  it('seats one at the paper until a program takes the tube', () => {
    expect(seatedAt('pdp7', window, ['run'])).toBe('paper');
    expect(seatedAt('pdp7', window, ['run', 'scope'])).toBe('screen');
    expect(seatedAt('pdp7', picture(1440, 1080), [])).toBe('screen');
    expect(seatedAt('besm6', window, [])).toBe('screen');
  });

  it('sends one to the typewriter of the PDP-1 and to its console when the machine asks for it', () => {
    const wide = picture(1920, 1088);
    expect(seatedAt('pdp1', wide, ['run'])).toBe('screen');
    expect(seatedAt('pdp1', wide, ['typewriter'])).toBe('paper');
    expect(seatedAt('pdp1', wide, ['console'])).toBe('console');
    // The poster is of the tube alone.
    expect(seatedAt('pdp1', picture(1088, 1088), ['console'])).toBe('screen');
    expect(partOn('pdp1', picture(1088, 1088))).toEqual([0, 0, 1, 1]);
  });

  it('shares one image, follows its frames and goes with it', () => {
    const whole = picture(1920, 1080);
    const paper = pieceOf(whole, 'paper', [0, 0, 0.4375, 0.9]);
    const tube = pieceOf(whole, 'screen', [0.4375, 0, 0.5625, 1]);
    expect(paper.source).toBe(whole.source);
    expect(tube.offset.x).toBe(0.4375);
    expect(paper.offset.x).toBe(0);
    expect(pieceOf(whole, 'paper', [0, 0, 0.4375, 0.9])).toBe(paper);
    whole.needsUpdate = true;
    expect(paper.version).toBe(whole.version);
    const gone = vi.fn();
    paper.addEventListener('dispose', gone);
    whole.dispose();
    expect(gone).toHaveBeenCalledOnce();
    expect(pieceOf(whole, 'paper', [0, 0, 0.4375, 0.9])).not.toBe(paper);
  });

  it('has little glare on a black tube with thin letters, and says nothing of that for paper', () => {
    expect(surfaceOf('pdp7', 'screen', window)!.glare).toBeLessThan(0.05);
    expect(surfaceOf('pdp7', 'paper', window)!.glare).toBeUndefined();
  });
});
