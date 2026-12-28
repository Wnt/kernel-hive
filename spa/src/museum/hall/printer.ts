// The office printer with its moving parts: doors, trays, lid and paper stand as
// the printer says (m477Flags of its station page), and a ray finds what of it
// one can use.
import {
  Box3, BoxGeometry, CatmullRomCurve3, Mesh, MeshBasicMaterial, MeshStandardMaterial, Raycaster, TubeGeometry, Vector3,
  type Object3D, type PerspectiveCamera, type Ray,
} from 'three';
import { Bundle } from './bundle';
import type { Ink } from './ink';
import { Joint } from './joint';
import { LooseSheets } from './loose';
import { Pages, type Page, type Paper } from './pages';
import { disposePen, PEN_NAMES, penOnTable, Writer } from './pens';
import {
  IN_BIN, IN_FEEDER, IN_TRAY_1, IN_TRAY_2, JAMMED, JOINTS, LINE_JACK, ON_GLASS, ON_TABLE, PANEL_VIEW, SPOTS,
  carried, outOfPrinter, SLOT_Z, type JointName, type Placed, type Spot, type Three,
} from './printerParts';
import { fillPicture, NEAREST } from './seat';
import { sheetShape, type Leaf } from './sheet';

const MOST_IN_BIN = 6;
const MOST_ON_TABLE = 5;
const BIN = SPOTS.find(({ name }) => name === 'bin')!;
const GLASS = SPOTS.find(({ name }) => name === 'glass')!;
const FEEDER = SPOTS.find(({ name }) => name === 'feeder')!;
const BEHIND = 0.35; // turned this far, the leads to the wall would sweep the table

export interface PrinterState {
  flags: Readonly<Record<string, boolean>>;
  /** Newest first, as it lies on top. */
  bin: Leaf[];
  /** Taken out of the bin and lying on the table. */
  taken: Leaf[];
  /** What lies on the glass of the scanner. */
  glass: Leaf[];
  /** The picture of the first sheet in the feeder. */
  feeder: Page | null;
}
/** Where a sheet can be put to be copied, scanned or faxed. */
export type Scanned = 'glass' | 'feeder';

export type View = 'whole' | 'panel';
const quarter = Math.PI / 2;

export class PrinterRig {
  view: View = 'whole';
  /** The papers in the visitor's hands. */
  readonly held: Bundle;
  /** The pens beside them. */
  readonly writer: Writer;
  /** Only a pen moved, over a sheet that is read meanwhile. */
  writes = false;
  /** Those in the bin, on the table and on the glass. */
  readonly loose: LooseSheets<'bin' | 'pile' | 'glass'>;
  private pens = new Map(PEN_NAMES.map((name) => [name as string, penOnTable(name)]));
  private root: Object3D;
  private joints = new Map<JointName, Joint>();
  private spots: { spot: Spot; target: Mesh; frame: Mesh }[] = [];
  private pages: Pages;
  private paper = new MeshStandardMaterial({ color: '#f6f4ee', roughness: 0.92 });
  private feeder: Paper;
  private plain: Record<string, Paper>;
  private cord: Mesh;
  private leads: Object3D[];
  private flags: PrinterState['flags'] = {};
  private newest: string | null | undefined;
  private yaw = { now: 0, goal: 0 };
  private pitch = 0.36;
  private rest: number;

  /** `guest`: it came beside a machine, on a small table with a sign and no leads to the wall. */
  constructor(readonly scene: Object3D, private redraw: () => void, ink: Ink, private guest = false) {
    this.root = scene.getObjectByName('machine') ?? scene;
    this.rest = scene.rotation.y;
    this.pages = new Pages(redraw);
    this.held = new Bundle(this.pages);
    this.writer = new Writer(this.held, this.pages, ink, redraw);
    this.loose = new LooseSheets(this.root, this.pages, {
      bin: { lying: IN_BIN, most: MOST_IN_BIN, untidy: 0.35, printed: 2 }, pile: { lying: ON_TABLE, most: MOST_ON_TABLE, untidy: 1, printed: 2 },
      glass: { lying: ON_GLASS, most: 1, untidy: 0.2, printed: 1, down: true, spin: quarter },
    }, (at, i, high) => outOfPrinter(at, i, high, Boolean(this.flags.lidOpen)), SLOT_Z, carried);
    this.root.add(...this.pens.values());
    scene.updateMatrixWorld(true);
    for (const [name, { node, travel, speed }] of Object.entries(JOINTS)) {
      const found = this.root.getObjectByName(node);
      if (found) this.joints.set(name as JointName, new Joint(found, travel, speed));
    }
    for (const spot of SPOTS) this.spots.push(this.stake(spot));
    this.feeder = this.sheet(IN_FEEDER);
    this.plain = {
      tray2Paper: this.sheet(IN_TRAY_2), doorTray1: this.sheet(IN_TRAY_1),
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

  private sheet({ at: [x, y, z], dip, size, on }: Placed): Paper {
    const paper = new Mesh(sheetShape(...size), this.paper.clone());
    paper.rotation.set(dip - quarter, 0, 0);
    paper.position.set(x, y, z);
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

  show({ flags, bin, taken, glass, feeder }: PrinterState) {
    this.flags = flags;
    const aim = (name: JointName, open: boolean) => { const joint = this.joints.get(name); if (joint) joint.goal = Number(open); };
    aim('inner', Boolean(flags.doorOpen));
    aim('rear', Boolean(flags.rearOpen));
    aim('tray2', Boolean(flags.tray2Out));
    aim('lid', Boolean(flags.lidOpen));
    const top = bin[0]?.key ?? null;
    // A sheet that comes while one watches slides out; those there already just lie there.
    const comes = this.newest !== undefined && top !== this.newest && !this.held.open;
    this.newest = top;
    this.loose.lay({ bin, pile: taken, glass }, comes ? top : null);
    this.feeder.visible = feeder !== null || Boolean(flags.feederDocDown || flags.feederDocUp);
    this.pages.print(this.feeder, feeder);
    for (const [flag, paper] of Object.entries(this.plain)) paper.visible = flag !== 'doorTray1' && Boolean(flags[flag]);
    this.redraw();
  }

  /** Takes papers in hand to read or choose from, in the order they lie here; those that lay
   *  here are gone from there. Gives the one on top. `pens`: there are pens beside them to write with. */
  pickUp(papers: Leaf[], pens = false): Leaf {
    const leaves = this.loose.asTaken(papers);
    this.writer.show(pens);
    for (const pen of this.pens.values()) pen.visible = !pens;
    this.held.show(leaves, this.loose.places());
    this.loose.hide(leaves.map(({ key }) => key));
    this.redraw();
    return leaves[0];
  }

  /** Lets go of them, and they fall back on their pile, the one that was read last on top. */
  putDown() {
    if (this.held.leaf) this.loose.raise(this.held.leaf.key);
    this.writer.show(false);
    for (const pen of this.pens.values()) pen.visible = true;
    this.loose.comeBack(this.held.places());
    this.held.show([]);
    this.redraw();
  }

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
    if (this.held.open) this.putDown();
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
    this.writes = this.writer.update(dt);
    moved = this.loose.update(dt) || moved;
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
      eye.near = NEAREST;
      fillPicture(PANEL_VIEW.points.map(world), ahead, aspect, eye);
      return;
    }
    const { flags } = this;
    const reach = new Box3(new Vector3(-215, 0, -236), new Vector3(215, flags.lidOpen ? 735 : 415, 416)); // the pens too
    if (this.guest) reach.max.set(370, reach.max.y, 525); // its sign too
    if (flags.tray2Out) reach.max.z = Math.max(reach.max.z, 455);
    if (flags.doorOpen) reach.max.z = Math.max(reach.max.z, 420);
    if (flags.doorTray1) reach.max.z = 540;
    if (this.loose.shapesOf('pile').length) reach.max.z = Math.max(reach.max.z, 552);
    const corners = [reach.min, reach.max].flatMap(({ x }) => [reach.min, reach.max].flatMap(({ y }) => (
      [reach.min, reach.max].map(({ z }) => world([x, y, z])))));
    // The printer turns, the eye stays in front of where it stood.
    const front = new Vector3(0, 0, 1).transformDirection(this.scene.parent?.matrixWorld ?? matrixWorld);
    const ahead = front.multiplyScalar(-Math.cos(this.pitch)).setY(-Math.sin(this.pitch));
    fillPicture(corners, ahead, aspect, eye);
    // Seen from above, a lamp hangs before the printer; from the front, the rim of the table is there.
    const spare = 0.45 - 0.3 * Math.min(1, Math.max(0, (this.pitch - 0.4) / 0.4));
    eye.near = Math.max(NEAREST, Math.min(...corners.map((corner) => corner.sub(eye.position).dot(ahead))) - spare);
  };

  hold(camera: PerspectiveCamera) {
    if (this.held.open && camera.near > NEAREST) {
      camera.near = NEAREST; // the sheet in hand is that near
      camera.updateProjectionMatrix();
    }
    this.held.hold(camera);
  }

  /** What of the printer a ray hits first: a spot, the pile of sheets on the table, or null beside it all. */
  hit(ray: Raycaster): Spot | 'pile' | null {
    const there = new Map<Object3D, Spot | 'pile'>();
    for (const { spot, target } of this.spots) if (!spot.when || this.flags[spot.when]) there.set(target, spot);
    const [found] = ray.intersectObjects([...there.keys()], false);
    const [fed] = this.feeder.visible ? ray.intersectObject(this.feeder, false) : [];
    // The box round the lid, which has to be easy to find, is higher than the sheet that lies on it for all to see.
    const before = found && there.get(found.object);
    if (fed && (!found || fed.distance < found.distance || (before !== 'pile' && before?.name === 'lid'))) return FEEDER;
    const sheet = this.loose.hit(ray);
    if (sheet && sheet.distance < (found?.distance ?? Infinity) + 0.02) return sheet.pile === 'pile' ? 'pile' : sheet.pile === 'glass' ? GLASS : BIN;
    return found ? there.get(found.object)! : null;
  }

  /** Where the sheet in the hand goes if it is let go of here: on the glass while the lid is up, or into
   *  the feeder on the lid while that is shut. */
  scannerUnder({ origin, direction }: Ray): Spot | null {
    const { lidOpen } = this.flags;
    const [found] = new Raycaster(origin, direction).intersectObjects(this.spots.map(({ target }) => target), false);
    const spot = this.spots.find(({ target }) => target === found?.object)?.spot;
    if (!spot || !['glass', 'feeder', 'lid'].includes(spot.name)) return null;
    return lidOpen ? GLASS : FEEDER;
  }

  /** What lies there with a light of its own. */
  get things(): Object3D[] { return [...this.loose.sheets, ...this.pens.values()]; }

  /** What to draw a line round for a spot. */
  shapeOf(aimed: Spot | 'pile'): Object3D[] {
    if (aimed !== 'pile' && this.pens.has(aimed.name)) return [this.pens.get(aimed.name)!];
    if (aimed === 'pile') return this.loose.shapesOf('pile');
    if (aimed === BIN && this.loose.shapesOf('bin').length) return this.loose.shapesOf('bin');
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
    this.writer.dispose();
    for (const pen of this.pens.values()) disposePen(pen);
    this.held.dispose();
    this.loose.dispose();
  }
}
