// The hall on the screen: draws, loads room by room, walks the visitor and says
// what happened. It knows nothing of React; MuseumView owns one of these.
import {
  AgXToneMapping, BackSide, Mesh, MeshBasicMaterial, PerspectiveCamera, Raycaster, Scene,
  SphereGeometry, Vector2, Vector3, WebGLRenderer, type Intersection, type Object3D, type Texture,
} from 'three';
import { ExactModels, disposeTree } from './exact';
import { Bench } from './bench';
import { BOARD_ROOM } from './board';
import { BareTable, leaveOut } from './bare';
import { faced } from './closest';
import { partOf } from './component';
import { TextureShelf } from './files';
import { Glass } from './glass';
import { Ground } from './ground';
import { KeyBeds } from './keybed';
import type { KitPart } from './kit';
import { restAhead, wallsAhead } from './first';
import { LEAN, PLAIN, roomsToLeave, TIGHT } from './lean';
import { hurries, RoomsAhead } from './nextRoom';
import { Loupe } from './loupe';
import { Manuals } from './manuals';
import { Outline } from './outline';
import type { Label } from './paper';
import { buildPlace, gainOf, lightOf, type Place, type Unit } from './place';
import { Darkroom } from './picture';
import { Printers } from './printers';
import { Seat, watchedOn } from './seat';
import { shapesOf } from './shapes';
import type { Leaf } from './sheet';
import { showShell } from './shell';
import { viewWithSign } from './signInView';
import { CRIMSON, Signs } from './signs';
import { Spent } from './spent';
import type { Stop, Thing, Tour } from './tour';
import { Touch } from './touch';
import { thingUnder } from './under';
import { shut, veilOf, type Veil } from './veil';
import { rush } from './turns';
import { wallFar } from './wallFar';
import { warm } from './warm';
import { Visitor } from './visitor';
import { written } from '../pocket';

/** Rooms a phone holds besides the entrance hall. */
const ROOMS = TIGHT ? 1 : 2;
/** Pixels of the page that a finger needs to hit a lever and not the one beside it. */
const FINGER_PX = 32;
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
  /** The lamps and drives of the machines. */
  readonly touch: Touch;
  private wasAway = false;
  readonly ground: Ground;
  private coming: (Promise<void> | null)[];
  private veils: (Veil | null)[];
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
  private signs: Signs;
  private glass: Glass;
  /** The office printer's moving parts, and the one that comes beside a machine that prints. */
  readonly printers: Printers;
  /** The paper guides on the desks, and the one being read. */
  readonly manuals: Manuals;

  private rooms: RoomsAhead = new RoomsAhead({
    walls: (i, signal) => wallsAhead(this.tour.parts[i], signal, (share) => { this.veils[i]?.show(this.coming[i] ? share : null); this.redraw(); }),
    rest: (i, signal) => restAhead(this.tour.parts[i], signal), wanted: (i) => { this.veils[i]?.show(0); this.redraw(); },
    build: (i) => (this.spare(this.signs.part).has(i) ? Promise.resolve() : this.fetchPart(i)), failed: (error) => this.events.onError(error),
  });
  /** Where the visitor was last sent. */
  private goal: Stop | null = null;

  constructor(
    private canvas: HTMLCanvasElement,
    readonly tour: Tour,
    private labels: ReadonlyMap<string, Label>,
    private events: Events,
  ) {
    this.renderer = new WebGLRenderer({ canvas, antialias: PLAIN, // else edges are smooth before (film.ts)
       powerPreference: 'high-performance' });
    this.renderer.toneMapping = AgXToneMapping;
    this.renderer.localClippingEnabled = true;
    this.renderer.debug.checkShaderErrors = import.meta.env.DEV; // to ask waits for each shader
    this.darkroom = new Darkroom(this.renderer, (draw) => this.exact.plainly(draw));
    this.scene.add(this.sky);
    const warmed = (root: Object3D, signal?: AbortSignal, waited = false) => {
      this.keys.prepare(root);
      return warm(root, this.scene, this.renderer, this.camera, this.darkroom.develops, () => this.closed || signal?.aborted === true, false, waited);
    };
    this.exact = new ExactModels(this.renderer, this.scene, this.shelf, () => this.redraw(), warmed);
    this.bench = new Bench(this.exact, (place, machines) => BareTable.load(this.renderer, place, machines),
      (from, way, far) => this.clearance(from, way, far), () => this.redraw());
    this.seat = new Seat((machine) => {
      const quad = this.glass.quadOf(machine);
      const model = machine.body ?? this.exact.model(machine);
      const bed = model && this.keys.use(model, this.seat.settled ? machine.id : null);
      return model && {
        model, ...watchedOn(machine.id, model, quad, this.exact.seatedAt(machine)), pose: this.printers.poseOf(machine), keys: bed ? (close) => bed.corners(close) : undefined,
      };
    }, () => this.redraw(), () => this.unzoom());
    this.glass = new Glass(this.exact, this.seat, this.camera, canvas, (at) => { this.castFrom(at); return this.ray; }, () => this.redraw());
    this.touch = new Touch(this.exact, (part, station) => this.machine(part, station), (at) => this.rayAt(at), () => this.redraw());
    // One walks round a board as round a table.
    this.ground = new Ground(tour.parts, tour.floors, tour.boards.map(({ at }) => [...at, BOARD_ROOM]));
    this.visitor = new Visitor(this.ground);
    this.printers = new Printers(this.exact, this.ground, this.visitor, () => this.redraw(), () => events.onPrinterLeft?.());
    this.manuals = new Manuals(this.scene, this.exact, () => this.redraw());
    this.signs = new Signs(tour, labels, this.manuals, () => this.closed, () => this.redraw());
    this.places = tour.parts.map(() => null);
    this.coming = tour.parts.map(() => null);
    this.veils = tour.parts.map((part) => veilOf(part, this.scene));
    // A new size empties the canvas, so it is given only right before the next picture.
    this.resizing = new ResizeObserver(() => { this.resized = true; });
    this.resizing.observe(canvas.parentElement!);
    canvas.addEventListener('webglcontextrestored', events.onLost);
    this.resize();
  }

  async open(stop: Stop) {
    await this.fetchPart(0);
    if (stop.part) await this.fetchPart(stop.part);
    if (this.closed) return;
    this.scene.updateMatrixWorld(true);
    const place = this.places[stop.part];
    if (place) this.exact.light(place);
    this.visitor.stand(stop.at, this.viewAt(stop));
    this.visitor.place(this.camera);
    this.camera.updateMatrixWorld();
    this.darkroom.prime(this.scene, this.camera);
    this.renderer.setAnimationLoop((now) => this.frame(now));
  }

  private fetchPart(index: number): Promise<void> {
    this.coming[index] ??= (index ? this.rooms.walls(index) : Promise.resolve()).then(() => buildPlace(this.tour.parts[index], this.shelf)).then(async (place) => {
      await leaveOut(this.renderer, place, (machine) => !this.labels.has(machine.id), () => this.closed);
      const ready = () => warm(place.group, this.scene, this.renderer, this.camera, this.darkroom.develops, () => this.closed, !this.places[0]);
      const veil = this.veils[index];
      veil?.show(null);
      const early = !this.closed && veil ? showShell(place, veil, this.scene, ready, () => this.redraw()) : null;
      if (!this.closed) await this.exact.add(place).catch((error: unknown) => { early?.undo(); throw error; });
      await early?.shown;
      if (!this.closed) await this.manuals.furnish(place, index, this.tour.parts[index], !this.places[0]);
      await ready();
      if (!this.closed) this.scene.add(place.group);
      await this.exact.surround(place, !this.places[0]);
      if (this.closed) { disposeTree(place.group); return; }
      early?.furnished();
      this.places[index] = place;
      this.darkroom.open(place, !index);
      if (veil) this.scene.remove(veil);
      if (!index) this.signs.stand(place, this.scene);
      this.redraw();
    }).catch((error: unknown) => {
      this.coming[index] = null;
      throw error;
    });
    return this.coming[index]!;
  }

  /** Whoever walks towards a door on their own finds its room open too. */
  private seek(now: number) {
    this.rooms.look(now, this.visitor, this.veils, this.coming, this.coming.some((coming, i) => coming && !this.places[i]), this.goal?.part);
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

  redraw() { this.dirty = true; }

  /** The visitor is not walking: the eye is at a machine or on its way back, or on a paper in hand. */
  get away() { return this.bench.active || this.seat.active || this.manuals.open; }

  go(stop: Stop) {
    this.goal = stop;
    this.unzoom();
    const room = this.fetchPart(stop.part);
    // A walk waits at the door for its room; a jump would land in the dark.
    const waits = !this.places[stop.part] && this.visitor.jumps(stop.at);
    if (!waits) this.head(stop);
    void room.then(() => {
      if (this.goal !== stop || this.closed) return;
      if (waits) this.head(stop);
      else if (this.visitor.trip?.to.yaw !== undefined) this.visitor.trip.to.yaw = this.viewAt(stop).yaw;
    }, () => {});
    room.catch(this.events.onError);
  }

  private head(stop: Stop) {
    if (!this.visitor.walk(stop.at, this.viewAt(stop))) this.visitor.stand(stop.at, this.viewAt(stop));
    this.redraw();
  }

  private viewAt(stop: Stop) { return viewWithSign(stop, this.places, this.camera.aspect); }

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

  /** Where on the page the screen of the machine in use is. */
  screenBox() { return this.seat.screenBox(this.camera, this.canvas.getBoundingClientRect()); }

  get zoomed() { return this.loupe.zoom; }
  get enlarged() { return this.zoomed > 1.02; }

  unzoom(to = 1) {
    this.loupe.away(to);
    this.redraw();
  }

  private machine(part: number, station: string) { return this.places[part]?.machines.find(({ id }) => id === station) ?? null; }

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

  /** Whether it is on the panel that one looks at instead of a screen. */
  onPanel(at: [number, number]) { return this.seat.overPanel(at, this.camera, this.canvas.getBoundingClientRect()); }

  /** Brings a lever of that panel closer if it is too small for a finger; says whether it was. */
  nearer(part: number, station: string, id: string, at: [number, number]) {
    if (!this.onPanel(at)) return false;
    const wide = this.touch.width(part, station, id, this.camera) * this.canvas.clientHeight;
    if (wide >= FINGER_PX) return false;
    const { zoom } = this.loupe;
    this.zoom((FINGER_PX * 1.2) / wide, at, this.middleOfPage());
    return this.loupe.zoom > zoom;
  }

  private middleOfPage(): [number, number] {
    const { left, top, width, height } = this.canvas.getBoundingClientRect();
    return [left + width / 2, top + height / 2];
  }

  /** The ray through a point of the page. */
  rayAt(at: [number, number] | null) {
    this.castFrom(at);
    return this.ray.ray;
  }

  /** Lays a video on the glass of the machine in use, in place of its canvas. */
  play(video: HTMLVideoElement) { this.glass.play(video); }
  /** The canvas or video on the glass has a new frame. */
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

  /** Which of the sheets held before the eyes, the printer's or a guide's, is under a point of the page. */
  sheetAt(at: [number, number]) {
    this.castFrom(at);
    return (this.manuals.open ? this.manuals.held : this.printers.rig?.held)?.hit(this.ray) ?? null;
  }

  /** Takes up the paper guide of a machine, or what its own printer `printed`; false when there is none to be had. */
  takeManual(part: number, station: string, printed = false) {
    this.halt();
    const machine = this.machine(part, station);
    return printed ? Promise.resolve(this.manuals.paperwork.take(machine)) : this.manuals.take(machine, this.tour.parts[part].color ?? CRIMSON);
  }

  /** The guide on a machine's desk, and the share of the picture that one beside the machine in use takes. */
  guide(part: number, station: string) { return this.machine(part, station)?.guide ?? null; }
  beside(share: number) { this.seat.beside = this.manuals.held.aside = share; this.redraw(); }

  /** What the machine's own printer printed, to be taken along. */
  torn(part: number, station: string) { return this.manuals.paperwork.torn(this.machine(part, station)); }

  /** Holds up papers a visitor carries. */
  read(leaves: Leaf[]) {
    this.halt();
    this.manuals.lend(leaves.map(written));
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
    return this.printers.bring(place, part, machine, name, this.tour.parts[part].color ?? CRIMSON,
      this.tour.stops.filter((stop) => stop.part === part));
  }

  printer(part: number) { return this.machine(part, 'hpm477'); }

  /** `say` hears which part is chosen. */
  takeApart(part: number, station: string, unit: Unit, say: (part: KitPart | null) => void) {
    const [place, machine] = [this.places[part], this.machine(part, station)];
    if (!place || !machine) return Promise.reject(new Error(`${station} is not there to open`));
    this.halt();
    this.touch.shut(machine);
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
    return wallFar(this.places.flatMap((place) => (place?.group.visible ? place.walls : [])), from, way, 0.5, far);
  }

  /** What is there to open under a point of the page, or in the middle of the picture. */
  thingAt(at: [number, number] | null): Thing | null {
    this.castFrom(at);
    const part = this.ground.part(...this.visitor.at);
    const place = this.places[part] ?? null;
    const thing = this.touch.under(this.ray.ray, part, place, thingUnder(this.ray, part, place, this.signs.boards,
      (station) => { const machine = this.machine(part, station); return machine && (machine.body ?? this.exact.shape(machine)); }));
    const machine = thing?.kind === 'machine' ? this.machine(part, thing.station) : null;
    return machine ? partOf(thing!, this.ray, machine, this.exact.model(machine)) : thing;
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
    if (thing?.kind === 'part') return this.touch.shape(thing.part, thing.station, thing.id);
    const machine = thing && thing.kind !== 'board' ? this.machine(thing.part, thing.station) : null;
    return shapesOf(thing, machine, this.signs.boards, machine && this.exact.model(machine));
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

  private frame(now: number) {
    // Behind a machine's own page the canvas has no size: its shape would be NaN.
    const { canvas: { clientWidth: wide, clientHeight: high }, visitor, ground, places } = this;
    if (!wide || !high) return;
    const dt = Math.min(0.1, (now - this.before) / 1000);
    this.before = now;
    if (this.resized) this.resize();
    const loaded = (x: number, z: number) => {
      const part = ground.part(x, z);
      return (part < 0 || places[part] !== null) && !shut([x, z], visitor, ground, this.veils, places);
    };
    const walking = visitor.update(dt, loaded);
    const benching = this.bench.update(dt);
    // Keys that go down are no motion of the hall, whose screen is read just then.
    if (this.keys.update(dt)) this.redraw();
    const turning = this.printers.update(dt, this.seat.active);
    const { writes } = this.printers;
    if (writes) this.redraw();
    const opening = this.touch.update(dt);
    const leafing = this.manuals.update(dt);
    const moving = this.seat.update(dt) || opening || leafing || benching || turning || walking;
    const part = Math.max(0, ground.part(...visitor.at));
    const state = { part, arrived: !visitor.moving, waiting: visitor.moving && !walking };
    const words = JSON.stringify(state);
    if (words !== this.said) { this.said = words; this.events.onMove(state); }
    const shift = this.seat.active ? [this.seat.beside / 2, (this.seat.covered - this.seat.over) / 2 / high] : [0, 0];
    if (shift.some((goal, i) => goal !== this.shift[i])) {
      this.shift = this.shift.map((from, i) => {
        const to = from + (shift[i] - from) * Math.min(1, dt * 6);
        return Math.abs(to - shift[i]) < 1e-4 ? shift[i] : to;
      });
      this.raise();
    }
    if (this.loupe.update(dt)) this.raise();
    if (now - this.lookedAt > 60) { this.look(now); this.seek(now); }
    this.signs.print(part, places, visitor.at);
    const idle = !moving && !this.dirty;
    this.exact.lightNext(this.camera.position, idle);
    if (idle) { rush(true); return; }
    this.dirty = moving;
    visitor.place(this.camera);
    this.bench.place(this.camera);
    this.seat.place(this.camera, wide, high);
    this.camera.updateMatrixWorld();
    this.printers.rig?.hold(this.camera);
    this.manuals.hold(this.camera, this.shift);
    this.sky.position.copy(this.camera.position);
    // From inside a room only that room and the aula can be seen.
    places.forEach((place, i) => { if (place) place.group.visible = part === 0 || i === 0 || i === part; });
    const spec = places[0]?.spec;
    if (spec) this.sky.material.color.setRGB(...spec.sky).multiplyScalar(gainOf(spec));
    for (const i of this.spare(part)) this.leave(i);
    const first = faced(visitor.moving, this.goal, this.thing);
    this.exact.update(this.camera.position, rush(hurries(this.coming, places, this.veils, visitor.at, this.goal?.part)),
      first && this.machine(first.part, first.station), visitor.moving && this.goal !== null);
    for (const { group } of this.signs.boards) group.visible = part === 0;
    this.renderer.setClearColor(0x000000, 1);
    if (this.darkroom.draw(this.scene, this.camera, { part, still: this.seat.active, dt, moving, slight: writes })) this.redraw();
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
    this.rooms.dispose();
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
