// Taking a machine apart where it stands. Its closed model gives way to a kit of
// parts, the eye leaves the visitor's head to circle the table, and everything
// goes back the same way.
import { Box3, MathUtils, Matrix4, Mesh, PerspectiveCamera, Ray, Vector3, type Object3D, type Raycaster } from 'three';
import { around, roomRound, type Room } from './around';
import type { BareTable } from './bare';
import type { ExactModels } from './exact';
import type { Kit, KitPart } from './kit';
import { PAST_LAMPS, seeLamps, type Aside, type HallMachine, type Place, type Unit } from './place';
import { hasRoom, turnBoth, wayOut } from './spin';

const FOV = 38;
const tan = (degrees: number) => Math.tan((degrees * Math.PI) / 180);
/** Half the width of the view, as the tangent of its angle: a tall narrow picture
 *  opens wider rather than stepping far back. */
const HALF_WIDTH = 0.3;
const WIDEST = tan(38);
const WALL_ROOM = 0.25;
const FAR = 9;
const EYES = 1.6;
/** No machine lower than this hides anything from above. */
const LOW = 1;
const LOOK_S = 1.4;
/** Seconds from whole to all in parts, and back. */
const APART_S = 2.6;
const TOGETHER_S = 1.2;
/** The same, when someone moves the parts by hand. */
const STEERED_S = 0.7;
/** Steps in which a machine moves to where its parts have room. */
const ASIDE_STEPS = 3;
/** One that goes off its carpet is over the rim after this much of the way, and goes down to the floor. */
const OVER = 0.9;
/** Seconds in which one that is seen from its back turns round, before anything comes off it. */
const TURN_S = 2.2;
/** As high as the rug before a machine: boards laid on the floor lie on it, not under. */
const RUG = 0.025;
/** How far to the right and forward one that only stands with a machine comes, when its parts need more room. */
const JOINED_APART: Record<string, [number, number]> = { mon_xl1200: [0, 0.5], lbpcx: [-0.15, 0], mt32: [-0.15, 0] };
const HOME = { yaw: 0.35, pitch: 0.55, zoom: 1 };
/** Seconds in which a press shows the other side. */
const OTHER_SIDE_S = 1.6;
const UP = new Vector3(0, 1, 0);
const smooth = (k: number) => k * k * (3 - 2 * k);

export class Bench {
  private machine: HallMachine | null = null;
  private unit: Unit | null = null;
  private kit: Kit | null = null;
  private say: (part: KitPart | null) => void = () => {};
  /** Steps gone, those of turning round first. */
  private t = 0;
  /** How many of them it takes to turn round; most do not. */
  private lead = 0;
  private goal = 0;
  private leaving = false;
  private steered = false;
  /** 0 in the visitor's head, 1 at the bench. */
  private near = 0;
  private turn = { ...HOME };
  /** Where the eye is on its way to, after a press for the other side. */
  private toSide: number | null = null;
  /** The eye can go all the way round: the machine does not stand before a wall. */
  private standsFree = false;
  /** The way the machine faces, and half its width and depth in all its parts. */
  private facing = { yaw: 0, wide: 0, deep: 0 };
  /** What the parts fill after each step, in the hall. */
  private boxes: Box3[] = [];
  private put: Object3D[] = [];
  /** The machines on the floor that stay, and would be in the way of the eye. */
  private tall: Box3[] = [];
  private part: KitPart | null = null;
  /** Where on the chosen part one touched it, in its own frame. */
  private spot = new Vector3();
  private center = new Vector3();
  private eye = new PerspectiveCamera();
  private asked = 0;
  private wall = { way: new Vector3(), from: new Vector3(), room: 0 };
  /** The same all round the machine, for the way to the bench. */
  private round: Room = () => FAR;
  private table: BareTable | null = null;
  private still = window.matchMedia('(prefers-reduced-motion: reduce)');

  constructor(
    private exact: ExactModels,
    private bareTable: (place: Place, machines: HallMachine[]) => Promise<BareTable>,
    /** How far one can go from a point in a direction before a wall, at most `far`. */
    private clear: (from: Vector3, way: Vector3, far: number) => number,
    private redraw: () => void,
  ) { seeLamps(); }

  get active() { return this.kit !== null; }

  /** How far the machine is apart: 0 whole, 1 in all its parts. */
  get apart() { return this.kit ? this.t / this.steps : 0; }

  private get steps() { return this.lead + (this.kit?.steps.length ?? 0); }

  /** Takes it apart, or puts it together, as far as that. */
  steer(share: number) {
    if (!this.kit || this.leaving) return;
    this.steered = true;
    this.goal = share * this.steps;
    this.redraw();
  }

  /** The chosen part, to draw a line round. */
  get chosen(): Object3D[] { return this.part ? [this.part.node] : []; }

  /** Where that spot is in the hall now. */
  get mark(): Vector3 | null { return this.part && this.part.node.localToWorld(this.spot.clone()); }

  /** Fetches the parts and takes it all apart; false when something else was asked for meanwhile. */
  async open(machine: HallMachine, place: Place, unit: Unit, say: (part: KitPart | null) => void) {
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
    Object.assign(this, { machine, unit, kit, say, near, leaving: false, steered: false, turn: { ...HOME }, toSide: null });
    this.lead = unit.joined || !machine.aside[2] ? 0 : Math.ceil((kit.steps.length * TURN_S) / APART_S);
    this.boxes = Array.from({ length: this.steps + 1 }, (_, step) => {
      this.lay(step);
      return new Box3().setFromObject(kit.scene);
    });
    this.facing = this.faces(kit.scene, machine, unit);
    this.center.copy(this.boxes[0].getCenter(new Vector3()));
    // Most on the floor are as tall as their visitor: looked at from higher up, the lamps would be in the way.
    // One lower than a table is looked at over the tables.
    if (machine.floor && this.boxes[0].max.y > LOW) this.turn.pitch = 0.2;
    // What the parts would run into makes room: neighbours and the card.
    const room = this.boxes.reduce((all, box) => all.union(box), new Box3()).expandByScalar(0.04);
    const away = unit.joined ? [] : [machine]; // whose shade goes
    this.put = [machine.card?.mesh, machine.guide?.root, machine.paper?.root].flatMap((one) => one ?? []);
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
    // As high as the eyes: tables are no walls.
    const middle = this.center.clone().setY(EYES);
    this.round = roomRound((angle) => this.free(middle, new Vector3(Math.sin(angle), 0, Math.cos(angle))));
    this.standsFree = hasRoom(this.round, this.reach);
    this.wall.room = 0;
    this.wall.way.set(0, 0, 0);
    // Without their pieces of light only the shade of the machines stays there.
    this.bareTable(place, away).then((table) => {
      if (this.kit !== kit) { table.dispose(); return; }
      this.table = table;
      table.show(this.t > 0 || !this.leaving);
      this.redraw();
    }).catch((error: unknown) => console.warn('[museum]', error));
    this.show(0);
    this.goal = this.steps;
    this.redraw();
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

  private choose(part: KitPart | null) {
    if (part === this.part) return;
    this.part = part;
    this.say(part);
    this.redraw();
  }

  /** Chooses the part a ray hits; the same one again, or none, lets go of it.
   *  False when there was nothing to choose or to let go of. */
  pick(ray: Raycaster): boolean {
    if (!this.kit) return true;
    const [hit] = ray.intersectObject(this.kit.scene, true);
    const part = hit ? this.kit.partOf(hit.object) : null;
    if (!hit && !this.part) return false;
    if (part) part.node.worldToLocal(this.spot.copy(hit.point));
    this.choose(part === this.part ? null : part);
    return true;
  }

  orbit(dx: number, dy: number) {
    this.toSide = null;
    this.turn.yaw -= dx * 0.006;
    this.turn.pitch = MathUtils.clamp(this.turn.pitch + dy * 0.006, 0.04, 1.4);
    this.lay(this.t);
    this.redraw();
  }

  /** Shows the other side: what came out at the back. */
  otherSide() {
    this.toSide = (this.toSide ?? this.turn.yaw) + Math.PI;
    this.redraw();
  }

  /** How far the closed machine reaches from its middle on the floor plan. */
  private get reach() {
    const { max, min } = this.boxes[0];
    return Math.hypot(max.x - min.x, max.z - min.z) / 2;
  }

  /** Measured with all of its parts out, as `lay` has left them. */
  private faces(scene: Object3D, machine: HallMachine, unit: Unit) {
    const { elements } = machine.holder.matrixWorld;
    const yaw = Math.atan2(elements[8], elements[10]) + (unit.joined ? 0 : machine.aside[2]);
    const into = new Matrix4().makeRotationY(-yaw);
    const all = new Box3();
    scene.traverse((node) => {
      if (!(node instanceof Mesh)) return;
      node.geometry.computeBoundingBox();
      all.union(node.geometry.boundingBox!.clone().applyMatrix4(new Matrix4().multiplyMatrices(into, node.matrixWorld)));
    });
    const size = all.getSize(new Vector3());
    return { yaw, wide: size.x / 2, deep: size.z / 2 };
  }

  /** How the turn is shared: the eye goes round as far as the wall lets it, and the machine turns the rest. */
  private get turns() { return turnBoth(this.turn.yaw, this.standsFree); }

  /** How far the machine is turned now; whole, it stands as it always does. */
  private get spun() { return this.turns.machine * smooth(Math.min(1, this.t / (this.lead || ASIDE_STEPS))); }

  /** How far it comes out of its hollow, so as not to turn into the wall. */
  private out() {
    const { yaw, wide, deep } = this.facing;
    const way = new Vector3(Math.sin(yaw), 0, Math.cos(yaw));
    const ahead = this.box().getCenter(new Vector3()).sub(this.boxes[0].getCenter(new Vector3())).dot(way);
    return way.multiplyScalar(wayOut(this.spun, wide * this.apart, deep * this.apart, this.round(yaw + Math.PI) + ahead));
  }

  zoom(by: number) {
    this.turn.zoom = MathUtils.clamp(this.turn.zoom * by, 0.25, 1.35);
    this.redraw();
  }

  private lay(t: number) {
    if (!this.kit || !this.machine || !this.unit) return;
    const { joined } = this.unit;
    if (!joined || JOINED_APART[joined]) {
      const gone = smooth(Math.min(1, t / (this.lead || ASIDE_STEPS)));
      const [right, forward, turn, down = 0]: Aside = joined ? [...JOINED_APART[joined], 0] : this.machine.aside;
      const [x, y, z] = this.unit.pos ?? [0, 0, 0];
      this.kit.scene.rotation.y = (this.unit.rotY ?? 0) + turn * gone;
      this.kit.scene.position.set(x + right * gone, y + (this.machine.floor && !joined && !down ? RUG * gone : 0) - down * MathUtils.smoothstep(gone, OVER, 1), z + forward * gone);
    }
    this.kit.set(Math.max(0, t - this.lead));
    this.spin(this.kit.scene);
  }

  /** Turns it about the middle of all its parts. */
  private spin(scene: Object3D) {
    const { spun } = this;
    if (!spun) return;
    const { parent } = scene;
    const middle = this.box().getCenter(new Vector3());
    const to = middle.clone().add(this.out());
    parent?.worldToLocal(middle);
    parent?.worldToLocal(to);
    scene.position.sub(middle).applyAxisAngle(UP, spun).add(to);
    scene.rotation.y += spun;
    scene.updateMatrixWorld(true);
  }

  private show(t: number) {
    if (!this.kit || !this.machine || !this.unit) return;
    this.t = t;
    this.lay(t);
    // Whole, it is the closed model again, with its picture and its leads.
    this.kit.scene.visible = t > 0;
    this.exact.hide(this.machine, t > 0, this.unit);
    // The neighbours come back together with their shade on the table, not one before the other.
    const back = t === 0 && this.leaving;
    for (const thing of this.put) thing.visible = back;
    this.table?.show(!back);
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    if (!this.kit) return false;
    const still = this.still.matches;
    let moved = false;
    if (this.t !== this.goal) {
      const left = this.goal - this.t;
      const turning = this.t < this.lead || (this.t === this.lead && left < 0);
      const pace = this.leaving ? TOGETHER_S : this.steered ? STEERED_S : APART_S;
      const stride = (turning ? this.lead / TURN_S : this.kit.steps.length / pace) * dt;
      this.show(still || Math.abs(left) <= stride ? this.goal : this.t + Math.sign(left) * stride);
      moved = true;
    }
    // On the way out the machine is half together before the eye turns away.
    const wanted = this.leaving && this.t < this.lead + this.kit.steps.length / 2 ? 0 : 1;
    if (this.near !== wanted) {
      const stride = still ? 1 : dt / LOOK_S;
      this.near = wanted ? Math.min(1, this.near + stride) : Math.max(0, this.near - stride);
      moved = true;
    }
    if (this.toSide !== null) {
      const left = this.toSide - this.turn.yaw;
      const stride = (Math.PI / OTHER_SIDE_S) * dt;
      this.turn.yaw = still || Math.abs(left) <= stride ? this.toSide : this.turn.yaw + Math.sign(left) * stride;
      if (this.turn.yaw === this.toSide) this.toSide = null;
      this.lay(this.t);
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
      // Something may hang on the wall just over that line, where the head would be.
      const head = center.clone().setY(center.y + WALL_ROOM);
      wall.room = Math.max(0.5, Math.min(this.free(center, way), this.free(head, way)) - WALL_ROOM);
    }
    return wall.room;
  }

  /** How far it is that way to a wall, or to another machine on the floor. */
  private free(from: Vector3, way: Vector3) {
    const ray = new Ray(from, way);
    const near = this.tall.map((box) => ray.intersectBox(box, new Vector3())?.distanceTo(from) ?? FAR);
    return Math.min(this.clear(from, way, FAR), ...near);
  }

  /** The middle of it all, or from close by the chosen part. */
  private middle() {
    const middle = this.box().getCenter(new Vector3()).add(this.out());
    if (!this.part) return middle;
    const part = new Box3().setFromObject(this.part.node).getCenter(new Vector3());
    return middle.lerp(part, MathUtils.clamp((1 - this.turn.zoom) * 2.5, 0, 1));
  }

  /** Takes the camera from the visitor's eyes to the bench. */
  place(camera: PerspectiveCamera) {
    if (!this.kit || !this.machine) return;
    const { eye, center, turn } = this;
    const yaw = this.facing.yaw + this.turns.eye;
    const flat = Math.cos(turn.pitch);
    // All of it has to fit, also on a tall narrow screen.
    const across = camera.aspect;
    const share = Math.min(1, across);
    let open = Math.min(WIDEST, Math.max(tan(FOV / 2), HALF_WIDTH / across));
    const box = this.box();
    const size = box.getSize(new Vector3()).length() / 2;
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
    // A lamp above the parts and nearer than they are would be in the way.
    PAST_LAMPS.height.constant = box.max.y + 0.1;
    PAST_LAMPS.depth.setFromNormalAndCoplanarPoint(way.clone().negate(), center);
    const k = smooth(this.near);
    eye.position.copy(around(camera.position, eye.position, center, this.reach, k, this.round));
    eye.lookAt(center);
    camera.position.copy(eye.position);
    // The machine is in view all the way round it.
    camera.quaternion.slerp(eye.quaternion, smooth(Math.min(1, this.near * 2)));
    camera.fov += (fov - camera.fov) * k;
    camera.updateProjectionMatrix();
  }

  private empty() {
    if (!this.kit || !this.machine || !this.unit) return;
    seeLamps();
    for (const thing of this.put) thing.visible = true;
    this.exact.hide(this.machine, false, this.unit);
    this.exact.dropKit(this.kit.scene);
    this.table?.dispose();
    Object.assign(this, { kit: null, table: null, machine: null, unit: null, part: null, put: [], t: 0, goal: 0, near: 0 });
    this.redraw();
  }
}
