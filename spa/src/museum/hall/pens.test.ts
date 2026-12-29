import { Group, PerspectiveCamera, Ray, Vector3, type Object3D } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { Ink, thin, type Stroke } from './ink';
import type { Drawn, Pages } from './pages';
import { Writer } from './pens';

const URL = '/mfp/hpm477/pages/p000012-cmyk.png';
const none = () => ({ print: vi.fn(), write: vi.fn(), redo: vi.fn() }) as unknown as Pages;

describe('what is written on a page', () => {
  it('is kept by the name the printer has for the page, and the page is drawn from then on', () => {
    const [ink, pages] = [new Ink(), none()];
    expect(ink.pageOf(URL)).toBe(URL);
    ink.begin(pages, URL, 'ball', 1000, 2000);
    ink.go(pages, 3000.4, 2000);
    ink.end();
    expect(ink.marksOn(URL)).toEqual({ page: 'p000012-cmyk.png', marks: [{ pen: 'ball', at: [1000, 2000, 3000, 2000] }] });
    expect(ink.pageOf(URL)).toBe(ink.toWrite(URL));
    expect(ink.toWrite(ink.pageOf(URL))).toBe(ink.pageOf(URL));
    ink.begin(pages, ink.pageOf(URL), 'marker', 10, 10);
    ink.undo(pages);
    expect(ink.marksOn(URL).marks).toHaveLength(1);
    ink.keep(new Set());
    expect(ink.pageOf(URL)).toBe(URL);
  });

  it('is no longer than what the printer takes, and the pen writes no more after that', () => {
    const [ink, pages] = [new Ink(), none()];
    for (let i = 0; i < 400; i += 1) {
      ink.begin(pages, URL, 'marker', 0, i * 20);
      for (let x = 1; x <= 20; x += 1) ink.go(pages, x * 500, i * 20 + (x % 2) * 60);
      ink.end();
    }
    const { marks } = ink.marksOn(URL);
    const long = marks.reduce((sum, { at }) => sum + at.reduce((far, _, i) => (i % 2 || !i ? far : far + Math.hypot((at[i] - at[i - 2]) * 0.1216, (at[i + 1] - at[i - 1]) * 0.1712)), 0), 0);
    expect(marks.length).toBeLessThan(400);
    expect((long / 3) * 4).toBeLessThan(40000);
  });

  it('is drawn where it was written on paper that is measured in inches, not in dots', async () => {
    // As drawSheet leaves the pen of a machine's printout: a line of the C64 is larger than its dots.
    let measure = [1.73, 0, 0, 1.73, 17, 0];
    const kept: number[][] = [];
    const seen: number[][] = [];
    const canvas = { width: 1680, height: 2376 };
    const put = (x: number, y: number) => { seen.push([measure[0] * x + measure[4], measure[3] * y + measure[5]]); };
    const pen = {
      canvas, beginPath() {}, stroke() {}, moveTo: put, lineTo: put,
      save() { kept.push(measure); }, restore() { measure = kept.pop()!; }, setTransform(...to: number[]) { measure = to; },
    };
    const page = () => Object.assign(canvas, { getContext: () => pen }) as unknown as HTMLCanvasElement;
    const ink = new Ink();
    ink.put(page, [{ pen: 'marker', at: [2500, 5000, 7500, 5000] }]);
    await (ink.pageOf(page) as Drawn)();
    expect(seen).toEqual([[420, 1188], [1260, 1188]]);
    expect(measure[0]).toBe(1.73);
  });

  it('leaves out the points a straight line can do without, and keeps a bend', () => {
    expect(thin([0, 0, 100, 1, 200, 0, 300, 0])).toEqual([0, 0, 300, 0]);
    expect(thin([0, 0, 200, 0, 200, 200])).toEqual([0, 0, 200, 0, 200, 200]);
    expect(thin([5, 5])).toEqual([5, 5]);
  });
});

describe.each([['a desk', 1.6, false], ['a phone', 0.46, true]] as const)('the pens on %s', (_, aspect, under) => {
  const camera = new PerspectiveCamera(36, aspect, 0.05, 50);
  camera.updateMatrixWorld(true);
  function table() {
    const [pages, ink] = [none(), new Ink()];
    const held = new Bundle(pages);
    const writer = new Writer(held, pages, ink, () => {});
    new Group().add(held.group);
    writer.show(true);
    held.show([{ key: '1:1', pages: [URL, `${URL}2`], words: 'one' }]);
    const settle = () => { for (let i = 0; i < 200; i += 1) { held.hold(camera); held.update(1 / 60); writer.update(1 / 60); } };
    settle();
    /** The ray through a point of the desk, in millimetres from the middle of the sheet. */
    const ray = (x: number, y: number) => new Ray(new Vector3(), held.desk.localToWorld(new Vector3(x, y, 0)).normalize());
    return { held, writer, ink, ray, settle };
  }

  it('lie in sight beside the sheet or under it, apart from each other', () => {
    const { held, writer, ray } = table();
    expect(held.under).toBe(under);
    const spots = under ? [[0, -165], [0, -189]] : [[129, 0], [155, 0]];
    expect(spots.map(([x, y]) => writer.at(ray(x, y)))).toEqual(['ball', 'marker']);
    for (const [x, y] of [...spots, [0, 148], [-105, 0], [105, 0]]) {
      const seen = held.desk.localToWorld(new Vector3(x, y, 0)).project(camera);
      expect(Math.max(Math.abs(seen.x), Math.abs(seen.y))).toBeLessThan(1);
    }
    expect(writer.at(ray(0, 0))).toBeNull();
  });

  it('write as soon as the sheet is as good as there, and wait for it before that', () => {
    const { held, writer, ink, ray } = table();
    held.show([{ key: '1:2', pages: [URL], words: 'two' }]);
    held.hold(camera);
    held.update(1 / 60);
    writer.take('ball');
    // Not the sheet but the pen has it.
    expect(writer.write(ray(0, 0))).toBe(true);
    expect(ink.marksOn(URL).marks).toHaveLength(0);
    for (let i = 0; i < 40; i += 1) held.update(1 / 60);
    writer.go(ray(10, 0));
    writer.go(ray(30, 0));
    writer.lift();
    expect(ink.marksOn(URL).marks).toHaveLength(1);
  });

  it('point at the very spot where they will write, wherever on the sheet that is', () => {
    const { held, writer, ink, ray, settle } = table();
    const [point] = held.desk.children.flatMap(({ children }) => children).filter(({ children }) => children.length === 2 && children[0].type === 'Points');
    const tip = () => (writer as unknown as { pens: Map<string, { mesh: Object3D }> }).pens.get(writer.pen!)!.mesh;
    const seen = (thing: Object3D) => { held.desk.updateWorldMatrix(true, true); return thing.getWorldPosition(new Vector3()).project(camera); };
    for (const pen of ['ball', 'marker'] as const) {
      writer.take(pen);
      settle();
      expect(point.visible).toBe(false);
      for (const [x, y] of [[-90, 130], [0, 0], [95, -140]]) {
        writer.hover(ray(x, y));
        settle();
        expect(point.visible).toBe(true);
        const [shown, over, there] = [seen(point), seen(tip()), held.desk.localToWorld(new Vector3(x, y, 0)).project(camera)];
        expect(Math.hypot(shown.x - there.x, shown.y - there.y)).toBeLessThan(1e-5);
        expect(Math.hypot(over.x - there.x, over.y - there.y)).toBeLessThan(5e-4);
        writer.write(ray(x, y));
        writer.update(1 / 60);
        expect(point.visible).toBe(false);
        writer.lift(true);
        const [u, v] = ink.marksOn(URL).marks.slice(-1)[0].at;
        expect([(u / 10000 - 0.5) * 210, (0.5 - v / 10000) * 297]).toEqual([expect.closeTo(x, 0), expect.closeTo(y, 0)]);
      }
      writer.hover(ray(120, 0));
      writer.update(1 / 60);
      expect(point.visible).toBe(false);
    }
  });

  it('write where they are put down, not beyond the edge, and only while one is in hand', () => {
    const { held, writer, ink, ray, settle } = table();
    expect(writer.write(ray(0, 0))).toBe(false);
    writer.take('ball');
    expect(writer.write(ray(0, 0))).toBe(true);
    for (const x of [50, 104, 120, 104, 50]) writer.go(ray(x, 0));
    writer.lift();
    const marks = (url: string): Stroke[] => ink.marksOn(url).marks;
    expect(marks(URL)).toHaveLength(2);
    expect(marks(URL)[0].at.slice(0, 2)).toEqual([5000, 5000]);
    expect(Math.max(...marks(URL).flatMap(({ at }) => at))).toBeLessThanOrEqual(10000);
    // On its other side from the left again.
    held.turn();
    settle();
    expect(writer.write(ray(-52.5, 74.25))).toBe(true);
    writer.lift();
    expect(marks(`${URL}2`)[0].at).toEqual([2500, 2500]);
    writer.take('ball');
    expect(writer.pen).toBeNull();
  });
});
