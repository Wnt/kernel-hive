// The paper guides that lie beside machines with nothing but a prompt, or with a
// desktop unlike today's: a few sheets on the desk, to pick up and leaf through.
// They are the printer's paper (loose.ts, bundle.ts). Where each lies was
// worked out by blender/halls/manual-spots.mjs.
import {
  BoxGeometry, CanvasTexture, Group, Mesh, MeshBasicMaterial, PlaneGeometry,
  type MeshStandardMaterial, type PerspectiveCamera, type Scene,
} from 'three';
import spots from '../manualSpots.json';
import { solid } from './board';
import { Bundle } from './bundle';
import type { ExactModels } from './exact';
import { patiently } from './files';
import { FURNITURE } from './guest';
import { TIGHT } from './lean';
import { LooseSheets } from './loose';
import { drawManual, forLine, wordsOf, type Manual } from './manualPage';
import { Pages } from './pages';
import { fontsReady } from './paper';
import { Paperwork } from './paperwork';
import { gainOf, type HallMachine, type Place, type TourPart } from './place';
import { tableLight } from './tableLight';
import type { Leaf, Whereabouts } from './sheet';
import { inLine } from './turns';

type Spot = { at: number[]; stand?: boolean };
const SPOTS = spots as Record<string, Spot>;
/** Where each guide's words are: files of the bundle, for strangers to read as well. */
const FILES = import.meta.glob<string>('../manuals/*.json', { eager: true, query: '?url&no-inline', import: 'default' });
const A5: [number, number] = [148, 210];
/** Sheets of a guide that are there to see, and how wide its pages are drawn: in the hand and on the desk. */
const MOST = TIGHT ? 2 : 3;
const [NEAR, FAR] = TIGHT ? [850, 300] : [1240, 480];

interface Pile { machine: HallMachine; part: number; root: Group; loose: LooseSheets<'desk'>; pages: Pages; light: ReturnType<typeof tableLight> }

const read = new Map<string, Promise<Manual>>();
function fetchManual(station: string): Promise<Manual> {
  const coming = read.get(station) ?? patiently(async () => {
    const response = await fetch(FILES[`../manuals/${station}.json`]);
    if (!response.ok) throw new Error(`${station}'s guide: ${response.status}`);
    return response.json() as Promise<Manual>;
  });
  read.set(station, coming);
  coming.catch(() => read.delete(station));
  return coming;
}

/** The leg and the small shelf under a guide whose machine has no desk to lay it on. */
function stand(high: number, light: number) {
  const whole = new Group();
  const add = (size: [number, number, number], y: number) => {
    const part = solid(size, 0.005, '#c98a55', light);
    part.position.y = y;
    whole.add(part);
  };
  add([0.2, 0.012, 0.26], -0.006);
  add([0.03, high - 0.024, 0.03], -high / 2);
  add([0.24, 0.012, 0.24], 0.006 - high);
  return whole;
}

/** The dark along the edges of the sheets, without which white paper is lost on a white table. */
function edgeShade() {
  const canvas = document.createElement('canvas');
  const [wide, high, rim] = [148, 210, 30];
  Object.assign(canvas, { width: wide + 2 * rim, height: high + 2 * rim });
  const pen = canvas.getContext('2d')!;
  pen.shadowColor = 'rgba(30, 18, 10, 0.75)';
  pen.shadowBlur = 14;
  pen.shadowOffsetY = 3;
  pen.fillStyle = 'rgba(30, 18, 10, 0.75)';
  pen.fillRect(rim, rim, wide, high);
  const made = new Mesh(new PlaneGeometry(canvas.width / 1000, canvas.height / 1000), new MeshBasicMaterial({
    map: new CanvasTexture(canvas), transparent: true, depthWrite: false, toneMapped: false,
  }));
  made.rotation.x = -Math.PI / 2;
  return made;
}

export class Manuals {
  /** The guide in the visitor's hands. */
  readonly held: Bundle;
  /** What the machines' own printers printed, which one reads in the same way. */
  readonly paperwork: Paperwork;
  private inHand: Pages;
  private piles = new Map<HallMachine, Pile>();
  private taken: Pile | null = null;
  /** The machines whose guides lie put away. */
  private away: ReadonlySet<string> = new Set();
  /** Whether the visitor's machines have a telephone line; the pages about it are left out where not. */
  line = true;
  /** Counts what was asked for, as a guide may come after its visitor has gone on. */
  private asked = 0;
  private shade = edgeShade();

  constructor(private scene: Scene, private exact: ExactModels, private redraw: () => void) {
    this.inHand = new Pages(redraw);
    this.held = new Bundle(this.inHand);
    scene.add(this.held.group);
    this.paperwork = new Paperwork(exact, (...papers) => this.lend(...papers), redraw);
  }

  get open() { return this.held.open; }
  get stations() { return Object.keys(FILES).map((path) => path.replace(/^.*\/|\.json$/g, '')); }

  /** Lays the guides of a room on its desks, one after another; until somebody comes in they are blank. */
  async furnish(place: Place, part: number, { file }: Pick<TourPart, 'file'>, atOnce = false) {
    this.paperwork.furnish(place);
    for (const machine of place.machines) {
      const spot = SPOTS[`${file}/${machine.key}`];
      if (!spot || machine.absent) continue;
      if (atOnce) this.furnishOne(place, part, machine, spot);
      else await inLine(() => this.furnishOne(place, part, machine, spot));
    }
  }

  private furnishOne(place: Place, part: number, machine: HallMachine, spot: Spot) {
    const { at: [x, y, z, turn] } = spot;
    const root = new Group();
    root.name = FURNITURE;
    root.position.set(x, y, z);
    root.rotation.y = turn;
    const target = new Mesh(new BoxGeometry(0.19, 0.05, 0.25));
    target.visible = false;
    const papers = new Group();
    papers.scale.setScalar(0.001);
    root.add(target, papers);
    if (spot.stand) root.add(stand(y, gainOf(place.spec)));
    else {
      const under = this.shade.clone();
      under.position.y = 0.0007;
      root.add(under);
    }
    machine.holder.add(root);
    machine.holder.updateMatrixWorld(true);
    const pages = new Pages(this.redraw, true);
    const loose = new LooseSheets(papers, pages, {
      desk: { lying: { at: [0, 1.2, 0], dip: 0, size: A5 }, most: MOST, untidy: 0.5, printed: 1, bound: true },
    }, (point, i, high) => { point[i + 1] = Math.max(point[i + 1], high); });
    const pile = { machine, part, root, loose, pages, light: tableLight(place, root) };
    this.piles.set(machine, pile);
    this.offer(pile);
    this.lay(pile, [0, 1].map((i) => this.leafOf(machine, i)));
  }

  /** Puts away the guides of some machines, for a visitor whom they would tell of what does not work. */
  putAway(ids: Iterable<string>) {
    this.away = new Set(ids);
    for (const pile of this.piles.values()) {
      this.offer(pile);
      if (!pile.machine.guide) { if (this.taken === pile) this.putDown(); } else if (!pile.light) this.exact.relight(pile.machine);
    }
    this.redraw();
  }

  /** Lets a guide be seen and taken, unless it is put away. */
  private offer({ machine, root, loose, light }: Pile) {
    const target = root.children[0] as Mesh;
    root.visible = !this.away.has(machine.id);
    if (root.visible) machine.guide = { root, target, shapes: () => loose.shapesOf('desk'), own: light === null };
    else delete machine.guide;
  }

  private leafOf({ id }: HallMachine, i: number, words = '', page?: () => HTMLCanvasElement): Leaf {
    return { key: `${id}/${i}`, pages: page ? [page] : [], words };
  }

  private lay({ machine, loose, light }: Pile, leaves: Leaf[]) {
    loose.lay({ desk: leaves });
    if (light) {
      for (const sheet of loose.shapesOf('desk')) {
        sheet.traverse((side) => {
          if (side instanceof Mesh) Object.assign(side.material as MeshStandardMaterial, { lightMap: light, lightMapIntensity: Math.PI, needsUpdate: true });
        });
      }
    } else this.exact.relight(machine);
    this.redraw();
  }

  /** Prints the covers of the room one is in, nearest first, and lets go of the others'. */
  async print(part: number, color: string, far: (machine: HallMachine) => number, still: () => boolean) {
    for (const pile of this.piles.values()) {
      if (pile.part === part) continue;
      this.lay(pile, [0, 1].map((i) => this.leafOf(pile.machine, i)));
      pile.pages.dispose();
    }
    await fontsReady();
    for (const pile of [...this.piles.values()].filter((one) => one.part === part).sort((a, b) => far(a.machine) - far(b.machine))) {
      const whole = await fetchManual(pile.machine.id).catch((error: unknown) => { console.warn('[museum]', error); return null; });
      if (!still()) return;
      if (!whole || this.piles.get(pile.machine) !== pile) continue;
      const manual = forLine(whole, this.line);
      this.lay(pile, manual.pages.map((_, i) => this.leafOf(pile.machine, i, '', () => drawManual(manual, i, color, FAR))));
      await new Promise((resolve) => { setTimeout(resolve, 50); });
    }
  }

  /** Takes a machine's guide in hand; false when there is none to be had, or it was put down before it came. */
  async take(machine: HallMachine | null, color: string): Promise<boolean> {
    this.asked += 1;
    const { asked } = this;
    const pile = machine && this.piles.get(machine);
    if (!pile || !pile.root.visible) return false;
    const [whole] = await Promise.all([fetchManual(machine.id), fontsReady()]);
    if (asked !== this.asked || this.piles.get(machine) !== pile) return false;
    const manual = forLine(whole, this.line);
    const leaves = manual.pages.map((page, i) => (
      this.leafOf(machine, i, wordsOf(manual, page), () => drawManual(manual, i, color, NEAR))));
    this.taken = pile;
    this.held.show(leaves, pile.loose.places());
    pile.loose.hide(leaves.map(({ key }) => key));
    this.redraw();
    return true;
  }

  /** Holds up papers that are no guide, such as the CRAY's printouts, from where they lie or a pocket, open at one of them. */
  lend(leaves: Leaf[], from: ReadonlyMap<string, Whereabouts> = new Map(), at = 0) {
    this.putDown();
    this.held.show(leaves, from);
    this.held.step(at);
    this.redraw();
  }

  /** Lets go of it, and it falls back on its desk. */
  putDown() {
    this.asked += 1;
    if (!this.open) return;
    // With the first page on top again.
    this.held.step(-this.held.at);
    this.taken?.loose.comeBack(this.held.places());
    this.taken = null;
    this.held.show([]);
    this.inHand.dispose();
    this.redraw();
  }

  update(dt: number): boolean {
    let moved = this.held.update(dt);
    moved = this.paperwork.update(dt) || moved;
    for (const { loose } of this.piles.values()) moved = loose.update(dt) || moved;
    return moved;
  }

  hold(camera: PerspectiveCamera, shift: number[]) { this.held.hold(camera, shift); }

  /** The guides of a room that is left. */
  forget(place: Place) {
    this.paperwork.forget(place);
    for (const machine of place.machines) {
      const pile = this.piles.get(machine);
      if (!pile) continue;
      if (this.taken === pile) this.putDown();
      this.piles.delete(machine);
      delete machine.guide;
      pile.loose.dispose();
      pile.pages.dispose();
      pile.light?.dispose();
      for (const part of [...pile.root.children]) if (part instanceof Mesh && part.material === this.shade.material) part.removeFromParent();
    }
  }

  dispose(places: Iterable<Place | null>) {
    for (const place of places) if (place) this.forget(place);
    this.paperwork.dispose();
    this.held.dispose();
    this.inHand.dispose();
    this.scene.remove(this.held.group);
    this.shade.geometry.dispose();
    this.shade.material.map?.dispose();
    this.shade.material.dispose();
  }
}
