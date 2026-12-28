import { Box3, BoxGeometry, Group, Mesh, PerspectiveCamera, PlaneGeometry, Vector3 } from 'three';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { HallMachine } from './place';
import { deskOf, lookAtDesk, NEAREST, Seat, screensOf, watchedOn, type Pose } from './seat';

const FRONT = new Vector3(0, 0, 1);

/** A screen on a case, and a keyboard 30 cm before it, turned as a whole. */
function computer(turned = 0, named = true) {
  const model = new Group();
  const add = (name: string, mesh: Mesh, at: [number, number, number]) => {
    mesh.name = name;
    mesh.position.set(...at);
    model.add(mesh);
  };
  add('screen', new Mesh(new PlaneGeometry(0.28, 0.21)), [0, 0.35, 0]);
  add('system', new Mesh(new BoxGeometry(0.4, 0.5, 0.4)), [0, 0.25, -0.21]);
  add(named ? 'keyboard' : 'case', new Mesh(new BoxGeometry(0.45, 0.03, 0.16)), [0, 0.015, 0.3]);
  add('mouse', new Mesh(new BoxGeometry(0.06, 0.03, 0.1)), [0.4, 0.015, 0.3]);
  model.rotation.y = turned;
  model.updateMatrixWorld(true);
  return model;
}

function seen(model: Group, aspect: number, front = FRONT) {
  const desk = deskOf(model, screensOf(model), front)!;
  const eye = new PerspectiveCamera(36, aspect, 0.05, 50);
  lookAtDesk(desk, aspect, eye);
  eye.updateMatrixWorld(true);
  const onPicture = (points: Vector3[]) => points.map((point) => point.clone().project(eye));
  return { desk, eye, screen: onPicture(desk.screen), keys: onPicture(desk.keys) };
}

describe('sitting down at a machine', () => {
  it('fills the picture with the screen above and the keyboard below', () => {
    const { screen, keys, eye } = seen(computer(), 16 / 9);
    const all = [...screen, ...keys];
    expect(Math.max(...all.map(({ x, y }) => Math.max(Math.abs(x), Math.abs(y))))).toBeCloseTo(0.95, 2);
    expect(Math.min(...screen.map(({ y }) => y))).toBeGreaterThan(Math.max(...keys.map(({ y }) => y)) - 0.05);
    expect(eye.position.z).toBeGreaterThan(0.4);
  });

  it('leaves the top of the frame round the screen in the picture, and not a whole tower', () => {
    // This one's case goes 14.5 cm over a screen of 21.
    for (const aspect of [0.5, 1, 1.5, 2.4]) {
      const { screen } = seen(computer(), aspect);
      const [low, high] = [Math.min(...screen.map(({ y }) => y)), Math.max(...screen.map(({ y }) => y))];
      expect(0.95 - high).toBeGreaterThan((high - low) * 0.1);
    }
    const { desk } = seen(computer(), 1.5);
    expect(desk.head![0].y - 0.455).toBeLessThan(0.21 * 0.3);
  });

  it('stands before a machine that is turned', () => {
    const { eye, desk } = seen(computer(Math.PI / 2), 1.5, new Vector3(1, 0, 0));
    expect(desk.facing.x).toBeCloseTo(1);
    expect(eye.position.x).toBeGreaterThan(0.4);
    expect(eye.position.z).toBeCloseTo(0);
  });

  it('goes to where the machine is, before anything has been drawn there', () => {
    const hall = new Group();
    hall.position.set(20, 0, -7);
    const model = computer();
    hall.add(model);
    const { max } = new Box3().setFromPoints(deskOf(model, screensOf(model), FRONT)!.screen);
    expect(max.x).toBeCloseTo(20.14);
    expect(max.z).toBeCloseTo(-7);
  });

  it('finds the keys before the screen when they have no name', () => {
    const { desk } = seen(computer(0, false), 1.5);
    expect(desk.keys.length).toBeGreaterThan(0);
    expect(Math.min(...desk.keys.map(({ z }) => z))).toBeGreaterThan(0.2);
  });

  it('gives a tall picture to the screen, not to the ends of the keyboard', () => {
    const { screen } = seen(computer(), 0.5);
    expect(Math.max(...screen.map(({ x }) => x))).toBeGreaterThan(0.8);
  });

  it('has no seat without a screen', () => {
    const model = computer();
    expect(deskOf(model, [], FRONT)).toBeNull();
  });
});

describe('taking up something that lies on the table', () => {
  it('looks at a screen that lies back from above, with every key in the picture', () => {
    const model = new Group();
    const screen = new Mesh(new PlaneGeometry(0.1, 0.03));
    screen.name = 'screen';
    screen.rotation.x = -1.1;
    model.add(screen);
    model.updateMatrixWorld(true);
    const keys = [new Vector3(-0.06, 0, 0.02), new Vector3(0.06, 0, 0.06)];
    const desk = { ...deskOf(model, screensOf(model), FRONT)!, keys, whole: true };
    expect(desk.down).toBeCloseTo(1.1);
    const eye = new PerspectiveCamera(36, 0.5, 0.05, 50);
    lookAtDesk(desk, 0.5, eye);
    eye.updateMatrixWorld(true);
    expect(eye.position.y).toBeGreaterThan(eye.position.z);
    for (const key of keys) expect(Math.abs(key.clone().project(eye).x)).toBeLessThanOrEqual(0.951);
  });

  it('lies on its side in a tall picture, its left end up and its keys larger', () => {
    const screen = [-0.05, 0.05].flatMap((x) => [new Vector3(x, 0.03, -0.04), new Vector3(x, 0.02, -0.01)]);
    const keys = [-0.06, 0.06].flatMap((x) => [new Vector3(x, 0.01, 0), new Vector3(x, 0.01, 0.045)]);
    const look = (turned: boolean) => {
      const eye = new PerspectiveCamera(36, 0.5, 0.01, 50);
      lookAtDesk({ screen, keys, facing: FRONT, down: 1.3, whole: true }, 0.5, eye, turned);
      eye.updateMatrixWorld(true);
      const [left, , right] = keys.map((key) => key.clone().project(eye));
      for (const point of [...screen, ...keys]) {
        const { x, y } = point.clone().project(eye);
        expect(Math.max(Math.abs(x), Math.abs(y))).toBeLessThanOrEqual(0.951);
      }
      return { left, long: Math.hypot((right.x - left.x) * 0.5, right.y - left.y) };
    };
    expect(look(true).left.y).toBeGreaterThan(0.5);
    expect(look(true).long).toBeGreaterThan(look(false).long * 1.3);
  });
});

describe('going from the office printer to a computer', () => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it('leaves nothing out of sight that stands before the eye', () => {
    vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) });
    const machine = (pose: Pose | null) => ({ holder: new Group(), model: computer(), pose });
    // From above, a lamp hangs before the printer, and is left out.
    const printer = machine((eye) => { eye.position.set(0, 1, 2); eye.near = 1.4; });
    const desktop = machine(null);
    const seat = new Seat((one) => {
      const { model, pose } = one as unknown as typeof printer;
      return { model, screens: screensOf(model), pose };
    }, () => {});
    const nearAt = (one: typeof printer) => {
      const camera = new PerspectiveCamera(60, 0.46, 0.05, 250);
      seat.sit(one as unknown as HallMachine);
      for (let i = 0; i < 200; i += 1) {
        seat.update(0.05);
        seat.place(camera, 390, 844);
      }
      seat.rise();
      for (let i = 0; i < 40; i += 1) seat.update(0.05);
      return camera.near;
    };
    expect(nearAt(desktop)).toBeCloseTo(NEAREST);
    expect(nearAt(printer)).toBeCloseTo(1.4);
    expect(nearAt(desktop)).toBeCloseTo(NEAREST);
  });
});

describe('a machine that sends the eye to its panel of switches', () => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it('shows all of the panel, takes no pointer there, and comes back to the screen', () => {
    vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) });
    const model = computer();
    const levers = [-3, -2.6].map((x, i) => {
      const lever = new Mesh(new BoxGeometry(0.01, 0.02, 0.01));
      lever.name = `lever_tw_${i}`;
      lever.position.set(x, 1, 0.1);
      model.add(lever);
      return lever;
    });
    let at = 'screen';
    const elsewhere = vi.fn();
    const seat = new Seat(() => ({ model, ...watchedOn('pdp1', model, null, at) }), () => {}, elsewhere);
    const camera = new PerspectiveCamera(60, 1.6, 0.05, 250);
    const settle = () => { for (let i = 0; i < 200; i += 1) { seat.update(0.05); seat.place(camera, 1600, 1000); camera.updateMatrixWorld(); } };
    const box = { left: 0, top: 0, width: 1600, height: 1000 } as DOMRect;
    seat.sit({ holder: new Group() } as unknown as HallMachine);
    settle();
    expect(seat.atPanel).toBe(false);
    expect(seat.overPanel([800, 500], camera, box)).toBe(false);
    at = 'console';
    settle();
    expect(elsewhere).toHaveBeenCalledOnce();
    expect(seat.screens).toEqual([]);
    for (const lever of levers) expect(Math.abs(lever.getWorldPosition(new Vector3()).project(camera).x)).toBeLessThan(1);
    expect(seat.overPanel([800, 500], camera, box)).toBe(true);
    expect(seat.overPanel([800, 100], camera, box)).toBe(false);
    at = 'screen';
    settle();
    expect(seat.atPanel).toBe(false);
    expect(seat.screens).toHaveLength(1);
  });
});
