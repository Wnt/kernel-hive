// The lamps of a machine and what opens on it: disc trays, drive levers, doors. In the
// model each is a node with a name of its own and a few words about itself
// (docs/lab/HQ-LIVE-PARTS.md). A lamp is lit by what the machine does; a part is opened
// and shut by a click on it or on its button, or by the machine itself.
import {
  Box3, BufferAttribute, BufferGeometry, Color, Matrix4, Mesh, MeshBasicMaterial, Quaternion, Ray, Vector3,
  type Material, type Object3D,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { LampWords } from '../../three/streamClient/lamps';
import { Display, DISPLAY } from './display';
import { panelOf, type Panel } from './lightPanels';
import { asItIs } from './picture';
import { inSight } from './shown';
import { TapeRun } from './tapeRun';
import { Pace, Turner, type Turning } from './turner';
import { joinedName } from './wholeModel';

type Three = [number, number, number];
interface About extends Turning {
  on?: string;
  name?: string;
  open?: { move?: Three; axis?: Three; deg?: number; time?: number };
  behind?: string;
  /** The part that a lamp or another part sits on. */
  rides?: string;
  works?: string;
  press?: Three;
  /** How a button turns when it is pressed: axis and degrees. */
  tilt?: { press?: [...Three, number] };
}
/** What the machine is doing now: whether it is on, and what its emulator tells of it. */
export interface State { on: boolean; words: LampWords | null; beat?: boolean; model?: string; panel?: Panel | null }

/** The mesh that lights the lamps. */
export const LIT_LAMPS = 'lit lamps';
const LAMP = /^lamp_(.+)$/;
/** What a door moves of itself: one press opens and shuts both. */
const ARM = /_arm$/;
const OPENS = /^(tray|door|lid|flap|lever)_/;
const BUTTON = /^button_/;
const LEVER = /^lever_/;
/** Lamps that are lit as long as the machine is on: all is well, the network is plugged in. */
const STEADY = new RegExp(`^(${[
  'power|monitor|mains|run|supply(_\\d+)?|diag_\\d+|link|lan_link|switch|ready|online|select|std|column|mouse|source_0',
  'lsi_run|ready_\\d+|addressing_22|\\w+_(power|ready|normal|confidence_a\\d+)',
].join('|')})$`);
/** What some models show while the machine runs, by the name of the model: an MP code of 8000, the glow of the data lamps. */
const RUNS: Record<string, RegExp> = {
  star8010: /^mp_([0-6]|[7-9]|1[0-24-9]|2[1-6])$/,
  gt40: /^data_\d+$/,
  dn3500: /^(pwr|a|d)$/, // as in a photo of a DN3000 at its login picture
  dn10000: /^display$/,
};
/** One moment of a machine that no station runs, by the name of the model: the lamps that a photo of it at work shows lit. */
const MOMENT: Record<string, RegExp> = {
  elea9003: new RegExp(`^(${[
    'mem_([35]|1[379]|2[59])|tempi_1|errori_13|varie_3|tel_[135]|caratteri_7|registri_(6|31|4[3457])',
    'nastri_(3[7-9]|4[0-8])|verde_(21|23|36)|alim_([12567]|13)',
  ].join('|')})$`),
};
/** Goes on and off for as long as the machine runs. */
const BEATS = 'heartbeat';
const BEAT_S = 0.5;
/** The lamp of the port that the network cable is in. */
const TRAFFIC = /^(net_0|socket|(nic|lan)_active(_0)?)$/;
/** A lamp for one bit of a register. */
const BIT = /^(.+)_(\d+)$/;
const DRIVES = ['hd', 'cd', 'fd0', 'fd1'];
/** A drive in a box of its own, by the name of the model: its lamp is for that drive alone. */
const BOXED: Record<string, string[]> = { jaz1gb: ['jaz'], jaz1gb_foot: ['jaz'] };
/** The one disk of a machine with a row of them: the first, or each drive of an array, which reads and writes across them all. */
const DISKS = /^(hd_0|drive_\d+)$/;
/** Millimetres round a part, within which one still hits it. */
const SLACK = 4;
const PRESS_S = 0.12;

const ease = (x: number) => x * x * (3 - 2 * x);
const read = ({ userData }: Object3D): About => {
  const { hq } = userData as { hq?: unknown };
  return (typeof hq === 'string' ? JSON.parse(hq) : hq ?? {}) as About;
};
/** The model of the box beside the machine that a lamp is on, if its lamps follow a drive of their own. */
const boxOf = (node: Object3D): string | undefined => {
  for (let up = node.parent; up; up = up.parent) {
    const model = Object.keys(BOXED).find((name) => up!.name === joinedName(name));
    if (model) return model;
  }
  return undefined;
};
const meshesOf = (node: Object3D) => {
  const all: Mesh[] = [];
  node.traverse((part) => { if (part instanceof Mesh) all.push(part); });
  return all;
};

/** Whether a lamp is lit, by its name without `lamp_`. */
export function isLit(name: string, { on, words, beat = true, model = '', panel }: State): boolean {
  if (MOMENT[model]?.test(name)) return true;
  if (!on) return false;
  if (name === BEATS) return beat;
  if (panel?.isLit(name)) return true;
  if (words?.has.includes(name)) return words.on.includes(name);
  if (STEADY.test(name) || RUNS[model]?.test(name)) return true;
  if (!words) return false;
  if (name === 'drive') return (BOXED[model] ?? DRIVES).some((drive) => words.on.includes(drive));
  const [, register, bit] = BIT.exec(name) ?? [];
  const value = words.bits?.[register];
  if (value !== undefined) return Math.floor(value / 2 ** Number(bit)) % 2 === 1; // more bits than >> takes
  return words.on.includes(DISKS.test(name) ? 'hd' : TRAFFIC.test(name) ? 'net' : name);
}

/** How a lever stands, by its whole name, on a machine that tells of its switches; undefined where it does not. */
function standsUp(id: string, { has, on, bits }: LampWords): boolean | undefined {
  if (has.includes(id)) return on.includes(id);
  const [, row, bit] = BIT.exec(id) ?? [];
  const value = bits?.[row];
  return value === undefined ? undefined : Math.floor(value / 2 ** Number(bit)) % 2 === 1;
}

/** Puts copies of a model's lamps on another one of the same machine, whose own are painted on. */
export function bringLamps(from: Object3D, to: Object3D) {
  const machine = to.getObjectByName('machine') ?? to;
  from.traverse((node) => {
    if (!LAMP.test(node.name) || LAMP.test(node.parent?.name ?? '')) return;
    const lamp = node.clone();
    for (const mesh of meshesOf(lamp)) {
      mesh.visible = true;
      mesh.geometry = mesh.geometry.clone(); // that model may go away before this one
      mesh.material = (mesh.material as Material).clone();
    }
    machine.add(lamp);
  });
}

/**
 * One drawing over the lamps, of whichever of them are lit. A lit lamp has the colour that its
 * photo gives, in a bright room and in a dark one: as light of the room it would fade to white.
 */
class Lamps {
  private spans: { name: string; box?: string; from: number; count: number }[] = [];
  private shown = '';
  readonly mesh: Mesh<BufferGeometry, MeshBasicMaterial>;

  constructor(model: Object3D, nodes: Object3D[]) {
    const frame = model.matrixWorld.clone().invert();
    const points: number[] = [];
    const colors: number[] = [];
    const at = new Vector3();
    for (const node of nodes) {
      const from = points.length / 3;
      const color = new Color(read(node).on ?? '#ffffff');
      for (const mesh of meshesOf(node)) {
        const { index, attributes: { position } } = mesh.geometry;
        const own = new Matrix4().multiplyMatrices(frame, mesh.matrixWorld);
        for (let i = 0; i < (index?.count ?? position.count); i += 1) {
          at.fromBufferAttribute(position as BufferAttribute, index ? index.getX(i) : i).applyMatrix4(own);
          points.push(at.x, at.y, at.z);
          colors.push(color.r, color.g, color.b);
        }
      }
      this.spans.push({ name: LAMP.exec(node.name)![1], box: boxOf(node), from, count: points.length / 3 - from });
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(points), 3));
    geometry.setAttribute('color', new BufferAttribute(new Float32Array(colors), 3));
    geometry.setIndex(new BufferAttribute(new (points.length / 3 > 0xffff ? Uint32Array : Uint16Array)(points.length / 3), 1));
    geometry.setDrawRange(0, 0);
    this.mesh = new Mesh(geometry, new MeshBasicMaterial({
      vertexColors: true, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
    }));
    asItIs(this.mesh);
    this.mesh.name = LIT_LAMPS;
    model.add(this.mesh);
    this.join(model, nodes);
  }

  /** The dark lamps of a material are drawn together too. */
  private join(model: Object3D, nodes: Object3D[]) {
    const frame = model.matrixWorld.clone().invert();
    const by = new Map<Material, Mesh[]>();
    for (const mesh of nodes.flatMap(meshesOf)) {
      if (!Array.isArray(mesh.material)) by.set(mesh.material, [...by.get(mesh.material) ?? [], mesh]);
    }
    for (const [material, meshes] of by) {
      if (meshes.length < 2) continue;
      const shapes = meshes.map((mesh) => mesh.geometry.clone().applyMatrix4(frame.clone().multiply(mesh.matrixWorld)));
      const geometry = mergeGeometries(shapes) as BufferGeometry | null;
      if (!geometry) continue; // they go on being drawn one by one
      model.add(new Mesh(geometry, material));
      for (const mesh of meshes) mesh.visible = false;
    }
  }

  get beats() { return this.spans.some(({ name }) => name === BEATS); }

  /** Lights those that are lit now, and says whether that is any change. */
  show(state: State): boolean {
    const lit = this.spans.filter(({ name, box }) => isLit(name, box ? { ...state, model: box } : state));
    const shown = lit.map(({ from }) => from).join();
    if (shown === this.shown) return false;
    this.shown = shown;
    const index = this.mesh.geometry.index!;
    const corners = lit.flatMap(({ from, count }) => Array.from({ length: count }, (_, i) => from + i));
    index.array.set(corners);
    index.needsUpdate = true;
    this.mesh.geometry.setDrawRange(0, corners.length);
    return true;
  }
}

interface Part {
  id: string;
  node: Object3D;
  about: About;
  box: Box3;
  at: Vector3;
  turned: Quaternion;
  /** How far open, or down for a button, from 0 to 1, and where it is going. */
  share: number;
  goal: number;
  /** How the machine itself said last that a lever stands. */
  told?: boolean;
}

/** What is different: something is on its way, or only other lamps are lit. That is one new picture and no
 *  motion, for which the hall would be drawn less finely (picture.ts). */
interface Change { moved: boolean; lit: boolean }

/** The lamps and moving parts of one model. */
class Live {
  private parts: Part[];
  /** Those that stay where they are, and those on each part that moves. */
  private lamps: Lamps[];
  private display: Display | null;
  private turners: (Turner | TapeRun)[] = [];
  private pace = new Pace();

  constructor(readonly model: Object3D, private name: string) {
    model.updateMatrixWorld(true);
    this.panel = panelOf(name);
    const named: Object3D[] = [];
    model.traverse((node) => { if (LAMP.test(node.name) || OPENS.test(node.name) || BUTTON.test(node.name)) named.push(node); });
    if (this.panel?.turnOf) {
      model.traverse((node) => {
        const about = read(node);
        if (about.runs) this.turners.push(new TapeRun(node, about.runs));
        else if (about.spins || about.slides) this.turners.push(new Turner(node, about));
      });
    }
    this.parts = named.filter(({ name }) => !LAMP.test(name)).map((node): Part => {
      const box = new Box3();
      const frame = node.matrixWorld.clone().invert();
      for (const mesh of meshesOf(node)) {
        box.union(new Box3().setFromBufferAttribute(mesh.geometry.attributes.position as BufferAttribute)
          .applyMatrix4(frame.clone().multiply(mesh.matrixWorld)));
      }
      return {
        id: node.name, node, about: read(node), box: box.expandByScalar(SLACK), at: node.position.clone(), turned: node.quaternion.clone(), share: 0, goal: 0,
      };
    }).filter(({ about }) => about.open || about.press);
    for (const part of this.parts) {
      const under = this.node(part.about.rides ?? '');
      if (!under) continue;
      under.attach(part.node);
      Object.assign(part, { at: part.node.position.clone(), turned: part.node.quaternion.clone() });
    }
    // A lamp of two materials has children with names like its own.
    const lamps = named.filter(({ name, parent }) => LAMP.test(name) && !LAMP.test(parent?.name ?? ''));
    const on = new Map<Object3D, Object3D[]>();
    for (const lamp of lamps) {
      const part = this.node(read(lamp).rides ?? '');
      part?.attach(lamp);
      on.set(part ?? model, [...on.get(part ?? model) ?? [], lamp]);
    }
    this.lamps = [...on].map(([holder, some]) => new Lamps(holder, some));
    const glass = model.getObjectByName(DISPLAY);
    this.display = glass instanceof Mesh ? new Display(glass) : null;
  }

  get empty() { return !this.turners.length && !this.parts.length && !this.lamps.length && !this.display; }

  private state: State = { on: false, words: null };
  private clock = 0;
  private panel: Panel | null;

  light(state: State) {
    this.state = state;
    const now = { ...state, model: this.name, beat: this.clock < BEAT_S, panel: this.panel };
    const text = state.on ? state.words?.text ?? '' : '';
    return [this.display?.show(text), ...this.lamps.map((lamps) => lamps.show(now))].includes(true);
  }

  private beat(dt: number) {
    if (!this.state.on) return false;
    const { panel } = this;
    if (panel) {
      const lit = panel.play(dt) && this.light(this.state);
      return (this.pace.due(dt) && this.turners.map((one) => one.show(panel)).includes(true)) || lit;
    }
    if (!this.lamps.some(({ beats }) => beats)) return false;
    this.clock = (this.clock + dt) % (2 * BEAT_S);
    return this.light(this.state);
  }

  node(id: string) { return this.parts.find((part) => part.id === id)?.node ?? null; }

  /** The part a ray hits first, how far away, and whether something opens before it. */
  hit(ray: Ray): { id: string; distance: number; deep: boolean } | null {
    const local = new Ray();
    const spot = new Vector3();
    const hits: { about: About; id: string; distance: number }[] = [];
    for (const { id, node, box, about } of this.parts) {
      local.copy(ray).applyMatrix4(new Matrix4().copy(node.matrixWorld).invert());
      if (local.intersectBox(box, spot)) hits.push({ about, id, distance: spot.applyMatrix4(node.matrixWorld).distanceTo(ray.origin) });
    }
    if (!hits.length) return null;
    hits.sort((a, b) => a.distance - b.distance);
    const [first] = hits;
    // The box of a bulging door holds the flap in it, and what one reaches through that when it is open.
    const { id, distance, about: { behind } } = hits.find(({ about }) => about.rides === first.id)
      ?? hits.find(({ about }) => this.parts.some((flap) => flap.id === about.behind && flap.share === 1 && flap.about.rides === first.id))
      ?? first;
    return { id, distance, deep: behind !== undefined };
  }

  /** What a click on a part moves: a button works another one. */
  private target(id: string) {
    const part = this.parts.find((one) => one.id === id);
    if (part && ARM.test(id)) return this.parts.find((one) => one.id === part.about.behind) ?? part;
    return part?.about.works ? this.parts.find((one) => one.id === part.about.works) : part;
  }

  /** What to call a part, and whether a click would open it. */
  tell(id: string) {
    const target = this.target(id);
    return { name: target?.about.name ?? this.parts.find((part) => part.id === id)?.about.name ?? '', open: !target?.goal, moves: Boolean(target?.about.open) };
  }

  click(id: string) {
    const part = this.parts.find((one) => one.id === id);
    if (part?.about.press) part.goal = 1;
    const target = this.target(id);
    if (target?.about.open) this.move(target, target.goal ? 0 : 1);
  }

  /** Moves the levers as the switches of the machine stand, which a program can change too; says whether any did.
   *  One that the visitor has just thrown is there already. */
  follow(words: LampWords | null) {
    let moved = false;
    for (const part of this.parts) {
      const up = words && LEVER.test(part.id) ? standsUp(part.id, words) : undefined;
      if (up === part.told) continue;
      part.told = up;
      if (up === undefined || part.goal === Number(up)) continue;
      this.move(part, Number(up));
      moved = true;
    }
    return moved;
  }

  /** Where a part is hit, in the hall, and how wide that place is on its narrow side, in metres. */
  room(id: string) {
    const part = this.parts.find((one) => one.id === id);
    if (!part) return null;
    const { box, node } = part;
    const size = box.getSize(new Vector3()).multiply(node.getWorldScale(new Vector3()));
    return { at: box.getCenter(new Vector3()).applyMatrix4(node.matrixWorld), wide: Math.min(size.x, size.y) };
  }

  /** What stands before a part is opened with it, and what is behind it shut. A door takes its arm along. */
  private move(part: Part, goal: number) {
    part.goal = goal;
    for (const other of this.parts) {
      if (other.goal === goal) continue;
      const after = other.about.behind === part.id;
      if (goal ? part.about.behind === other.id || (after && ARM.test(other.id)) : after) this.move(other, goal);
    }
  }

  /** The machine itself opens or shuts a drive. */
  set(drive: string, open: boolean) {
    const part = this.parts.find(({ id, about }) => about.open && OPENS.test(id) && id.replace(OPENS, '') === drive);
    if (part) this.move(part, Number(open));
  }

  shut() {
    for (const part of this.parts) {
      Object.assign(part, { share: 0, goal: 0, told: undefined });
      this.pose(part);
    }
  }

  /** `seen`: its lamps are in the hall for somebody to see, and go on and off. */
  update(dt: number, seen: boolean): Change {
    const lit = seen && this.beat(dt);
    let moved = false;
    for (const part of this.parts) {
      const { about, share, goal } = part;
      if (share === goal) continue;
      const waits = this.parts.some((other) => (goal ? about.behind === other.id && other.share < 1 : other.about.behind === part.id && other.share > 0));
      moved = true;
      if (waits) continue;
      const step = dt / (about.open ? about.open.time ?? 0.6 : PRESS_S);
      part.share = goal ? Math.min(1, share + step) : Math.max(0, share - step);
      if (!about.open && part.share === 1) part.goal = 0; // a button comes up again
      this.pose(part);
    }
    return { moved, lit };
  }

  private pose({ node, about: { open, press, tilt }, at, turned, share }: Part) {
    const by = ease(share);
    const way = open?.move ?? press;
    node.position.copy(at);
    if (way) node.position.addScaledVector(new Vector3(...way), by);
    node.quaternion.copy(turned);
    const [x, y, z, deg] = open?.axis ? [...open.axis, open.deg ?? 0] : tilt?.press ?? [1, 0, 0, 0];
    if (deg) node.quaternion.premultiply(new Quaternion().setFromAxisAngle(new Vector3(x, y, z).normalize(), (deg * by * Math.PI) / 180));
    node.updateMatrixWorld(true);
  }
}

/** The live parts of all models that stand near, and what each of their machines does. */
export class LiveParts {
  private made = new Map<Object3D, { live: Live; machine: object }>();
  private words = new Map<object, LampWords>();

  /** Makes a model that has just arrived ready, dark and shut. */
  prepare(model: Object3D, machine: object, on: boolean, name = '') {
    const live = new Live(model, name);
    if (live.empty) return;
    this.made.set(model, { live, machine });
    const words = this.words.get(machine) ?? null;
    live.light({ on, words });
    for (const drive of words?.open ?? []) live.set(drive, true);
    live.follow(words);
  }

  has(model: Object3D) { return this.made.has(model); }

  forget(model: Object3D) { this.made.delete(model); }

  /** A machine that goes takes all its models along: one that stayed here would keep its whole room in memory. */
  forgetMachine(machine: object) {
    for (const [model, made] of this.made) if (made.machine === machine) this.made.delete(model);
    this.words.delete(machine);
  }

  private of(machine: object) { return [...this.made.values()].filter((one) => one.machine === machine).map(({ live }) => live); }

  /** What the machine said last. */
  says(machine: object) { return this.words.get(machine) ?? null; }

  /** Says whether anything looks different now. */
  tell(machine: object, on: boolean, words: LampWords | null): boolean {
    const before = this.words.get(machine)?.open ?? [];
    if (words) this.words.set(machine, words);
    else this.words.delete(machine);
    let changed = false;
    for (const live of this.of(machine)) {
      changed = [live.light({ on, words }), live.follow(words)].includes(true) || changed;
      // Only what the machine moves itself: a drive the visitor opened stays open.
      for (const drive of new Set([...before, ...words?.open ?? []])) {
        const open = words?.open.includes(drive) ?? false;
        if (open === before.includes(drive)) continue;
        live.set(drive, open);
        changed = true;
      }
    }
    return changed;
  }

  hit(model: Object3D, ray: Ray) { return this.made.get(model)?.live.hit(ray) ?? null; }

  node(model: Object3D, id: string) { return this.made.get(model)?.live.node(id) ?? null; }

  room(model: Object3D, id: string) { return this.made.get(model)?.live.room(id) ?? null; }

  about(model: Object3D, id: string) { return this.made.get(model)?.live.tell(id) ?? null; }

  click(model: Object3D, id: string) { this.made.get(model)?.live.click(id); }

  shut(machine: object) { for (const live of this.of(machine)) live.shut(); }

  update(dt: number): Change {
    const all = { moved: false, lit: false };
    // Models are kept after their room was left, and nobody sees the panels of those.
    for (const [model, { live }] of this.made) {
      const { moved, lit } = live.update(dt, inSight(model));
      all.moved ||= moved;
      all.lit ||= lit;
    }
    return all;
  }
}
