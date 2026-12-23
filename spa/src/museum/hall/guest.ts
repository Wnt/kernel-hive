// A printer that comes beside a machine one prints from: where there is room for
// it, the table it stands on and the sign that sends it away again.
import { BoxGeometry, Color, Group, Matrix4, Mesh, MeshBasicMaterial, PlaneGeometry, Vector3 } from 'three';
import { shadow, solid } from './board';
import { sheetShape } from './heldSheets';
import { drawSign, fontsReady } from './paper';
import { gainOf, type HallMachine, type Place } from './place';

/** What only holds a machine up gets no line round it. */
export const FURNITURE = 'furniture';
/** Room its table takes on the floor, the visitor's own width included. */
export const TABLE_ROOM = 0.78;
const TOP = 0.72;
const [WIDE, DEEP, AHEAD] = [0.92, 0.92, 0.11];

type Point = [number, number];
/** Beside a machine: metres to its right, nearest first. */
const SIDES = [1.15, -1.15, 1.3, -1.3, 1.45, -1.45, 1, -1];

/** Where a printer goes beside a machine at `at` that faces `facing`: as near
 *  the machine as there is floor, and not on the visitor's toes. */
export function besideSpot(
  at: Point, facing: Point, visitor: Point, clearance: (x: number, z: number) => number,
): { at: Point; rotY: number } | null {
  const length = Math.hypot(...facing) || 1;
  const [fx, fz] = facing.map((share) => share / length);
  for (let ahead = 0.3; ahead < 1.75; ahead += 0.1) {
    for (const side of SIDES) {
      const x = at[0] + fx * ahead + fz * side;
      const z = at[1] + fz * ahead - fx * side;
      const [vx, vz] = [visitor[0] - x, visitor[1] - z];
      const far = Math.hypot(vx, vz);
      if (far < TABLE_ROOM + 0.05 || clearance(x, z) < 0) continue;
      // Half towards the visitor, who has just printed something.
      return { at: [x, z], rotY: Math.atan2(fx + vx / far, fz + vz / far) };
    }
  }
  return null;
}

function table(light: number) {
  const whole = new Group();
  whole.name = FURNITURE;
  const add = (size: [number, number, number], at: [number, number, number], color: string, bright = light) => {
    const part = solid(size, 0.012, color, bright);
    part.position.set(...at);
    whole.add(part);
  };
  add([WIDE, 0.035, DEEP], [0, TOP - 0.0175, AHEAD], '#f1ece2', light * 1.15);
  for (const side of [-1, 1]) add([0.03, TOP - 0.035, DEEP - 0.12], [side * (WIDE / 2 - 0.05), (TOP - 0.035) / 2, AHEAD], '#c98a55');
  add([WIDE - 0.13, 0.4, 0.025], [0, TOP - 0.26, AHEAD - DEEP / 2 + 0.12], '#c98a55');
  const shade = shadow(1.5, 1.5);
  shade.position.z = AHEAD;
  whole.add(shade);
  return whole;
}

/** The sign that says where the printer came from; all of it takes the printer away. */
function sign(from: string, color: string, light: number) {
  const face = new MeshBasicMaterial({ color: new Color('#fff').multiplyScalar(light * 1.5) });
  const plate = new Mesh(sheetShape(0.25, 0.172), face);
  plate.name = FURNITURE;
  plate.position.set(0.235, TOP + 0.082, AHEAD + DEEP / 2 - 0.075);
  plate.rotation.x = -0.35;
  const back = new Mesh(new PlaneGeometry(0.25, 0.172), new MeshBasicMaterial({ color: new Color('#d9d3c6').multiplyScalar(light) }));
  back.rotation.y = Math.PI;
  back.position.z = -0.002;
  plate.add(back);
  void fontsReady().then(() => {
    face.map = drawSign(from, color);
    face.needsUpdate = true;
  });
  return plate;
}

/** The machine as the hall knows one; its model comes from the exact models like any other. */
export function guestPrinter(place: Place, spot: { at: Point; rotY: number }, from: { name: string; color: string }): HallMachine {
  const light = gainOf(place.spec);
  const holder = new Group();
  holder.matrixAutoUpdate = false;
  place.group.updateMatrixWorld(true);
  holder.matrix.copy(place.group.matrixWorld).invert()
    .multiply(new Matrix4().makeRotationY(spot.rotY).setPosition(new Vector3(spot.at[0], 0, spot.at[1])));
  const target = new Mesh(new BoxGeometry(0.55, 0.5, 0.6));
  target.visible = false;
  target.position.y = TOP + 0.24;
  const plate = sign(from.name, from.color, light);
  holder.add(table(light), target, plate);
  return {
    key: 'guest-printer', id: 'hpm477', name: 'HP Color LaserJet', year: 2016, hq: 'm477',
    floor: false, aside: [0, 0], holder, target, body: null, card: null, sign: plate,
  };
}
