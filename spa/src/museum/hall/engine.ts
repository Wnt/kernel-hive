// The hall on the screen: draws, loads room by room, walks the visitor and says
// what happened. It knows nothing of React; MuseumView owns one of these.
import {
  AgXToneMapping, BackSide, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry, Raycaster, Scene,
  SphereGeometry, Vector2, Vector3, WebGLRenderer, type Intersection, type Object3D, type Texture,
} from 'three';
import { ExactModels, disposeTree } from './exact';
import { Bench } from './bench';
import { BareTable } from './bare';
import { printBoard, standBoard, type StandingBoard } from './board';
import { TextureShelf } from './files';
import { Glass } from './glass';
import { Ground, placed } from './ground';
import { KeyBeds } from './keybed';
import type { KitPart } from './kit';
import { LEAN, roomsToLeave, TIGHT } from './lean';
import { Loupe } from './loupe';
import { Manuals } from './manuals';
import { Outline } from './outline';
import { drawBoard, drawCard, fontsReady, type Label } from './paper';
import { buildPlace, gainOf, lightOf, printCard, type HallMachine, type Place, type TourPart, type Unit } from './place';
import { Darkroom } from './picture';
import { Printers } from './printers';
import { Seat, screensOf } from './seat';
import { shapesOf } from './shapes';
import { Spent } from './spent';
import { inOrder, type Stop, type Thing, type Tour } from './tour';
import { warm } from './warm';
import { Visitor } from './visitor';

const CRIMSON = '#94131a';
/** Metres from which a visitor can open a thing. */
const REACH = { machine: 3.4, card: 3.4, manual: 3.4, apart: 3.4, away: 3.4, board: 6 };
/** Metres from a door at which one waits for its room. */
const DOORSTEP = 4;
/** Metres from a door at which its room is fetched. */
const COMES = LEAN ? 9 : 13;
/** Rooms a phone holds besides the entrance hall. */
const ROOMS = TIGHT ? 1 : 2;
interface Events {
  /** Something in view changed that the page shows in words. */
  onMove: (state: { part: number; arrived: boolean; waiting: boolean }) => void;
  /** What the visitor is looking at or pointing to, or null. */
  onThing: (thing: Thing | null) => void;
  onError: (error: unknown) => void;
  /** The graphics card was taken away and given back empty: all has to be made anew. */
  onLost: () => void;
  /** The visitor walked away from the printer that had come beside a machine. */
  onPrinterLeft?: () => void;
}

export class Hall {
  readonly visitor: Visitor;
  readonly places: (Place | null)[];
  private renderer: WebGLRenderer;
  private camera = new PerspectiveCamera(60, 1, 0.05, 250);
  private scene = new Scene();
  private sky = new Mesh(new SphereGeometry(200, 24, 12), new MeshBasicMaterial({ side: BackSide }));
  private shelf = new TextureShelf();
  private exact: ExactModels;
  /** A machine being taken apart. */
  readonly bench: Bench;
  /** A machine being used. */
  readonly seat: Seat;
  /** The keys of its own that go down as they are pressed. */
  readonly keys = new KeyBeds(() => this.redraw());
  private wasAway = false;
  private ground: Ground;
  private coming: (Promise<void> | null)[];
  private veils: (Mesh | null)[];
  private ray = new Raycaster();
  private resizing: ResizeObserver;
  private resized = false;
  private dirty = true;
  private before = performance.now();
  private said = '';
  private closed = false;
  /** Where the mouse is on the page while it is not captured. */
  pointer: [number, number] | null = null;
  private thing: Thing | null = null;
  private lookedAt = 0;
  private spent = new Spent();
  /** How far the picture's middle is moved, as shares of its width and height. */
  private shift = [0, 0];
  private loupe = new Loupe();
  /** Called after each picture, for what the page draws over it. */
  onDrawn: (() => void) | null = null;
  private outline = new Outline();
  private darkroom: Darkroom;
  private boards: StandingBoard[] = [];
  private printedPart = -1;
  private glass: Glass;
  /** The office printer's moving parts, and the one that comes beside a machine that prints. */
  readonly printers: Printers;
  /** The paper guides on the desks, and the one being read. */
  readonly manuals: Manuals;

  /** Where the visitor was last sent. */
  private goal: Stop | null = null;

  constructor(
    private canvas: HTMLCanvasElement,
    readonly tour: Tour,
    private labels: ReadonlyMap<string, Label>,
    private events: Events,
  ) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = AgXToneMapping;
    this.renderer.localClippingEnabled = true;
    this.darkroom = new Darkroom(this.renderer, (draw) => this.exact.plainly(draw));
    this.scene.add(this.sky);
    const warmed = (root: Object3D) => {
      this.keys.prepare(root);
      return warm(root, this.scene, this.renderer, this.camera, this.darkroom.develops, () => this.closed);
    };
    this.exact = new ExactModels(this.renderer, this.scene, this.shelf, () => this.redraw(), warmed);
    this.bench = new Bench(this.exact, (place, machines) => BareTable.load(this.renderer, place, machines),
      (from, way, far) => this.clearance(from, way, far), () => this.redraw());
    this.seat = new Seat((machine) => {
      const quad = this.glass.quadOf(machine);
      const model = machine.body ?? this.exact.model(machine);
      const bed = model && this.keys.use(model);
      return model && {
        model, screens: quad ? [quad] : screensOf(model), pose: this.printers.poseOf(machine), keys: bed ? () => bed.corners() : undefined,
      };
    }, () => this.redraw());
    this.glass = new Glass(this.exact, this.seat, this.camera, canvas, (at) => { this.castFrom(at); return this.ray; }, () => this.redraw());
    this.ground = new Ground(tour.parts);
    this.visitor = new Visitor(this.ground);
    this.printers = new Printers(this.exact, this.ground, this.visitor, () => this.redraw(), () => events.onPrinterLeft?.());
    this.manuals = new Manuals(this.scene, this.exact, () => this.redraw());
    this.places = tour.parts.map(() => null);
    this.coming = tour.parts.map(() => null);
    this.veils = tour.parts.map((part) => this.veil(part));
    // A new size empties the canvas, so it is given only right before the next picture.
    this.resizing = new ResizeObserver(() => { this.resized = true; });
    this.resizing.observe(canvas.parentElement!);
    canvas.addEventListener('webglcontextrestored', events.onLost);
    this.resize();
  }

  /** A soft glow closes a tunnel until its room has arrived. */
  private veil(part: TourPart) {
    if (!part.walk.door) return null;
    const veil = new Mesh(new PlaneGeometry(3.4, 3.4), new MeshBasicMaterial({ color: '#efe6d6', side: 2 }));
    const [x, z] = placed(part.place)(part.walk.door);
    veil.position.set(x, 1.6, z);
    veil.rotation.y = part.place.rotY;
    this.scene.add(veil);
    return veil;
  }

  async open(stop: Stop) {
    await this.fetchPart(0);
    if (stop.part) await this.fetchPart(stop.part);
    if (this.closed) return;
    this.scene.updateMatrixWorld(true);
    const place = this.places[stop.part];
    if (place) this.exact.light(place);
    this.visitor.stand(stop.at, stop.view);
    this.renderer.setAnimationLoop((now) => this.frame(now));
    // On a phone a room comes when one heads for it; elsewhere all come in time.
    if (LEAN) return;
    // Nobody waits for them: the hall is open as soon as the visitor stands in it.
    void this.fetchRest();
  }

  private async fetchRest() {
    for (let i = 1; i < this.places.length && !this.closed; i += 1) {
      await this.fetchPart(i).catch(() => {});
    }
  }

  private fetchPart(index: number) {
    this.coming[index] ??= buildPlace(this.tour.parts[index], this.shelf).then(async (place) => {
      for (const machine of place.machines) machine.holder.visible = this.labels.has(machine.id);
      // The room opens with its machines in it, not with their shadows only.
      if (!this.closed) await this.exact.add(place);
      await warm(place.group, this.scene, this.renderer, this.camera, this.darkroom.develops, () => this.closed);
      if (this.closed) { disposeTree(place.group); return; }
      this.scene.add(place.group);
      this.places[index] = place;
      this.manuals.furnish(place, index, this.tour.parts[index]);
      this.exact.surround(place);
      this.darkroom.open(place, !index);
      const veil = this.veils[index];
      if (veil) this.scene.remove(veil);
      if (!index) this.standBoards(place);
      this.redraw();
    }).catch((error: unknown) => {
      this.coming[index] = null;
      throw error;
    });
    return this.coming[index]!;
  }

  /** Gives a room's memory back; its door glows again until it is fetched anew. */
  private leave(index: number) {
    const place = this.places[index];
    if (!place) return;
    this.places[index] = null;
    this.coming[index] = null;
    this.glass.forget(place.machines);
    this.printers.forget(place);
    this.manuals.forget(place);
    this.exact.removePlace(place);
    this.scene.remove(place.group);
    disposeTree(place.group);
    this.shelf.drop(lightOf(this.tour.parts[index]));
    const veil = this.veils[index];
    if (veil) this.scene.add(veil);
  }

  /** Which rooms a phone need not hold. */
  private spare(part: number): Set<number> {
    if (!LEAN || this.away) return new Set();
    const [x, z] = this.visitor.at;
    return new Set(roomsToLeave(this.veils.map((veil, i) => ({
      part: i,
      far: veil ? Math.hypot(veil.position.x - x, veil.position.z - z) : 0,
      needed: i === part || i === this.goal?.part,
    })), ROOMS));
  }

  private standBoards(hall: Place) {
    this.boards = this.tour.boards.map((board) => standBoard(board, gainOf(hall.spec)));
    this.scene.add(...this.boards.map(({ group }) => group));
    void fontsReady().then(() => {
      if (this.closed) return;
      for (const board of this.boards) {
        const { label, color } = this.tour.parts[board.part];
        const labels = inOrder(this.tour.parts[board.part], (id) => this.labels.get(id)?.year).map((id) => this.labels.get(id)!);
        printBoard(board, drawBoard(label, color ?? CRIMSON, labels));
      }
      this.redraw();
    });
  }

  /** Prints the cards of the part one is in, one at a time, and lets go of the last part's. */
  private async printCards(part: number, place: Place) {
    const { color } = this.tour.parts[part];
    await fontsReady();
    const [x, z] = this.visitor.at;
    const far = ({ holder: { matrixWorld: { elements } } }: HallMachine) => Math.hypot(elements[12] - x, elements[14] - z);
    for (const { id, card, open = [] } of [...place.machines].sort((a, b) => far(a) - far(b))) {
      const label = this.labels.get(id);
      if (!card || !label) continue;
      if (this.closed || this.printedPart !== part) return;
      printCard(card, drawCard(label, color ?? CRIMSON, open.map(({ name }) => name)));
      this.redraw();
      await new Promise((resolve) => { setTimeout(resolve, 50); });
    }
  }

  private printManuals(part: number) {
    const [x, z] = this.visitor.at;
    return this.manuals.print(part, this.tour.parts[part].color ?? CRIMSON,
      ({ holder: { matrixWorld: { elements } } }) => Math.hypot(elements[12] - x, elements[14] - z),
      () => !this.closed && this.printedPart === part);
  }

  redraw() { this.dirty = true; }

  /** The visitor is not walking: the eye is at a machine or on its way back, or on a paper in hand. */
  get away() { return this.bench.active || this.seat.active || this.manuals.open; }

  go(stop: Stop) {
    this.goal = stop;
    this.unzoom();
    const room = this.fetchPart(stop.part);
    // A walk waits at the door for its room; a jump would land in the dark.
    if (this.places[stop.part] || !this.visitor.jumps(stop.at)) this.head(stop);
    else void room.then(() => { if (this.goal === stop && !this.closed) this.head(stop); }, () => {});
    room.catch(this.events.onError);
  }

  private head(stop: Stop) {
    if (!this.visitor.walk(stop.at, stop.view)) this.visitor.stand(stop.at, stop.view);
    this.redraw();
  }

  /** The way a captured mouse turns the head: as far for a small movement as in any game. */
  aim(dx: number, dy: number, scale = 0.0022) {
    const zoom = this.visitor.fov / 68 / this.loupe.zoom;
    this.visitor.look(-dx * scale * zoom, -dy * scale * zoom);
    this.redraw();
  }

  /** The visitor's own keys or thumb. */
  push(at: Visitor['push']) {
    if (at.ahead || at.right) this.goal = null;
    this.visitor.push = at;
    this.redraw();
  }

  walkTo(spot: [number, number]) {
    this.goal = null;
    if (this.visitor.walk(spot)) this.redraw();
  }

  /** The visitor stays right here, whatever they were on the way to. */
  private halt() {
    this.goal = null;
    this.visitor.trip = null;
    this.visitor.push = { ahead: 0, right: 0, run: false };
    this.unzoom();
  }

  /** Enlarges the picture `by` times, as two fingers do that moved from one point
   *  of the page to another. A walker looks straight ahead; at a machine one gets
   *  closer to what is between the fingers. */
  zoom(by: number, from: [number, number], to = from) {
    this.loupe.enlarge(by, this.seat.active || this.manuals.open ? { box: this.canvas.getBoundingClientRect(), from, to } : null);
    this.raise();
  }

  get enlarged() { return this.loupe.zoom > 1.02; }

  unzoom() {
    this.loupe.away();
    this.redraw();
  }

  private machine(part: number, station: string): HallMachine | null {
    return this.places[part]?.machines.find(({ id }) => id === station) ?? null;
  }

  /** Shows a station's running picture on its machine; null takes it away. */
  show(part: number, station: string, picture: Texture | null) { this.glass.show(this.machine(part, station), picture); }

  /** Whether a machine stands there with a screen of its own to use it by, and `keyed` with keys to press too. */
  usable(part: number, station: string, keyed: boolean) {
    const machine = this.machine(part, station);
    if (!machine || !this.glass.usable(machine)) return false;
    const model = this.exact.model(machine);
    return !keyed || (model !== null && this.keys.has(model));
  }

  /** What a station's screen shows now, on a canvas for its stream to go on from. */
  still(part: number, station: string) { return this.glass.still(this.machine(part, station)); }

  /** Brings the eye to a machine, with this canvas on its glass; false when it cannot be used here. */
  sit(part: number, station: string, canvas: HTMLCanvasElement): boolean {
    const machine = this.machine(part, station);
    if (!machine) return false;
    this.glass.lay(machine, canvas);
    this.printers.use(this.printer(part) === machine ? machine : null);
    this.halt();
    return this.seat.sit(machine);
  }

  /** Gets up from it again. */
  rise() {
    this.unzoom();
    this.printers.use(null);
    this.seat.rise();
  }

  /** Whether a point of the page is on the keyboard of the machine in use. */
  onKeyboard(at: [number, number]) { return this.seat.overKeys(at, this.camera, this.canvas.getBoundingClientRect()); }

  /** The ray through a point of the page. */
  rayAt(at: [number, number]) {
    this.castFrom(at);
    return this.ray.ray;
  }

  /** The canvas on the glass has a new frame. */
  repaint() { this.glass.repaint(); }

  /** Where on the picture of the machine in use a point of the page is, as shares
   *  from its top left. Off the glass null, or with `nearest` the nearest edge. */
  screenAt(at: [number, number], nearest = false) { return this.glass.at(at, nearest); }
  /** The other way round: where on the page such a point of the picture is. */
  pageOf(at: [number, number]) { return this.glass.pageOf(at); }

  /** What of the printer in use is under a point of the page. */
  printerAt(at: [number, number]) {
    this.castFrom(at);
    return this.printers.hit(this.ray);
  }

  /** Which of the sheets held before the eyes is under a point of the page. */
  sheetAt(at: [number, number]) {
    this.castFrom(at);
    return this.printers.rig?.held.hit(this.ray) ?? null;
  }

  /** Takes up the paper guide of a machine; false when there is none to be had. */
  takeManual(part: number, station: string) {
    this.halt();
    return this.manuals.take(this.machine(part, station), this.tour.parts[part].color ?? CRIMSON);
  }

  /** Which sheet of the guide in hand is under a point of the page. */
  manualAt(at: [number, number]) {
    this.castFrom(at);
    return this.manuals.hit(this.ray);
  }

  putManual() {
    this.unzoom();
    this.manuals.putDown();
  }

  /** Brings a printer beside a machine that prints. */
  bringPrinter(part: number, station: string, name: string) {
    const [place, machine] = [this.places[part], this.machine(part, station)];
    const standing = this.printer(part);
    // In the printer's own room nobody needs another.
    if (!place || !machine || (standing && !standing.sign)) return Promise.resolve(false);
    return this.printers.bring(place, part, machine, name, this.tour.parts[part].color ?? CRIMSON);
  }

  printer(part: number) { return this.machine(part, 'hpm477'); }

  /** `say` hears which part is chosen. */
  takeApart(part: number, station: string, unit: Unit, say: (part: KitPart | null) => void) {
    const [place, machine] = [this.places[part], this.machine(part, station)];
    if (!place || !machine) return Promise.reject(new Error(`${station} is not there to open`));
    this.halt();
    this.spent.press({ kind: 'apart', part, station, unit }, this.pointer);
    return this.bench.open(machine, place, unit, say);
  }

  pickPart(at: [number, number]) {
    this.castFrom(at);
    return this.bench.pick(this.ray);
  }

  /** Where on the page the chosen part was touched. */
  partAt(): [number, number] | null {
    const at = this.bench.mark?.project(this.camera);
    const { clientWidth: w, clientHeight: h } = this.canvas;
    return at ? [((at.x + 1) / 2) * w, ((1 - at.y) / 2) * h] : null;
  }

  /** The ray through a point of the page, or through the middle of the picture. */
  private castFrom(at: [number, number] | null) {
    const box = this.canvas.getBoundingClientRect();
    this.ray.setFromCamera(at ? new Vector2(
      ((at[0] - box.left) / box.width) * 2 - 1, 1 - ((at[1] - box.top) / box.height) * 2,
    ) : new Vector2(), this.camera);
  }

  /** How far one gets from a point before a wall or a ceiling. */
  private clearance(from: Vector3, way: Vector3, far: number) {
    // What the machine itself stands on or in is not in the way.
    const ray = new Raycaster(from, way, 0.5, far);
    const walls = this.places.flatMap((place) => (place?.group.visible ? place.walls : []));
    return ray.intersectObjects(walls, false)[0]?.distance ?? far;
  }

  /** What is there to open under a point of the page, or in the middle of the picture. */
  thingAt(at: [number, number] | null): Thing | null {
    this.castFrom(at);
    const here = this.ground.part(...this.visitor.at);
    const targets = new Map<Object3D, Thing>();
    this.places.forEach((place, part) => {
      if (!place?.group.visible || part !== here) return;
      for (const { holder, target, card, sign, guide, id } of place.machines) {
        if (!holder.visible) continue;
        targets.set(target, { kind: 'machine', part, station: id });
        if (sign) targets.set(sign, { kind: 'away', part, station: id });
        if (guide) targets.set(guide.target, { kind: 'manual', part, station: id });
        if (!card) continue;
        targets.set(card.target, { kind: 'card', part, station: id });
        for (const { target: button, unit } of card.buttons) targets.set(button, { kind: 'apart', part, station: id, unit });
      }
    });
    for (const { group, target, part } of this.boards) if (group.visible) targets.set(target, { kind: 'board', part });
    const hits = this.ray.intersectObjects([...targets.keys()], false)
      .map(({ object, distance }) => ({ thing: targets.get(object)!, distance }))
      .filter(({ thing, distance }) => distance < REACH[thing.kind]);
    if (!hits.length) return null;
    // A machine's box is roomy, to be easy to hit. With something else behind it,
    // such as its card or a board, only the machine itself is in the way.
    const found = hits.length < 2 ? hits[0]
      : hits.find(({ thing }, i) => thing.kind !== 'machine'
        || this.touches(thing, hits.slice(i).find((other) => other.thing.kind !== 'machine')?.distance)) ?? hits[0];
    // The box round a card stands before the buttons printed on it.
    const button = found.thing.kind === 'card' && hits.find(({ thing }) => thing.kind === 'apart');
    return (button || found).thing;
  }

  private touches({ part, station }: { part: number; station: string }, before = Infinity) {
    const machine = this.machine(part, station);
    const shape = machine && (machine.body ?? this.exact.shape(machine));
    return Boolean(shape) && this.ray.intersectObject(shape!, true)[0]?.distance < before;
  }

  /** The spot on the floor under a point of the page. */
  floorAt(at: [number, number]): [number, number] | null {
    this.castFrom(at);
    const walls = this.places.flatMap((place) => (place?.group.visible ? place.walls : []));
    const wall = this.ray.intersectObjects(walls, false)[0] as Intersection | undefined;
    return wall && wall.point.y < 0.3 && this.ground.near(wall.point.x, wall.point.z, 0.6) >= 0
      ? [wall.point.x, wall.point.z] : null;
  }

  /** What a click, a key or a tap anywhere opens now. */
  aimed() { return this.spent.left(this.thingAt(this.pointer), this.pointer); }

  private look(now: number) {
    this.lookedAt = now;
    if (this.away) return;
    const thing = this.aimed();
    if (JSON.stringify(thing) === JSON.stringify(this.thing)) return;
    this.thing = thing;
    this.outline.set(this.shapesOf(thing));
    this.events.onThing(thing);
    this.redraw();
  }

  private shapesOf(thing: Thing | null) {
    return shapesOf(thing, thing && thing.kind !== 'board' ? this.machine(thing.part, thing.station) : null, this.boards);
  }

  private resize() {
    const { clientWidth: w, clientHeight: h } = this.canvas.parentElement!;
    this.resized = false;
    if (!w || !h) return;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.raise();
  }

  private raise() {
    const { clientWidth: w, clientHeight: h } = this.canvas;
    this.loupe.frame(this.camera, w, h, this.shift);
    this.redraw();
  }

  /** Whether a step to x, z comes too near a room that is still loading: from a few
   *  metres away the doorway is in the picture, closer only its bare glow. */
  private shut(x: number, z: number) {
    const { at: [fromX, fromZ], yaw, trip } = this.visitor;
    const heading = trip && this.ground.part(...trip.points[trip.points.length - 1]);
    return this.veils.some((veil, i) => {
      if (!veil || this.places[i]) return false;
      const [dx, dz] = [veil.position.x - x, veil.position.z - z];
      const far = Math.hypot(dx, dz);
      if (far > DOORSTEP || far >= Math.hypot(veil.position.x - fromX, veil.position.z - fromZ)) return false;
      // Others only pass by.
      return trip ? heading === i : -Math.sin(yaw) * dx - Math.cos(yaw) * dz > far / 2;
    });
  }

  private frame(now: number) {
    const dt = Math.min(0.1, (now - this.before) / 1000);
    this.before = now;
    if (this.resized) this.resize();
    const { visitor, ground, places } = this;
    const loaded = (x: number, z: number) => {
      const part = ground.part(x, z);
      return (part < 0 || places[part] !== null) && !this.shut(x, z);
    };
    const walking = visitor.update(dt, loaded);
    const benching = this.bench.update(dt);
    const pressing = this.keys.update(dt);
    const turning = this.printers.update(dt, this.seat.active);
    const leafing = this.manuals.update(dt);
    const moving = this.seat.update(dt) || leafing || benching || pressing || turning || walking;
    const part = Math.max(0, ground.part(...visitor.at));
    const state = { part, arrived: !visitor.moving, waiting: visitor.moving && !walking };
    const words = JSON.stringify(state);
    if (words !== this.said) { this.said = words; this.events.onMove(state); }
    const { clientWidth: wide, clientHeight: high } = this.canvas;
    const shift = [0, this.seat.active ? (this.seat.covered - this.seat.over) / 2 / high : 0];
    if (shift.some((goal, i) => goal !== this.shift[i])) {
      this.shift = this.shift.map((from, i) => {
        const to = from + (shift[i] - from) * Math.min(1, dt * 6);
        return Math.abs(to - shift[i]) < 1e-4 ? shift[i] : to;
      });
      this.raise();
    }
    if (this.loupe.update(dt)) this.raise();
    if (now - this.lookedAt > 60) this.look(now);
    if (part !== this.printedPart && places[part]) {
      places[this.printedPart]?.machines.forEach(({ card }) => {
        if (!card) return;
        (card.face.uniforms.map.value as Texture).dispose();
        printCard(card, null);
      });
      this.printedPart = part;
      void this.printCards(part, places[part]!);
      void this.printManuals(part);
    }
    if (!moving && !this.dirty) return;
    this.dirty = moving;
    visitor.place(this.camera);
    this.bench.place(this.camera);
    this.seat.place(this.camera, wide, high);
    this.camera.updateMatrixWorld();
    this.printers.rig?.hold(this.camera);
    this.manuals.hold(this.camera);
    this.sky.position.copy(this.camera.position);
    // From inside a room only that room and the aula can be seen.
    places.forEach((place, i) => { if (place) place.group.visible = part === 0 || i === 0 || i === part; });
    const spec = places[0]?.spec;
    if (spec) this.sky.material.color.setRGB(...spec.sky).multiplyScalar(gainOf(spec));
    // Whoever walks towards a door on their own finds the room open too.
    const spare = this.spare(part);
    for (const i of spare) this.leave(i);
    this.veils.forEach((veil, i) => {
      if (!veil || this.coming[i] || spare.has(i)) return;
      const { x, z } = veil.position;
      if (Math.hypot(x - visitor.at[0], z - visitor.at[1]) < COMES) this.fetchPart(i).catch(this.events.onError);
    });
    this.exact.update(this.camera.position);
    for (const { group } of this.boards) group.visible = part === 0;
    this.renderer.setClearColor(0x000000, 1);
    if (this.darkroom.draw(this.scene, this.camera, { part, still: this.seat.active, dt, moving })) this.redraw();
    if (this.bench.active) this.outline.set(this.bench.chosen);
    else if (this.seat.active) this.outline.set(this.printers.outlined);
    else if (this.manuals.open) this.outline.set([]);
    else if (this.wasAway) this.outline.set(this.shapesOf(this.thing));
    this.wasAway = this.away;
    this.outline.draw(this.renderer, this.scene, this.camera);
    this.onDrawn?.();
  }

  dispose() {
    this.closed = true;
    this.renderer.setAnimationLoop(null);
    this.resizing.disconnect();
    this.canvas.removeEventListener('webglcontextrestored', this.events.onLost);
    this.manuals.dispose(this.places);
    for (const helper of [this.printers, this.exact, this.outline, this.darkroom]) helper.dispose();
    disposeTree(this.scene);
    this.shelf.dispose();
    this.renderer.dispose();
  }
}
