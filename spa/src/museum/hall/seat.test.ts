import { Box3, BoxGeometry, Group, Mesh, PerspectiveCamera, PlaneGeometry, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { deskOf, lookAtDesk, screensOf } from './seat';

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
