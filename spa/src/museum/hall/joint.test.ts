import { Object3D, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { Joint } from './joint';

const settle = (joint: Joint) => { for (let i = 0; i < 400 && joint.update(0.02); i += 1); };

describe('Joint', () => {
  it('slides a drawer out and back to where the model has it', () => {
    const node = new Object3D();
    node.position.set(1, 2, 3);
    const joint = new Joint(node, { move: [0, 0, 200] });
    joint.goal = 1;
    settle(joint);
    expect(node.position.toArray()).toEqual([1, 2, 203]);
    joint.goal = 0;
    settle(joint);
    expect(node.position.toArray()).toEqual([1, 2, 3]);
    expect(joint.update(0.02)).toBe(false);
  });

  it('turns a door about its hinge', () => {
    const node = new Object3D();
    const joint = new Joint(node, { at: [0, 69, 227], axis: [1, 0, 0], deg: 90 });
    joint.goal = 1;
    settle(joint);
    node.updateMatrixWorld();
    const top = new Vector3(0, 243, 227).applyMatrix4(node.matrixWorld);
    expect(top.y).toBeCloseTo(69);
    expect(top.z).toBeCloseTo(401);
  });

  it('lets a pressed button come up again', () => {
    const node = new Object3D();
    const joint = new Joint(node, { move: [0, 0, -1.5] }, 30);
    joint.press();
    joint.update(0.03);
    expect(node.position.z).toBeLessThan(-0.5);
    settle(joint);
    expect(node.position.z).toBeCloseTo(0);
  });
});
