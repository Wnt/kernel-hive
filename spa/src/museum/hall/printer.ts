// The office printer with its moving parts: doors, trays, lid and paper stand as
// the printer says (m477Flags of its station page), and a ray finds what of it
// one can use.
import {
  Box3, BoxGeometry, CatmullRomCurve3, Mesh, MeshBasicMaterial, MeshStandardMaterial, TubeGeometry, Vector3,
  type Object3D, type PerspectiveCamera, type Raycaster,
} from 'three';
import { disposeTree } from './exact';
import { HeldSheets, sheetShape, type Leaf } from './heldSheets';
import { Joint } from './joint';
import { Pages, type Paper } from './pages';
import {
  IN_BIN, IN_FEEDER, IN_TRAY_1, IN_TRAY_2, JAMMED, JOINTS, LINE_JACK, ON_GLASS, ON_TABLE, PANEL_VIEW, SPOTS,
  type JointName, type Lying, type Spot, type Three,
} from './printerParts';
import { fillPicture } from './seat';

const MOST_IN_BIN = 6;
const MOST_ON_TABLE = 5;
const THICK = 0.45; // mm from one sheet of a pile to the next
const BEHIND = 0.35; // turned this far, the leads to the wall would sweep the table

export interface PrinterState {
  flags: Readonly<Record<string, boolean>>;
  /** Newest first, as it lies on top. */
  bin: Leaf[];
  /** Taken out of the bin and lying on the table. */
  taken: Leaf[];
  /** Pictures of the documents to copy or scan. */
  feeder: string | null;
}

export type View = 'whole' | 'panel';
const quarter = Math.PI / 2;

export class PrinterRig {
  view: View = 'whole';
  readonly held: HeldSheets;
  private root: Object3D;
  private joints = new Map<JointName, Joint>();
  private spots: { spot: Spot; target: Mesh; frame: Mesh }[] = [];
  private pages: Pages;
  private paper = new MeshStandardMaterial({ color: '#f6f4ee', roughness: 0.92 });
  private bin: Paper[];
  private pile: Paper[];
  private feeder: Paper;
  private plain: Record<string, Paper>;
  private cord: Mesh;
  private leads: Object3D[];
  private flags: PrinterState['flags'] = {};
  /** How far the newest sheet has come out, 1 when it lies in the bin. */
  private out = 1;
  private newest: string | null | undefined;
  private yaw = { now: 0, goal: 0 };
  private pitch = 0.36;
  private rest: number;

  /** `guest`: it came beside a machine, on a small table with a sign and no leads to the wall. */
  constructor(readonly scene: Object3D, private redraw: () => void, private guest = false) {
    this.root = scene.getObjectByName('machine') ?? scene;
    this.rest = scene.rotation.y;
    this.pages = new Pages(redraw);
    this.held = new HeldSheets(this.pages);
    scene.updateMatrixWorld(true);
    for (const [name, { node, travel, speed }] of Object.entries(JOINTS)) {
      const found = this.root.getObjectByName(node);
      if (found) this.joints.set(name as JointName, new Joint(found, travel, speed));
    }
    for (const spot of SPOTS) this.spots.push(this.stake(spot));
    this.bin = Array.from({ length: MOST_IN_BIN }, (_, i) => this.sheet(IN_BIN, i));
    this.pile = Array.from({ length: MOST_ON_TABLE }, (_, i) => this.sheet(ON_TABLE, i));
    this.feeder = this.sheet(IN_FEEDER);
    this.plain = {
      glassDoc: this.sheet(ON_GLASS), tray2Paper: this.sheet(IN_TRAY_2), doorTray1: this.sheet(IN_TRAY_1),
      ...Object.fromEntries(Object.entries(JAMMED).map(([flag, lying]) => [flag, this.sheet(lying)])),
    };
    this.cord = this.phoneCord();
    this.dull();
    this.leads = ['cable_mains', 'cable_net', 'cables'].flatMap((name) => this.root.getObjectByName(name) ?? []);
  }

  /** Read from close by, the panel would be hidden by the lamps that shine in its glass. */
  private dull() {
    for (const name of ['screen', 'top_cover']) {
      this.root.getObjectByName(name)?.traverse((part) => {
        if (!(part instanceof Mesh) || !(part.material instanceof MeshStandardMaterial) || part.material.roughness > 0.2) return;
        part.material.roughness = 0.4;
        part.material.userData.sheen = 0.25;
      });
    }
  }

  /** Puts a thing that was measured with everything shut on the part it moves with. */
  private fix(thing: Object3D, on?: JointName) {
    this.root.add(thing);
    const joint = on && this.joints.get(on);
    if (joint) joint.node.attach(thing);
  }

  private stake(spot: Spot) {
    const box = (from: Three, to: Three) => {
      const [low, high] = [new Vector3(...from), new Vector3(...to)];
      const made = new Mesh(new BoxGeometry(...high.clone().sub(low).toArray()), new MeshBasicMaterial());
      made.position.copy(low).add(high).divideScalar(2);
      made.rotation.x = spot.tilt ?? 0;
      this.fix(made, spot.on);
      return made;
    };
    const target = box(spot.low, spot.high);
    target.visible = false;
    const frame = box(...spot.shows ?? [spot.low, spot.high]);
    frame.layers.disableAll(); // only the line round it is drawn
    return { spot, target, frame };
  }

  private sheet({ at: [x, y, z], dip, size, on }: Lying, i = 0): Paper {
    const paper = new Mesh(sheetShape(...size), this.paper.clone());
    paper.rotation.set(dip - quarter, 0, 0);
    // No two sheets fall on a pile alike.
    if (i) paper.rotation.z = Math.sin(i * 2.3) * 0.02;
    paper.position.set(x + Math.sin(i * 1.7) * 2, y + i * THICK, z);
    paper.visible = false;
    this.fix(paper, on);
    return paper;
  }

  /** The phone lead from the LINE jack down to the table. */
  private phoneCord() {
    const [x, y, z] = LINE_JACK;
    const way = new CatmullRomCurve3([
      [x, y, z], [x, y - 4, z - 28], [x + 5, y - 120, z - 45], [x + 8, 12, z - 40], [x + 20, 2, z - 90], [x + 25, 2, z - 190],
    ].map((point) => new Vector3(...point as [number, number, number])));
    const cord = new Mesh(new TubeGeometry(way, 40, 1.8, 6), new MeshStandardMaterial({ color: '#2a2a2c', roughness: 0.6 }));
    const plug = new Mesh(new BoxGeometry(11, 8, 20), new MeshStandardMaterial({ color: '#d9d7cf', roughness: 0.4 }));
    plug.position.set(x, y, z - 6);
    cord.add(plug);
    cord.visible = false;
    this.root.add(cord);
    return cord;
  }

  show({ flags, bin, taken, feeder }: PrinterState) {
    this.flags = flags;
    const aim = (name: JointName, open: boolean) => { const joint = this.joints.get(name); if (joint) joint.goal = Number(open); };
    aim('inner', Boolean(flags.doorOpen));
    aim('rear', Boolean(flags.rearOpen));
    aim('tray2', Boolean(flags.tray2Out));
    aim('lid', Boolean(flags.lidOpen));
    const top = bin[0]?.key ?? null;
    // A sheet that comes while one watches slides out; those there already just lie there.
    if (top && this.newest !== undefined && top !== this.newest && !this.held.open) this.out = 0;
    this.newest = top;
    this.lay(this.bin, bin);
    this.lay(this.pile, taken);
    this.feeder.visible = feeder !== null || Boolean(flags.feederDocDown || flags.feederDocUp);
    this.pages.print(this.feeder, feeder);
    for (const [flag, paper] of Object.entries(this.plain)) paper.visible = flag !== 'doorTray1' && Boolean(flags[flag]);
    this.redraw();
  }

  /** The newest of them on top of a pile. */
  private lay(pile: Paper[], leaves: Leaf[]) {
    const high = Math.min(pile.length, leaves.length);
    pile.forEach((paper, i) => {
      paper.visible = i < high;
      this.pages.print(paper, i === high - 1 ? leaves[0].pages[0] ?? null : null);
    });
  }

  private get topSheet() { return this.bin.filter(({ visible }) => visible).pop(); }

  /** Drags the printer round on its table, and the eye up and down before it. */
  turn(dx: number, dy: number) {
    this.yaw.goal += dx * 0.009;
    this.pitch = Math.min(1.25, Math.max(0.04, this.pitch + dy * 0.005));
    this.redraw();
  }

  look(view: View) {
    this.view = view;
    if (view === 'panel') this.faceFront(); // from where it is read
    this.redraw();
  }

  private faceFront() { this.yaw.goal = Math.round(this.yaw.goal / (4 * quarter)) * 4 * quarter; }

  /** Back as it stood before anybody touched it. */
  leave() {
    this.held.show([]);
    this.faceFront();
    this.view = 'whole';
    this.pitch = 0.36;
    this.redraw();
  }

  /** Presses the button that belongs to a spot. */
  press({ presses }: Spot) { if (presses) this.joints.get(presses)?.press(); }

  update(dt: number): boolean {
    this.unfold();
    let moved = this.held.update(dt);
    for (const joint of this.joints.values()) moved = joint.update(dt) || moved;
    if (this.yaw.now !== this.yaw.goal) {
      this.yaw.now += (this.yaw.goal - this.yaw.now) * (1 - Math.exp(-12 * dt));
      if (Math.abs(this.yaw.now - this.yaw.goal) < 1e-3) this.yaw.now = this.yaw.goal;
      this.scene.rotation.y = this.rest + this.yaw.now;
      moved = true;
    }
    const facing = !this.guest && Math.cos(this.yaw.now) > Math.cos(BEHIND);
    for (const lead of this.leads) lead.visible = facing;
    this.cord.visible = Boolean(this.flags.cordIn) && facing;
    // Paper goes on tray 1 when the tray is there for it.
    this.plain.doorTray1.visible = Boolean(this.flags.doorTray1) && (this.joints.get('front')?.now ?? 1) > 0.97;
    const { topSheet } = this;
    if (this.out < 1 && topSheet) {
      this.out = Math.min(1, this.out + dt / 1.1);
      const [, y, z] = IN_BIN.at;
      const back = (1 - this.out) * IN_BIN.size[1];
      topSheet.position.z = z - back * Math.cos(IN_BIN.dip);
      topSheet.position.y = y + this.bin.indexOf(topSheet) * THICK + back * Math.sin(IN_BIN.dip);
      moved = true;
    }
    return moved;
  }

  /** The door comes down before the end of tray 1 swings out, and waits for it on the way up. */
  private unfold() {
    const { flags } = this;
    const [front, leaf] = [this.joints.get('front'), this.joints.get('leaf')];
    if (leaf) leaf.goal = Number(Boolean(flags.doorTray1) && (front?.now ?? 1) > 0.97);
    if (front) front.goal = Number(Boolean(flags.doorOpen || flags.doorTray1) || (leaf?.now ?? 0) > 0.03);
  }

  /** Where the eye belongs: before the whole printer with whatever stands open, or close to its panel. */
  readonly pose = (eye: PerspectiveCamera, aspect: number) => {
    const { matrixWorld } = this.root;
    const world = ([x, y, z]: readonly number[]) => new Vector3(x, y, z).applyMatrix4(matrixWorld);
    if (this.view === 'panel') {
      const ahead = new Vector3(...PANEL_VIEW.normal).transformDirection(matrixWorld).negate();
      fillPicture(PANEL_VIEW.points.map(world), ahead, aspect, eye);
      return;
    }
    const { flags, pile } = this;
    const reach = new Box3(new Vector3(-215, 0, -236), new Vector3(215, flags.lidOpen ? 735 : 415, 240));
    if (this.guest) reach.max.set(370, reach.max.y, 525); // its sign too
    if (flags.tray2Out) reach.max.z = Math.max(reach.max.z, 455);
    if (flags.doorOpen) reach.max.z = Math.max(reach.max.z, 420);
    if (flags.doorTray1) reach.max.z = 540;
    if (pile[0].visible) reach.max.z = Math.max(reach.max.z, 525);
    const corners = [reach.min, reach.max].flatMap(({ x }) => [reach.min, reach.max].flatMap(({ y }) => (
      [reach.min, reach.max].map(({ z }) => world([x, y, z])))));
    // The printer turns, the eye stays in front of where it stood.
    const front = new Vector3(0, 0, 1).transformDirection(this.scene.parent?.matrixWorld ?? matrixWorld);
    fillPicture(corners, front.multiplyScalar(-Math.cos(this.pitch)).setY(-Math.sin(this.pitch)), aspect, eye);
  };

  hold(camera: PerspectiveCamera) { this.held.hold(camera); }

  /** What of the printer a ray hits first: a spot, the pile of sheets on the table, or null beside it all. */
  hit(ray: Raycaster): Spot | 'pile' | null {
    const there = new Map<Object3D, Spot | 'pile'>();
    for (const { spot, target } of this.spots) if (!spot.when || this.flags[spot.when]) there.set(target, spot);
    if (this.pile[0].visible) there.set(this.pile[0], 'pile');
    const [found] = ray.intersectObjects([...there.keys()], false);
    return found ? there.get(found.object)! : null;
  }

  /** What to draw a line round for a spot. */
  shapeOf(aimed: Spot | 'pile'): Object3D[] {
    if (aimed === 'pile') return this.pile.filter(({ visible }) => visible);
    const joint = aimed.on && !['feeder', 'paper2'].includes(aimed.name) ? this.joints.get(aimed.on) : undefined;
    // Of what is shut only the front shows, and the front door has two spots.
    if (joint && (!aimed.shows || joint.goal)) return [joint.node];
    return this.spots.filter(({ spot }) => spot === aimed).map(({ frame }) => frame);
  }

  spotsOf(part: string): Spot[] { return this.spots.filter(({ spot }) => spot.parts?.includes(part)).map(({ spot }) => spot); }

  /** Puts it where the held sheets can follow the eye, once its model stands in the hall. */
  stand() { this.scene.parent?.add(this.held.group); }

  dispose() {
    this.pages.dispose();
    this.held.group.removeFromParent();
    disposeTree(this.held.group);
  }
}
