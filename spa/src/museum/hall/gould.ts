// The CRAY's Gould 5000 printer: what the machine prints comes out of its slot, and the visitor can
// take the last printout in hand like a paper guide (manuals.ts). There is one CRAY, so everybody
// sees the same paper.
import {
  Box3, BoxGeometry, CanvasTexture, Group, Matrix4, Mesh, SRGBColorSpace, Vector3, type Object3D,
} from 'three';
import type { ExactModels } from './exact';
import { FURNITURE } from './guest';
import { TIGHT } from './lean';
import type { Manuals } from './manuals';
import type { HallMachine, Place } from './place';
import { blocksOf, drawRoll, drawSheet, ROLL, wordsOf, type Block } from './printout';
import type { Leaf } from './sheet';

export const GOULD = 'gould5000';
/** The machine's name for the paper that lies out of it, 420 mm of it in the dots of its width. */
const PAPER = 'paper';
const OUT = Math.round(ROLL * (420 / 279.4));
/** 1,200 lines a minute, six to the inch. */
const SPEED = (1200 / 60 / 6) * 100;
const [NEAR, FAR] = TIGHT ? [1000, 420] : [1680, 700];
const MOST = 4096;
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** `at`: how much of the new paper is out, in dots. */
interface Roll { picture: CanvasTexture; long: number; at: number }

export class Gould {
  private machine: HallMachine | null = null;
  private roll: Roll | null = null;
  private leaves: Leaf[] = [];

  constructor(private exact: ExactModels, private manuals: Manuals, private redraw: () => void) {}

  private get sheet(): Object3D | null {
    return (this.machine && this.exact.model(this.machine)?.getObjectByName(PAPER)) ?? null;
  }

  /** The room it stands in has come. */
  furnish(place: Place) {
    const machine = place.machines.find(({ id }) => id === GOULD);
    if (!machine) return;
    this.machine = machine;
    this.offer();
  }

  /** What was printed last; `fresh` when it comes out of the printer now. */
  show(id: string, text: string, fresh: boolean) {
    const blocks = blocksOf(text);
    if (!blocks.length) return;
    this.leaves = blocks.map((block: Block, i) => ({
      key: `${id}/${i}`, pages: [() => drawSheet(block, NEAR)], words: wordsOf(block),
    }));
    const old = this.roll;
    const before = this.tail();
    // No picture may be longer than a graphics card takes.
    const long = OUT + blocks.reduce((sum, { high }) => sum + high + 50, 0);
    const picture = new CanvasTexture(drawRoll(blocks, Math.min(FAR, Math.floor((MOST * ROLL) / long)), OUT, before));
    picture.colorSpace = SRGBColorSpace;
    picture.flipY = false; // as all pictures here
    picture.anisotropy = 8;
    this.roll = { picture, long, at: fresh && !still() ? OUT : long };
    this.place();
    this.offer();
    old?.picture.dispose();
  }

  /** The paper that is out now, for the next printout to push along. */
  private tail(): HTMLCanvasElement | null {
    if (!this.roll) return null;
    const { picture: { image }, long, at } = this.roll;
    const from = image as HTMLCanvasElement;
    const dot = from.height / long;
    const cut = document.createElement('canvas');
    Object.assign(cut, { width: from.width, height: Math.round(OUT * dot) });
    cut.getContext('2d')!.drawImage(from, 0, (at - OUT) * dot, from.width, OUT * dot, 0, 0, cut.width, cut.height);
    return cut;
  }

  /** Moves the paper to where the printer is: its last lines are at the slot. */
  private place() {
    if (!this.roll) return;
    const { picture, long, at } = this.roll;
    picture.repeat.set(1, OUT / long);
    picture.offset.set(0, (at - OUT) / long);
  }

  /** Lays the picture on its paper, and lets the visitor aim at it. */
  private offer() {
    const { machine, roll } = this;
    if (!machine || !roll) return;
    this.exact.paper(machine, roll.picture);
    this.redraw();
    if (machine.guide || !this.sheet) return;
    const box = new Box3().setFromObject(this.sheet);
    const [size, middle] = [box.getSize(new Vector3()), box.getCenter(new Vector3())];
    const root = new Group();
    root.name = FURNITURE;
    const target = new Mesh(new BoxGeometry(size.x + 0.04, 0.1, size.z + 0.04));
    target.visible = false;
    // The box lies along the walls of the hall, however the machine is turned.
    machine.holder.updateWorldMatrix(true, false);
    root.add(target);
    root.matrixAutoUpdate = false;
    root.matrix.copy(machine.holder.matrixWorld).invert().multiply(new Matrix4().makeTranslation(middle));
    machine.holder.add(root);
    root.updateMatrixWorld(true);
    machine.guide = { root, target, shapes: () => (this.sheet ? [this.sheet] : []), own: false };
  }

  /** Takes the printout in hand; false when there is none. */
  take(): boolean {
    const { sheet, leaves } = this;
    if (!sheet || !leaves.length) return false;
    const { elements } = this.machine!.holder.matrixWorld;
    const at = new Matrix4().makeRotationY(Math.atan2(elements[8], elements[10]))
      .multiply(new Matrix4().makeRotationX(-Math.PI / 2)).setPosition(new Box3().setFromObject(sheet).getCenter(new Vector3()));
    this.manuals.lend(leaves, new Map([[leaves[0].key, { at, turned: false }]]));
    return true;
  }

  update(dt: number): boolean {
    const { roll } = this;
    if (!roll || roll.at >= roll.long) return false;
    roll.at = Math.min(roll.long, roll.at + SPEED * dt);
    this.place();
    return true;
  }

  forget(place: Place) {
    if (!this.machine || !place.machines.includes(this.machine)) return;
    delete this.machine.guide;
    this.machine = null;
  }

  dispose() {
    this.roll?.picture.dispose();
    this.roll = null;
  }
}
