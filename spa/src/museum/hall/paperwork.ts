// The paper of the machines' own printers (machinePrinters.ts): what a machine prints comes out where
// its printer stands, and the visitor can take the last printout in hand like a paper guide
// (manuals.ts). There is one of each machine, so everybody sees the same paper.
import {
  Box3, BoxGeometry, CanvasTexture, Group, Matrix4, Mesh, MeshStandardMaterial, SRGBColorSpace, Vector3,
  type BufferGeometry, type Material, type Object3D, type Texture,
} from 'three';
import { DESK, type ExactModels } from './exact';
import { joinedName } from './wholeModel';
import { drawForm, STEP } from './forms';
import { FURNITURE } from './guest';
import { TIGHT } from './lean';
import { MACHINE_PRINTERS, type ConsolePrinter, type DeskPrinter, type MachinePrinter, type RollPrinter } from './machinePrinters';
import type { HallMachine, Place } from './place';
import {
  asFarAsPrinted, blocksFrom, blocksOf, drawBlock, drawRoll, drawSheet, lengthOf, penFor, PITCH, sheetOf, wordsOf, type Block,
} from './printout';
import { sheetShape, type Leaf, type Whereabouts } from './sheet';
import { inSight } from './shown';
import { pocket, written } from '../pocket';

/** The machines' name for the paper that lies out of them. */
const PAPER = 'paper';
const [NEAR, FAR] = TIGHT ? [1000, 420] : [1680, 700];
const MOST = 4096;
const RUN_OUT = 4;
/** A console types so many lines a second, or faster when much is waiting, and is drawn anew so often. */
const [LINES_S, CATCH_UP_S, DRAW_S] = [6, 4, 0.2];
/** So long a sheet falls into its tray. */
const FALL_S = 0.5;
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const flat = (picture: CanvasTexture) => {
  picture.colorSpace = SRGBColorSpace;
  picture.flipY = false; // as all pictures here
  picture.anisotropy = 8;
  return picture;
};

/** A printout: text, or pages that are pictures, which are drawn once and then kept as the files they came as. */
export type Printout = string | { picture: ImageBitmap; file: Blob }[];
/** What one can take along of it. */
export interface Torn { id: string; station: string; leaves: Leaf[] }
type Lend = (leaves: Leaf[], from: ReadonlyMap<string, Whereabouts>, at?: number) => void;

/** How many lines at the end of a console's text were not in the one before, which may have ended
 *  in the middle of a line and has lost its oldest lines meanwhile. */
export function grownBy(old: string[], now: string[]): number {
  const whole = old.length - 1;
  for (let gone = 0; gone < whole; gone += 1) {
    if (now[0] === old[gone] && now.length >= whole - gone
      && old.slice(gone, whole).every((line, i) => line === now[i])) return now.length - (old.length - gone);
  }
  return now.length;
}

/** Seconds that a console takes for so many lines (`move` below). */
const typingTime = (lines: number) => {
  const many = LINES_S * CATCH_UP_S;
  return Math.min(lines, many) / LINES_S + CATCH_UP_S * Math.log(Math.max(1, lines / many));
};

/** One printer's paper. */
abstract class Paper<Printer extends MachinePrinter = MachinePrinter> {
  protected machine: HallMachine | null = null;
  protected leaves: Leaf[] = [];
  protected id = '';
  /** Seconds that the printer still works, for those who hear it (useMachinePrints.ts). */
  protected works = 0;

  constructor(readonly printer: Printer, protected exact: ExactModels, protected redraw: () => void) {}

  /** What to draw a line round, and to lay a hand on. */
  protected abstract get sheet(): Object3D | null;
  /** The picture on it, for exact.ts; null leaves the model its own. */
  protected abstract get picture(): Texture | ((own: Texture) => Texture) | null;
  abstract show(id: string, printed: Printout, fresh: boolean): void;
  /** True while paper moves for somebody to see. Lines that are typed on it are only drawn anew. */
  protected abstract move(dt: number): boolean;

  update(dt: number): boolean {
    this.works = Math.max(0, this.works - dt);
    return this.move(dt);
  }

  /** Where the printer stands that prints now; null when it is at rest. */
  get printing(): Vector3 | null {
    return this.works > 0 && this.sheet ? new Box3().setFromObject(this.sheet).getCenter(new Vector3()) : null;
  }

  protected get seen() { return this.sheet !== null && inSight(this.sheet); }
  /** The machine was started anew: what it printed is gone. */
  abstract clear(): void;

  /** The room it stands in has come. */
  furnish(place: Place) {
    const machine = place.machines.find(({ id }) => id === this.printer.machine);
    if (!machine) return;
    this.machine = machine;
    this.offer();
  }

  /** Lays the picture on its paper, and lets the visitor aim at it. */
  protected offer() {
    const { machine } = this;
    if (!machine) return;
    this.exact.paper(machine, this.picture);
    this.redraw();
    if (!this.leaves.length || this.away) { this.withdraw(); return; }
    if (machine.paper || !this.sheet) return;
    const box = new Box3().setFromObject(this.sheet);
    const [size, middle] = [box.getSize(new Vector3()), box.getCenter(new Vector3())];
    const root = new Group();
    root.name = FURNITURE;
    const target = new Mesh(new BoxGeometry(size.x + 0.04, Math.max(0.1, size.y + 0.02), size.z + 0.04));
    target.visible = false;
    // The box lies along the walls of the hall, however the machine is turned.
    machine.holder.updateWorldMatrix(true, false);
    root.add(target);
    root.matrixAutoUpdate = false;
    root.matrix.copy(machine.holder.matrixWorld).invert().multiply(new Matrix4().makeTranslation(middle));
    machine.holder.add(root);
    root.updateMatrixWorld(true);
    machine.paper = { root, target, shapes: () => (this.sheet ? [this.sheet] : []), own: this.printer.kind === 'desk' };
  }

  private withdraw() {
    const { machine } = this;
    if (!machine?.paper) return;
    machine.paper.root.removeFromParent();
    machine.paper.target.geometry.dispose();
    delete machine.paper;
  }

  on(machine: HallMachine | null) { return machine !== null && machine === this.machine; }

  /** The printout, for a visitor who takes it along. */
  get torn(): Torn | null { return this.leaves.length ? { id: `${this.printer.station}/${this.id}`, station: this.printer.station, leaves: this.leaves } : null; }

  /** The visitor carries it, and it is not here. */
  protected get away() { return false; }

  /** The visitor took something along, or put it back. */
  look() { if (this.leaves.length) this.offer(); }

  /** Takes the printout in hand; false when there is none. */
  take(machine: HallMachine, lend: Lend, last: boolean): boolean {
    const { sheet, leaves } = this;
    if (machine !== this.machine || !sheet || !leaves.length) return false;
    const { elements } = machine.holder.matrixWorld;
    const box = new Box3().setFromObject(sheet);
    const from = box.getCenter(new Vector3());
    if (last) from.y = box.max.y;
    const turn = 'turned' in this.printer ? Math.PI : 0;
    const at = new Matrix4().makeRotationY(Math.atan2(elements[8], elements[10]) + turn)
      .multiply(new Matrix4().makeRotationX(-Math.PI / 2)).setPosition(from);
    const on = last ? leaves.length - 1 : 0;
    lend(leaves.map(written), new Map([[leaves[on].key, { at, turned: false }]]), on);
    return true;
  }

  forget(place: Place) {
    if (!this.machine || !place.machines.includes(this.machine)) return;
    this.withdraw();
    this.machine = null;
  }

  protected leavesOf(id: string, blocks: Block[], files?: Blob[]): Leaf[] {
    const { form } = this.printer;
    this.id = id;
    return blocks.map((block, i) => ({
      key: `${id}/${i}`,
      pages: [async (wide = NEAR) => {
        if (!files) return drawSheet(block, form, wide);
        const picture = await createImageBitmap(files[i]);
        const sheet = drawSheet({ ...block, picture }, form, wide);
        picture.close();
        return sheet;
      }],
      words: wordsOf(block),
    }));
  }

  dispose() { this.clear(); }
}

/** `at`: how much of the new paper is out. */
interface Roll { picture: CanvasTexture; long: number; at: number }

/** Paper that runs out of a slot, or lies in a tray. */
class LoosePaper extends Paper<Exclude<MachinePrinter, ConsolePrinter | DeskPrinter>> {
  private roll: Roll | null = null;

  protected override get away() { return pocket.has(`${this.printer.station}/${this.id}`); }
  protected get sheet() { return (this.machine && this.exact.model(this.machine)?.getObjectByName(PAPER)) ?? null; }
  protected get picture() { return (!this.away && this.roll?.picture) || null; }

  show(id: string, printed: Printout, fresh: boolean) {
    const { printer } = this;
    const { form } = printer;
    const [pictures, files] = typeof printed === 'string' ? [] : [printed.map(({ picture }) => picture), printed.map(({ file }) => file)];
    const blocks = typeof printed === 'string' ? blocksOf(printed, form) : blocksFrom(pictures!, form);
    if (!blocks.length) return;
    const old = this.roll;
    if (this.away) this.roll = null;
    this.leaves = this.leavesOf(id, blocks, files);
    this.works = 0;
    this.roll = printer.kind === 'roll' ? this.runOut(blocks, printer, fresh && !still()) : this.lie(blocks[blocks.length - 1]);
    // Whoever wants no motion still hears it.
    if (fresh) this.works = printer.kind === 'roll' ? (this.roll.long - printer.out) / (printer.speed * 100) : FALL_S;
    pictures?.forEach((picture) => picture.close());
    this.place();
    this.offer();
    old?.picture.dispose();
  }

  private lie(block: Block): Roll {
    const { form } = this.printer;
    const long = block.picture ? block.high : sheetOf(form)[1];
    const pen = penFor(FAR, Math.round((FAR * long) / form.roll));
    pen.scale(FAR / form.roll, FAR / form.roll);
    drawForm(pen, form, 0, long);
    drawBlock(pen, block, form, (form.roll - form.line) / 2, block.picture ? 0 : STEP, 0.6);
    return { picture: flat(new CanvasTexture(pen.canvas)), long, at: long };
  }

  private runOut(all: Block[], { out, form, down, clear = STEP }: RollPrinter, runs: boolean): Roll {
    // Of many forms one sees those come out that stay in sight; the others would leave the picture too few dots.
    const blocks = !form.page ? all.map((block, i) => (i === all.length - 1 ? asFarAsPrinted(block, form, clear) : block))
      : down ? all.slice(0, RUN_OUT) : all.slice(-RUN_OUT);
    // No picture may be longer than a graphics card takes.
    const long = out + lengthOf(blocks, form);
    const wide = Math.min(FAR, Math.floor((MOST * form.roll) / long));
    const picture = flat(new CanvasTexture(drawRoll(blocks, form, wide, out, this.tail(out), down)));
    return { picture, long, at: runs ? out : long };
  }

  /** Where on the picture the paper begins that is out. */
  private top({ long, at }: Roll, { out, down }: RollPrinter) { return down ? long - at : at - out; }

  /** The paper that is out now, for the next printout to push along. */
  private tail(out: number): HTMLCanvasElement | null {
    if (!this.roll || this.printer.kind !== 'roll') return null;
    const { picture: { image }, long } = this.roll;
    const from = image as HTMLCanvasElement;
    const dot = from.height / long;
    const cut = penFor(from.width, Math.round(out * dot));
    cut.drawImage(from, 0, this.top(this.roll, this.printer) * dot, from.width, out * dot, 0, 0, cut.canvas.width, cut.canvas.height);
    return cut.canvas;
  }

  /** Moves the paper to where the printer is. */
  private place() {
    if (!this.roll || this.printer.kind !== 'roll') return;
    const { picture, long } = this.roll;
    picture.repeat.set(1, this.printer.out / long);
    picture.offset.set(0, this.top(this.roll, this.printer) / long);
  }

  protected move(dt: number): boolean {
    const { roll, printer } = this;
    if (!roll || printer.kind !== 'roll' || roll.at >= roll.long) return false;
    roll.at = Math.min(roll.long, roll.at + printer.speed * 100 * dt);
    this.place();
    return this.seen;
  }

  clear() {
    const { roll } = this;
    [this.roll, this.leaves, this.works] = [null, [], 0];
    this.offer();
    roll?.picture.dispose();
  }
}

/** The paper in a printing terminal. Where a model that stands with the machine has a picture of its own
 *  for it, the holes and the blank part stay as they are drawn there. */
class ConsolePaper extends Paper<ConsolePrinter> {
  private lines: string[] = [];
  /** How many of them are typed, and how long ago they were drawn. */
  private typed = 0;
  private drawn = 0;
  private waited = 0;
  /** Lines since the start, which move the form on. */
  private fed = 0;
  private made: { own: Texture | null; picture: CanvasTexture; pen: CanvasRenderingContext2D } | null = null;

  protected get sheet() {
    const { joined } = this.printer;
    return (this.machine && this.exact.model(this.machine)?.getObjectByName(joined ? joinedName(joined) : PAPER)) ?? null;
  }
  protected get picture() {
    if (!this.lines.length) return null;
    return this.printer.joined ? this.dress : this.blank();
  }

  /** A sheet that is this console's alone. */
  private blank(): Texture {
    if (!this.made) {
      const canvas = document.createElement('canvas');
      Object.assign(canvas, { width: FAR, height: Math.round((FAR * this.printer.high) / this.printer.form.roll) });
      this.made = { own: null, picture: flat(new CanvasTexture(canvas)), pen: canvas.getContext('2d')! };
      this.type();
    }
    return this.made.picture;
  }

  /** The model's picture with this console's lines on it. */
  private dress = (own: Texture): Texture => {
    if (this.made?.own !== own) {
      this.made?.picture.dispose();
      const from = own.image as ImageBitmap;
      const canvas = document.createElement('canvas');
      Object.assign(canvas, { width: from.width, height: from.height });
      const pen = canvas.getContext('2d')!;
      pen.drawImage(from, 0, 0);
      const picture = flat(new CanvasTexture(canvas));
      picture.channel = own.channel;
      [picture.wrapS, picture.wrapT] = [own.wrapS, own.wrapT];
      this.made = { own, picture, pen };
      this.type();
    }
    return this.made.picture;
  };

  private type() {
    if (!this.made) return;
    const { pen, picture } = this.made;
    const { area: [left, top, wide, high] = [0, 0, 1, 1], high: long, under, form } = this.printer;
    const [w, h] = [pen.canvas.width, pen.canvas.height];
    const on = Math.floor(this.typed);
    const foot = long - under;
    pen.save();
    pen.translate(left * w, top * h);
    pen.scale((wide * w) / form.roll, (high * h) / long);
    // The blank inches under the last line are drawn over and over further down the web: they stay.
    drawForm(pen, form, 0, foot, foot - ((this.fed + on) * PITCH));
    const most = Math.floor(foot / PITCH);
    const rows = this.lines.slice(Math.max(0, on - most), on)
      .flatMap((text, i, all) => (text.trim() ? [{ y: foot - (all.length - i) * PITCH, text: text.trimEnd().slice(0, form.columns) }] : []));
    // Two characters in, clear of the tractor; and as dark as seen from the visitor's place needs.
    drawBlock(pen, { rows, high: foot }, form, (form.roll - form.line) / 2 + (2 * form.line) / form.columns, 0, 1.6);
    pen.restore();
    picture.needsUpdate = true;
    this.drawn = on;
  }

  show(id: string, printed: Printout, fresh: boolean) {
    if (typeof printed !== 'string') return;
    const lines = printed.replace(/\f/g, '\n').split('\n');
    const grown = this.lines.length ? grownBy(this.lines, lines) : lines.length;
    const waiting = this.lines.length - this.typed;
    // The form is where it was, though the oldest lines are gone from the text.
    const was = this.fed + this.lines.length;
    this.lines = lines;
    this.fed = was + grown - lines.length;
    this.typed = fresh && !still() ? Math.max(0, lines.length - grown - waiting) : lines.length;
    if (fresh) this.works = typingTime(still() ? grown : lines.length - this.typed);
    this.leaves = this.leavesOf(id, blocksOf(printed, this.printer.form));
    this.type();
    this.offer();
  }

  protected move(dt: number): boolean {
    const left = this.lines.length - this.typed;
    if (left <= 0) return false;
    this.typed = Math.min(this.lines.length, this.typed + Math.max(LINES_S, left / CATCH_UP_S) * dt);
    this.waited += dt;
    if (Math.floor(this.typed) === this.drawn || (this.waited < DRAW_S && this.typed < this.lines.length)) return false;
    this.waited = 0;
    this.type();
    if (this.seen) this.redraw();
    return false;
  }

  clear() {
    [this.lines, this.leaves, this.typed, this.works] = [[], [], 0, 0];
    this.offer();
    this.made?.picture.dispose();
    this.made = null;
  }
}

/** Millimetres a listing of folded forms is thick, and the forms' hundredths of an inch in metres. */
const PILE = 9;
const INCH = 0.000254;

/** A listing that somebody brought and laid on the table: a pile of folded forms with the first on top. */
class DeskPaper extends Paper<DeskPrinter> {
  private pile: Group | null = null;
  private top: CanvasTexture | null = null;

  protected override get away() { return pocket.has(`${this.printer.station}/${this.id}`); }
  protected get sheet() { return this.pile; }
  protected get picture() { return this.top; }

  show(id: string, printed: Printout) {
    if (typeof printed !== 'string') return;
    const { printer: { form } } = this;
    const blocks = blocksOf(printed, form);
    if (!blocks.length) return;
    const old = this.top;
    this.leaves = this.leavesOf(id, blocks);
    const pen = penFor(FAR, Math.round((FAR * form.page!) / form.roll));
    pen.scale(FAR / form.roll, FAR / form.roll);
    drawForm(pen, form, 0, form.page!);
    drawBlock(pen, blocks[0], form, (form.roll - form.line) / 2, 0, 0.6);
    this.top = flat(new CanvasTexture(pen.canvas));
    this.offer();
    old?.dispose();
  }

  protected override offer() {
    const { machine, printer: { at, turn, form } } = this;
    if (machine && !this.pile && this.leaves.length && !this.away) {
      const [wide, deep, high] = [form.roll * INCH, form.page! * INCH, PILE / 1000];
      const under = new Mesh(new BoxGeometry(wide, high, deep), new MeshStandardMaterial({ color: '#5b5850', roughness: 1 }));
      const top = new Mesh(sheetShape(wide, deep), new MeshStandardMaterial({ roughness: 0.9 }));
      top.name = PAPER;
      top.rotation.x = -Math.PI / 2;
      top.position.y = high / 2 + 0.0003;
      this.pile = new Group().add(under, top);
      this.pile.position.set(at[0], DESK + at[1] + high / 2, at[2]);
      this.pile.rotation.y = turn;
      machine.holder.add(this.pile);
      this.pile.updateWorldMatrix(true, true);
    }
    super.offer();
    if (!this.pile || !machine) return;
    if (!machine.paper) { this.clearPile(); return; }
    const { root } = machine.paper;
    if (this.pile.parent !== root) root.attach(this.pile);
    this.exact.relight(machine);
  }

  private clearPile() {
    this.pile?.traverse((part) => {
      if (!(part instanceof Mesh)) return;
      (part.geometry as BufferGeometry).dispose();
      (part.material as Material).dispose();
    });
    this.pile?.removeFromParent();
    this.pile = null;
  }

  override forget(place: Place) {
    if (this.machine && place.machines.includes(this.machine)) this.clearPile();
    super.forget(place);
  }

  protected move() { return false; }

  clear() {
    const { top } = this;
    [this.top, this.leaves] = [null, []];
    this.offer();
    top?.dispose();
  }
}

export class Paperwork {
  private papers: Paper[];
  private ending: () => void;

  constructor(exact: ExactModels, private lend: Lend, redraw: () => void) {
    this.ending = pocket.subscribe(() => { for (const paper of this.papers) paper.look(); });
    this.papers = MACHINE_PRINTERS.map((printer) => (
      printer.kind === 'console' ? new ConsolePaper(printer, exact, redraw)
        : printer.kind === 'desk' ? new DeskPaper(printer, exact, redraw) : new LoosePaper(printer, exact, redraw)));
  }

  private of(station: string) { return this.papers.find(({ printer }) => printer.station === station); }

  furnish(place: Place) { for (const paper of this.papers) paper.furnish(place); }

  /** What a station printed last; `fresh` when it comes out of the printer now. */
  show(station: string, id: string, printed: Printout, fresh: boolean) { this.of(station)?.show(id, printed, fresh); }

  clear(station: string) { this.of(station)?.clear(); }

  /** Where a station's printer stands while it prints. */
  printing(station: string) { return this.of(station)?.printing ?? null; }

  take(machine: HallMachine | null): boolean {
    return machine !== null && this.papers.some((paper) => paper.take(machine, this.lend, paper.printer.kind === 'console'));
  }

  update(dt: number): boolean {
    let moved = false;
    for (const paper of this.papers) moved = paper.update(dt) || moved;
    return moved;
  }

  forget(place: Place) { for (const paper of this.papers) paper.forget(place); }

  torn(machine: HallMachine | null): Torn | null { return this.papers.find((paper) => paper.on(machine))?.torn ?? null; }

  dispose() {
    this.ending();
    for (const paper of this.papers) paper.dispose();
  }
}
