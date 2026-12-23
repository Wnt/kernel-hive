import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Ray, Vector3 } from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { describe, expect, it } from 'vitest';
import { deviceDrawingFor } from '../../ui/device/deviceRegistry';
import { KEY_PLACES, type KeyPlaces } from './keyPlaces';
import { KeyBed, KeyBeds, islands } from './keybed';

const PLACES = KEY_PLACES.nokia9300!;
const idsOf = ({ fields }: KeyPlaces) => fields.flatMap(({ places }) => places
  .flatMap(({ key }) => (typeof key === 'string' ? [key] : Object.values(key) as string[])));

/** A phone of plain blocks: one case, and a cap in every place, all in one mesh as in the model. */
function phone() {
  const block = (x: number[], y: number[], z: number[]) => (
    new BoxGeometry(x[1] - x[0], y[1] - y[0], z[1] - z[0]).translate((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2));
  const caps = PLACES.fields.flatMap(({ places, y }) => places.map(({ x, z }) => (
    block([x[0] + 0.2, x[1] - 0.2], [(y[0] + y[1]) / 2 - 0.6, (y[0] + y[1]) / 2 + 0.6], [z[0] + 0.2, z[1] - 0.2]))));
  const mesh = new Mesh(mergeGeometries([block([-54, 78], [0, 11], [-50, 50]), ...caps]), new MeshStandardMaterial());
  mesh.name = PLACES.part;
  mesh.scale.setScalar(0.001);
  const model = new Group();
  model.add(mesh);
  model.position.set(3, 0.7, -2);
  model.rotation.y = 0.8;
  model.updateMatrixWorld(true);
  return { model, mesh, bed: KeyBed.of(model, PLACES)! };
}
/** From above on a point given in the model's millimetres. */
const above = (mesh: Mesh, x: number, z: number) => {
  const from = new Vector3(x, 300, z).applyMatrix4(mesh.matrixWorld);
  return new Ray(from, new Vector3(0, -1, 0));
};
const area = (mesh: Mesh) => {
  const { index, attributes: { position } } = mesh.geometry;
  const corner = (i: number) => new Vector3().fromBufferAttribute(position, index!.getX(i));
  let sum = 0;
  for (let i = 0; i < index!.count; i += 3) {
    sum += corner(i + 1).sub(corner(i)).cross(corner(i + 2).sub(corner(i))).length() / 2;
  }
  return sum;
};

describe('the keys on the model of the Nokia 9300', () => {
  it('are the keys of its drawing', () => {
    const drawn = deviceDrawingFor('nokia9300')!.keys.map(({ id }) => id);
    expect(idsOf(PLACES).sort()).toEqual([...drawn].sort());
  });

  it('are found in the model, each where it is', () => {
    const { bed, mesh } = phone();
    expect(bed.ids.sort()).toEqual(idsOf(PLACES).sort());
    for (const { places } of PLACES.fields) {
      for (const { key, x, z } of places) {
        const hit = bed.at(above(mesh, (x[0] + x[1]) / 2, (z[0] + z[1]) / 2), 0.5);
        expect(hit).toBe(typeof key === 'string' ? key : key.press);
      }
    }
  });

  it('takes a press beside the stick as a push that way', () => {
    const { bed, mesh } = phone();
    expect([[62.5, 36.8], [69, 36.8], [65.8, 33.5], [65.8, 40]].map(([x, z]) => bed.at(above(mesh, x, z), 0.5)))
      .toEqual(['joy.l', 'joy.r', 'joy.u', 'joy.d']);
  });

  it('gives a finger the nearest key, and nothing further away', () => {
    const { bed, mesh } = phone();
    expect(bed.at(above(mesh, -45.5, 12), 0.8)).toBeNull();
    expect(bed.at(above(mesh, -45.5, 12), 2.5)).toBe('esc');
    expect(bed.at(above(mesh, -52, 12), 2.5)).toBeNull();
    expect(bed.touches(above(mesh, -52, 12))).toBe(true);
    expect(bed.touches(above(mesh, -90, 12))).toBe(false);
  });

  it('go down while they are pressed, and leave the model as it was', () => {
    const { bed, mesh } = phone();
    const before = Array.from(mesh.geometry.index!.array);
    const whole = area(mesh);
    const down = new Map([['q', 1]]);
    expect(bed.update(1, down)).toBe(true);
    const key = mesh.children[0] as Mesh;
    expect(key.visible).toBe(true);
    expect(key.position.y).toBeCloseTo(-0.7, 2);
    expect(area(mesh)).toBeCloseTo(whole - area(key), 0);
    expect(bed.update(1, down)).toBe(false);
    bed.update(1, new Map());
    expect(key.visible).toBe(false);
    expect(Array.from(mesh.geometry.index!.array)).toEqual(before);
  });

  it('shows a tap that was over before the next picture, all the way down', () => {
    const { model, mesh } = phone();
    const beds = new KeyBeds(() => {});
    beds.use('nokia9300', model);
    beds.press(new Map([['a', 1]]));
    beds.press(new Map());
    const depths = Array.from({ length: 30 }, () => {
      beds.update(1 / 60);
      return -mesh.children[0].position.y;
    });
    expect(Math.max(...depths)).toBeCloseTo(0.7, 2);
    expect(mesh.children[0].visible).toBe(false);
  });

  it('are none on a model without them', () => {
    expect(KeyBed.of(new Group(), PLACES)).toBeNull();
    expect(new KeyBeds(() => {}).use('c64', phone().model)).toBeNull();
  });

  it('are pieces that no edge joins', () => {
    const two = mergeGeometries([new BoxGeometry(1, 1, 1), new BoxGeometry(1, 1, 1).translate(3, 0, 0)]);
    expect(islands(new Mesh(two)).map(({ starts }) => starts.length)).toEqual([12, 12]);
  });
});
