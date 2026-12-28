// What only looks different is no motion: the whole hall is drawn less finely while something
// moves, and would go back and forth between coarse and sharp with every lamp (picture.ts).
import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Ray } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ExactModels } from './exact';
import { MACHINE_PRINTERS } from './machinePrinters';
import { LiveParts } from './parts';
import { Paperwork } from './paperwork';
import type { HallMachine, Place } from './place';
import { Touch } from './touch';

function hallWith(model: string, lamps: string[]) {
  const room = new Group();
  const near = new Group();
  for (const name of [...lamps, 'door_front']) {
    const mesh = new Mesh(new BoxGeometry(4, 4, 4), new MeshStandardMaterial());
    mesh.name = name;
    if (name === 'door_front') mesh.userData.hq = JSON.stringify({ name: 'Door', open: { move: [0, 0, 9], time: 0.5 } });
    near.add(mesh);
  }
  room.add(near);
  const parts = new LiveParts();
  parts.prepare(near, {}, true, model);
  const redraw = vi.fn();
  const touch = new Touch({ parts } as unknown as ExactModels, () => null, () => new Ray(), redraw);
  const run = (seconds: number) => {
    let moved = 0;
    for (let t = 0; t < seconds; t += 1 / 60) moved += Number(touch.update(1 / 60));
    return moved;
  };
  return { room, near, parts, redraw, run };
}

describe('lamps that go on and off', () => {
  const PANELS: [string, string[]][] = [
    ['cm2', Array.from({ length: 8 }, (_, i) => `lamp_leds_front_${i}`)], ['cm5', Array.from({ length: 16 }, (_, i) => `lamp_led_${i}`)],
    ['any', ['lamp_heartbeat']],
  ];
  it.each(PANELS)('are drawn anew without being motion (%s)', (model, lamps) => {
    const { redraw, run } = hallWith(model, lamps);
    expect(run(3)).toBe(0);
    expect(redraw.mock.calls.length).toBeGreaterThan(3);
  });

  it.each(PANELS)('ask for no picture from a room nobody sees (%s)', (model, lamps) => {
    const { room, redraw, run } = hallWith(model, lamps);
    room.visible = false;
    expect(run(3)).toBe(0);
    expect(redraw).not.toHaveBeenCalled();
    room.visible = true;
    run(3);
    expect(redraw).toHaveBeenCalled();
  });

  it('leave a door that opens a motion', () => {
    const { near, parts, run } = hallWith('cm2', PANELS[0][1]);
    parts.click(near, 'door_front');
    expect(run(3)).toBeGreaterThan(20);
    expect(run(3)).toBe(0);
  });
});

describe('a printing terminal', () => {
  const printer = MACHINE_PRINTERS.find(({ kind }) => kind === 'console')!;
  beforeEach(() => { vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) }); });
  afterEach(() => { vi.unstubAllGlobals(); });

  const typing = () => {
    const place = new Group();
    const holder = new Group();
    const model = new Group();
    const paper = new Mesh(new BoxGeometry(0.3, 0.3, 0.01), new MeshStandardMaterial());
    paper.name = 'joined' in printer && printer.joined ? `with ${printer.joined}` : 'paper';
    model.add(paper);
    place.add(holder.add(model));
    const machine = { id: printer.machine, holder } as unknown as HallMachine;
    const redraw = vi.fn();
    const paperwork = new Paperwork({ model: () => model, paper: () => {} } as unknown as ExactModels, () => {}, redraw);
    paperwork.furnish({ machines: [machine] } as unknown as Place);
    paperwork.show(printer.station, 'a', 'READY\n', false);
    paperwork.show(printer.station, 'b', `READY\n${'LINE\n'.repeat(12)}`, true);
    redraw.mockClear();
    const run = () => {
      let moved = 0;
      for (let t = 0; t < 4; t += 1 / 60) moved += Number(paperwork.update(1 / 60));
      return moved;
    };
    return { place, redraw, run, paperwork };
  };

  it('is heard while it types, and not for what it had typed before one came', () => {
    const { paperwork, run } = typing();
    expect(paperwork.printing(printer.station)).toMatchObject({ x: 0, y: 0, z: 0 });
    run();
    expect(paperwork.printing(printer.station)).toBeNull();
    paperwork.show(printer.station, 'c', 'ANEW\n', false);
    expect(paperwork.printing(printer.station)).toBeNull();
  });

  it('has its lines drawn anew without being motion', () => {
    const { redraw, run } = typing();
    expect(run()).toBe(0);
    expect(redraw.mock.calls.length).toBeGreaterThan(5);
  });

  it('asks for no picture from a room nobody sees', () => {
    const { place, redraw, run } = typing();
    place.visible = false;
    expect(run()).toBe(0);
    expect(redraw).not.toHaveBeenCalled();
  });
});
