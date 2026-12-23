// Taking a machine apart where it stands. Its closed model gives way to a kit of
// parts, the eye leaves the visitor's head to circle the table, and everything
// goes back the same way.
import { Box3, MathUtils, PerspectiveCamera, Ray, Vector3, type Object3D, type Raycaster } from 'three';
import type { BareTable } from './bare';
import type { ExactModels } from './exact';
import type { Kit, KitPart } from './kit';
import type { HallMachine, Place, Unit } from './place';

/** What the page shows of it. */
export interface BenchState {
  steps: string[];
  /** Steps done, with fractions on the way, and where it is going. */
  at: number;
  goal: number;
  parts: { id: string; name: string; note: string }[];
  part: string | null;
}

const FOV = 38;
const tan = (degrees: number) => Math.tan((degrees * Math.PI) / 180);
/** Half the width of the view, as the tangent of its angle: a tall narrow picture
 *  opens wider rather than stepping far back. */
const HALF_WIDTH = 0.3;
const WIDEST = tan(38);
const WALL_ROOM = 0.25;
const FAR = 9;
const LOOK_S = 1.4;
const HOME = { yaw: 0.35, pitch: 0.55, zoom: 1 };
const smooth = (k: number) => k * k * (3 - 2 * k);

export class Bench {
  private machine: HallMachine | null = null;
  private unit: Unit | null = null;
  private kit: Kit | null = null;
  private say: (state: BenchState) => void = () => {};
  private t = 0;
  private goal = 0;
  private leaving = false;
  /** 0 in the visitor's head, 1 at the bench. */
  private near = 0;
  private turn = { ...HOME };
  /** What the parts fill after each step, in the hall. */
  private boxes: Box3[] = [];
  private put: Object3D[] = [];
  /** The machines on the floor that stay, and would be in the way of the eye. */
  private tall: Box3[] = [];
  private part: KitPart | null = null;
  private center = new Vector3();
  private eye = new PerspectiveCamera();
  private asked = 0;
  private wall = { way: new Vector3(), from: new Vector3(), room: 0 };
  private table: BareTable | null = null;
  /** What the panel hides of the picture, in pixels from its right and its foot. */
  covered = { right: 0, bottom: 0 };
  private still = window.matchMedia('(prefers-reduced-motion: reduce)');

  constructor(
    private exact: ExactModels,
    private bareTable: (place: Place, machines: HallMachine[]) => Promise<BareTable>,
    /** How far one can go from a point in a direction before a wall, at most `far`. */
    private clear: (from: Vector3, way: Vector3, far: number) => number,
    private redraw: () => void,
  ) {}

  get active() { return this.kit !== null; }

  /** The chosen part, to draw a line round. */
  get chosen(): Object3D[] { return this.part ? [this.part.node] : []; }

  /** Fetches the parts and begins; false when something else was asked for meanwhile. */
  async open(machine: HallMachine, place: Place, unit: Unit, say: (state: BenchState) => void) {
    this.asked += 1;
    const { asked } = this;
    const kit = await this.exact.fetchKit(machine, unit.unit);
    if (asked !== this.asked) {
      this.exact.dropKit(kit.scene);
      return false;
    }
    const { near } = this;
    this.empty();
    this.exact.standKit(machine, kit.scene, unit);
    Object.assign(this, { machine, unit, kit, say, near, leaving: false, turn: { ...HOME } });
    this.boxes = Array.from({ length: kit.steps.length + 1 }, (_, step) => {
      kit.set(step);
      return new Box3().setFromObject(kit.scene);
    });
    this.center.copy(this.boxes[0].getCenter(new Vector3()));
    // A machine on the floor is as tall as its visitor: looked at from higher up, the lamps would be in the way.
    if (machine.floor) this.turn.pitch = 0.2;
    // What the parts would run into makes room: neighbours and the card.
    const room = this.boxes.reduce((all, box) => all.union(box), new Box3()).expandByScalar(0.04);
    const away = unit.joined ? [] : [machine]; // whose shade goes
    this.put = machine.card ? [machine.card.mesh] : [];
    this.tall = [];
    for (const other of place.machines) {
      if (other === machine || !other.holder.visible) continue;
      const box = new Box3().setFromObject(other.body ?? this.exact.shape(other) ?? other.target);
      if (box.intersectsBox(room)) {
        away.push(other);
        this.put.push(other.holder);
      } else if (other.floor) {
        box.max.y += 1; // nobody looks from on top of one either
        this.tall.push(box);
      }
    }
    for (const thing of this.put) thing.visible = false;
    this.wall.room = 0;
    this.wall.way.set(0, 0, 0);
    // Without their pieces of light only the shade of the machines stays there.
    this.bareTable(place, away).then((table) => {
      if (this.kit !== kit) { table.dispose(); return; }
      this.table = table;
      table.show(this.t > 0);
      this.redraw();
    }).catch((error: unknown) => console.warn('[museum]', error));
    this.show(0);
    this.to(unit.open);
    return true;
  }

  /** Closes the machine and gives the visitor their eyes back. */
  close() {
    this.asked += 1;
    this.choose(null);
    this.leaving = true;
    this.goal = 0;
    this.redraw();
  }

  to(step: number) {
    if (!this.kit) return;
    this.goal = MathUtils.clamp(step, 0, this.kit.steps.length);
    if (this.still.matches) this.jump(this.goal);
    this.tell();
  }

  step(by: 1 | -1) { this.to(by > 0 ? Math.floor(this.goal) + 1 : Math.ceil(this.goal) - 1); }

  /** Follows a hand on the slider. */
  jump(t: number) {
    if (!this.kit) return;
    this.goal = t;
    this.show(t);
    this.tell();
  }

  choose(id: string | null) {
    this.part = this.kit?.parts.find((part) => part.id === id) ?? null;
    this.tell();
  }

  /** Chooses the part a ray hits; the same one again, or none, lets go of it. */
  pick(ray: Raycaster) {
    if (!this.kit) return;
    const [hit] = ray.intersectObject(this.kit.scene, true);
    const part = hit ? this.kit.partOf(hit.object) : null;
    this.choose(part === this.part ? null : part?.id ?? null);
  }

  orbit(dx: number, dy: number) {
    this.turn.yaw = MathUtils.clamp(this.turn.yaw - dx * 0.006, -1.15, 1.15);
    this.turn.pitch = MathUtils.clamp(this.turn.pitch + dy * 0.006, 0.04, 1.4);
    this.redraw();
  }

  zoom(by: number) {
    this.turn.zoom = MathUtils.clamp(this.turn.zoom * by, 0.25, 1.35);
    this.redraw();
  }

  private show(t: number) {
    if (!this.kit || !this.machine || !this.unit) return;
    this.t = t;
    this.kit.set(t);
    // Whole, it is the closed model again, with its picture and its leads.
    this.kit.scene.visible = t > 0;
    this.exact.hide(this.machine, t > 0, this.unit);
    this.table?.show(t > 0);
  }

  private tell() {
    const { kit, t, goal, part } = this;
    if (kit && !this.leaving) {
      this.say({
        steps: kit.steps, at: t, goal, part: part?.id ?? null,
        parts: kit.parts.map(({ id, name, note }) => ({ id, name, note })),
      });
    }
    this.redraw();
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    if (!this.kit) return false;
    const still = this.still.matches;
    let moved = false;
    if (this.t !== this.goal) {
      const left = this.goal - this.t;
      const stride = (this.leaving ? this.kit.steps.length / 1.2 : Math.abs(left) > 3 ? 2 : 0.9) * dt;
      this.show(still || Math.abs(left) <= stride ? this.goal : this.t + Math.sign(left) * stride);
      this.tell();
      moved = true;
    }
    // On the way out the machine is half together before the eye turns away.
    const wanted = this.leaving && this.t < this.kit.steps.length / 2 ? 0 : 1;
    if (this.near !== wanted) {
      const stride = still ? 1 : dt / LOOK_S;
      this.near = wanted ? Math.min(1, this.near + stride) : Math.max(0, this.near - stride);
      moved = true;
    }
    const goal = this.middle();
    if (this.center.distanceTo(goal) > 5e-4) {
      this.center.lerp(goal, still ? 1 : 1 - Math.exp(-5 * dt));
      moved = true;
    }
    if (this.leaving && this.t === 0 && this.near === 0) this.empty();
    return moved;
  }

  private box() {
    const low = Math.floor(this.t);
    const box = this.boxes[low].clone();
    const next = this.boxes[Math.min(low + 1, this.boxes.length - 1)];
    box.min.lerp(next.min, this.t - low);
    box.max.lerp(next.max, this.t - low);
    return box;
  }

  /** How far back the eye can go that way. Looking for walls takes a while, so a
   *  small turn makes do with the last answer. */
  private room(way: Vector3) {
    const { center, wall } = this;
    if (wall.way.distanceTo(way) > 0.04 || wall.from.distanceTo(center) > 0.08) {
      wall.way.copy(way);
      wall.from.copy(center);
      const ray = new Ray(center, way);
      const near = this.tall.map((box) => ray.intersectBox(box, new Vector3())?.distanceTo(center) ?? FAR);
      wall.room = Math.max(0.5, Math.min(this.clear(center, way, FAR), ...near) - WALL_ROOM);
    }
    return wall.room;
  }

  /** The middle of it all, or from close by the chosen part. */
  private middle() {
    const middle = this.box().getCenter(new Vector3());
    if (!this.part) return middle;
    const part = new Box3().setFromObject(this.part.node).getCenter(new Vector3());
    return middle.lerp(part, MathUtils.clamp((1 - this.turn.zoom) * 2.5, 0, 1));
  }

  /** Takes the camera from the visitor's eyes to the bench. */
  place(camera: PerspectiveCamera, wide: number, high: number) {
    if (!this.kit || !this.machine) return;
    const { eye, center, turn } = this;
    const { elements } = this.machine.holder.matrixWorld;
    const yaw = Math.atan2(elements[8], elements[10]) + turn.yaw;
    const flat = Math.cos(turn.pitch);
    // All of it has to fit beside the panel, also on a tall narrow screen.
    const { right, bottom } = this.covered;
    const across = Math.max(0.35, 1 - right / wide) * camera.aspect;
    const share = Math.min(Math.max(0.35, 1 - bottom / high), across);
    let open = Math.min(WIDEST, Math.max(tan(FOV / 2), HALF_WIDTH / across));
    const size = this.box().getSize(new Vector3()).length() / 2;
    let distance = Math.max(0.22, (size * 0.92 * turn.zoom) / Math.sin(Math.atan(open * share)));
    const way = new Vector3(Math.sin(yaw) * flat, Math.sin(turn.pitch), Math.cos(yaw) * flat);
    // Never into a wall or through the ceiling: the view opens wider instead.
    const room = this.room(way);
    if (room < distance) {
      open = Math.min(1, (open * distance) / room);
      distance = room;
    }
    const fov = (Math.atan(open) * 360) / Math.PI;
    eye.position.copy(center).addScaledVector(way, distance);
    eye.lookAt(center);
    const k = smooth(this.near);
    camera.position.lerp(eye.position, k);
    camera.quaternion.slerp(eye.quaternion, k);
    camera.fov += (fov - camera.fov) * k;
    camera.updateProjectionMatrix();
  }

  private empty() {
    if (!this.kit || !this.machine || !this.unit) return;
    for (const thing of this.put) thing.visible = true;
    this.exact.hide(this.machine, false, this.unit);
    this.exact.dropKit(this.kit.scene);
    this.table?.dispose();
    Object.assign(this, { kit: null, table: null, machine: null, unit: null, part: null, put: [], t: 0, goal: 0, near: 0 });
    this.redraw();
  }
}
