import { BoxGeometry, Mesh, PerspectiveCamera, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import type { Place } from './place';
import { viewWithSign } from './signInView';
import type { Stop } from './tour';
import { tallnessOf } from './visitor';

const stop: Stop = { key: 'cray', part: 0, station: 'cray', at: [0, 4], view: { yaw: 0, pitch: 0, fov: 44 } };
const placesWith = (x: number) => {
  const mesh = new Mesh(new BoxGeometry(0.3, 0.3, 0.02));
  mesh.position.set(x, 1, 0);
  mesh.updateMatrixWorld(true);
  return [{ machines: [{ id: 'cray', card: { mesh } }] }] as unknown as Place[];
};
/** Where a point is across the picture, -1 to 1. */
const across = (x: number, yaw: number, aspect: number) => {
  const camera = new PerspectiveCamera((Math.atan(tallnessOf(stop.view.fov, aspect)) * 360) / Math.PI, aspect);
  camera.position.set(stop.at[0], 1, stop.at[1]);
  camera.rotation.set(0, yaw, 0);
  camera.updateMatrixWorld(true);
  return new Vector3(x, 1, 0).project(camera).x;
};

describe('viewWithSign', () => {
  it('brings a sign past the edge of a phone into the picture, and keeps the machine there', () => {
    const { yaw } = viewWithSign(stop, placesWith(2.4), 0.46);
    expect(across(2.55, 0, 0.46)).toBeGreaterThan(1);
    expect(across(2.55, yaw, 0.46)).toBeLessThan(1);
    expect(across(0, yaw, 0.46)).toBeGreaterThan(-0.7);
  });
  it('leaves the view alone when the sign is in it, on a wide screen and before the room is there', () => {
    expect(viewWithSign(stop, placesWith(1), 0.46).yaw).toBeCloseTo(0);
    expect(viewWithSign(stop, placesWith(2.4), 1.6)).toBe(stop.view);
    expect(viewWithSign(stop, [], 0.46)).toBe(stop.view);
  });
});
