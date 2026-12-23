// The hall on the screen: draws, loads room by room, walks the visitor and says
// what happened. It knows nothing of React; MuseumView owns one of these.
import {
  AgXToneMapping, BackSide, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry, Raycaster, Scene,
  SphereGeometry, Vector2, WebGLRenderer, type Object3D, type Texture,
} from 'three';
import { ExactModels, disposeTree } from './exact';
import { Bench, type BenchState } from './bench';
import { BareTable } from './bare';
import { BOARD_ROOM, boardsOf, printBoard, standBoard, type Board, type StandingBoard } from './board';
import { fetchFile, posterOf, SMALL, TextureShelf } from './files';
import { Ground, placed } from './ground';
import { Outline } from './outline';
import { drawBoard, drawCard, fontsReady, type Label } from './paper';
import { buildPlace, gainOf, printCard, type HallMachine, type Place, type TourPart, type Unit } from './place';
import { liveQuad } from './liveQuad';
import { warm } from './warm';
import { aim, Visitor, type View } from './visitor';

export interface Stop {
  /** `<station>` at its place in a room, `aula:<station>` for a highlight, `aula`, `room:<n>`. */
  key: string;
  part: number;
  station: string | null;
  at: [number, number];
  view: View;
}
export interface Tour { parts: TourPart[]; stops: Stop[]; boards: Board[] }
/** What one can open: a machine, the card beside it, or the board at a room's entrance. */
export type Thing = { kind: 'machine' | 'card'; part: number; station: string } | { kind: 'board'; part: number };

const CRIMSON = '#94131a';
/** Metres from which a visitor on their own can open a thing. */
const REACH = { machine: 3.4, card: 3.4, board: 6 };
/** The words cover the foot of the picture, so its middle sits a little higher. */
const LIFT = 0.045;
const FOV = { machine: 44, room: 64 };

export async function loadTour(listed: ReadonlySet<string>): Promise<Tour> {
  const { parts } = await (await fetchFile('tour.json')).json() as { parts: TourPart[] };
  const stops = parts.flatMap((part, index) => {
    const move = placed(part.place);
    return part.walk.stops.flatMap((stop): Stop[] => {
      const machine = part.machines.find(({ key }) => key === stop.key);
      // A station that has left the lineup since the hall was baked is not shown.
      if (machine && !listed.has(machine.id)) return [];
      const at = move(stop.stand);
      const [x, z] = move([stop.look[0], stop.look[2]]);
      return [{
        key: machine ? `${index ? '' : 'aula:'}${machine.id}` : index ? `room:${index}` : 'aula',
        part: index,
        station: machine?.id ?? null,
        at,
        view: { ...aim(at, [x, stop.look[1], z]), fov: machine ? FOV.machine : FOV.room },
      }];
    });
  });
  const boards = boardsOf(parts);
  // One walks round a board as round a table.
  if (parts[0]) parts[0].walk.obstacles.push(...boards.map(({ at }): [number, number, number] => [...at, BOARD_ROOM]));
  return { parts, stops, boards };
}

interface Events {
  /** Something in view changed that the page shows in words. */
  onMove: (state: { part: number; arrived: boolean; waiting: boolean }) => void;
  /** What the visitor is looking at or pointing to, or null. */
  onThing: (thing: Thing | null) => void;
  onError: (error: unknown) => void;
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
  private benched = false;
  private ground: Ground;
  private coming: (Promise<void> | null)[];
  private veils: (Mesh | null)[];
  private ray = new Raycaster();
  private resizing: ResizeObserver;
  private dirty = true;
  private before = performance.now();
  private said = '';
  private closed = false;
  /** Walking on one's own instead of following the tour. */
  free = false;
  /** Where the mouse is on the page while it is not captured. */
  pointer: [number, number] | null = null;
  private thing: Thing | null = null;
  private lookedAt = 0;
  /** How far the picture's middle is moved, as shares of its width and height. */
  private shift = [0, LIFT];
  private outline = new Outline();
  private boards: StandingBoard[] = [];
  private printedPart = -1;
  private live: { machine: HallMachine; quad: Mesh | null } | null = null;

  constructor(
    private canvas: HTMLCanvasElement,
    readonly tour: Tour,
    private labels: ReadonlyMap<string, Label>,
    private events: Events,
  ) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = AgXToneMapping;
    this.scene.add(this.sky);
    const warmed = (root: Object3D) => warm(root, this.scene, this.renderer, this.camera, () => this.closed);
    this.exact = new ExactModels(this.renderer, this.scene, this.shelf, () => this.redraw(), warmed);
    this.bench = new Bench(this.exact, (place, machine) => BareTable.load(this.renderer, place, machine), () => this.redraw());
    this.ground = new Ground(tour.parts);
    this.visitor = new Visitor(this.ground);
    this.places = tour.parts.map(() => null);
    this.coming = tour.parts.map(() => null);
    this.veils = tour.parts.map((part) => this.veil(part));
    this.resizing = new ResizeObserver(() => this.resize());
    this.resizing.observe(canvas.parentElement!);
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
    if (window.matchMedia('(pointer: coarse)').matches) return;
    for (let i = 1; i < this.places.length && !this.closed; i += 1) {
      await this.fetchPart(i).catch(() => {});
    }
  }

  private fetchPart(index: number) {
    this.coming[index] ??= buildPlace(this.tour.parts[index], this.shelf).then(async (place) => {
      for (const machine of place.machines) machine.holder.visible = this.labels.has(machine.id);
      // The room opens with its machines in it, not with their shadows only.
      if (!this.closed) await this.exact.add(place);
      // Only the first part comes at once; the picture stands still until then anyway.
      if (this.places[0]) await warm(place.group, this.scene, this.renderer, this.camera, () => this.closed);
      if (this.closed) { disposeTree(place.group); return; }
      this.scene.add(place.group);
      this.places[index] = place;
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

  private standBoards(hall: Place) {
    this.boards = this.tour.boards.map((board) => standBoard(board, gainOf(hall.spec)));
    this.scene.add(...this.boards.map(({ group }) => group));
    void fontsReady().then(() => {
      if (this.closed) return;
      for (const board of this.boards) {
        const { label, color, machines } = this.tour.parts[board.part];
        const labels = machines.flatMap(({ id }) => this.labels.get(id) ?? [])
          .sort((a, b) => Number(a.year) - Number(b.year));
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
    for (const { id, card } of [...place.machines].sort((a, b) => far(a) - far(b))) {
      const label = this.labels.get(id);
      if (!card || !label) continue;
      const picture = await this.shelf.get(posterOf(id), SMALL).catch(() => null);
      if (this.closed || this.printedPart !== part) return;
      printCard(card, drawCard(label, color ?? CRIMSON, (picture?.image ?? null) as CanvasImageSource | null));
      this.redraw();
      await new Promise((resolve) => { setTimeout(resolve, 50); });
    }
  }

  redraw() { this.dirty = true; }

  go(stop: Stop) {
    this.fetchPart(stop.part).catch(this.events.onError);
    if (!this.visitor.walk(stop.at, stop.view)) this.visitor.stand(stop.at, stop.view);
    this.redraw();
  }

  /** Look around by a drag of so many pixels. */
  turn(dx: number, dy: number) {
    const scale = (this.camera.fov * Math.PI) / 180 / this.canvas.clientHeight;
    this.visitor.look(dx * scale, dy * scale);
    this.redraw();
  }

  /** The way a captured mouse turns the head: as far for a small movement as in any game. */
  aim(dx: number, dy: number, scale = 0.0022) {
    const zoom = this.visitor.fov / 68;
    this.visitor.look(-dx * scale * zoom, -dy * scale * zoom);
    this.redraw();
  }

  /** Off the tour and onto one's own feet, from right here. */
  wander() {
    if (!this.free) this.visitor.trip = null;
    this.free = true;
    this.pointer = null;
  }

  walkTo(spot: [number, number]) {
    if (this.visitor.walk(spot)) this.redraw();
  }

  /** The stop nearest to where the visitor is, in the same part. */
  nearestStop(): Stop {
    const [x, z] = this.visitor.at;
    const part = Math.max(0, this.ground.part(x, z));
    const far = ({ at }: Stop) => Math.hypot(at[0] - x, at[1] - z);
    return this.tour.stops.filter((stop) => stop.part === part).reduce((a, b) => (far(b) < far(a) ? b : a));
  }

  private machine(part: number, station: string): HallMachine | null {
    return this.places[part]?.machines.find(({ id }) => id === station) ?? null;
  }

  /** Shows a station's running picture on its machine; null takes it away. */
  show(part: number, station: string, picture: Texture | null) {
    if (this.live) {
      this.exact.show(this.live.machine, null);
      if (this.live.quad) {
        this.live.quad.removeFromParent();
        this.live.quad.geometry.dispose();
        (this.live.quad.material as MeshBasicMaterial).dispose();
      }
      this.live = null;
    }
    const machine = picture && this.machine(part, station);
    if (machine && picture) {
      const quad = machine.body ? liveQuad(machine.body, picture) : null;
      if (quad) machine.holder.add(quad);
      this.live = { machine, quad };
      this.exact.show(machine, picture);
    }
    this.redraw();
  }

  takeApart(part: number, station: string, unit: Unit, say: (state: BenchState) => void) {
    const [place, machine] = [this.places[part], this.machine(part, station)];
    if (!place || !machine) return Promise.reject(new Error(`${station} is not there to open`));
    return this.bench.open(machine, place, unit, say);
  }

  pickPart(at: [number, number]) {
    this.castFrom(at);
    this.bench.pick(this.ray);
  }

  /** The ray through a point of the page, or through the middle of the picture. */
  private castFrom(at: [number, number] | null) {
    const box = this.canvas.getBoundingClientRect();
    this.ray.setFromCamera(at ? new Vector2(
      ((at[0] - box.left) / box.width) * 2 - 1, 1 - ((at[1] - box.top) / box.height) * 2,
    ) : new Vector2(), this.camera);
  }

  private wallAhead() {
    const walls = this.places.flatMap((place) => (place?.group.visible ? place.walls : []));
    return this.ray.intersectObjects(walls, false)[0] as ReturnType<Raycaster['intersectObject']>[0] | undefined;
  }

  /** What is there to open under a point of the page, or in the middle of the picture. */
  thingAt(at: [number, number] | null): Thing | null {
    this.castFrom(at);
    const here = this.ground.part(...this.visitor.at);
    const targets = new Map<Object3D, Thing>();
    this.places.forEach((place, part) => {
      // On one's own one opens what is within reach; on the tour, whatever is in sight.
      if (!place?.group.visible || (this.free && part !== here)) return;
      for (const { holder, target, card, id } of place.machines) {
        if (!holder.visible) continue;
        targets.set(target, { kind: 'machine', part, station: id });
        if (card) targets.set(card.target, { kind: 'card', part, station: id });
      }
    });
    for (const { group, target, part } of this.boards) if (group.visible) targets.set(target, { kind: 'board', part });
    const hits = this.ray.intersectObjects([...targets.keys()], false)
      .map(({ object, distance }) => ({ thing: targets.get(object)!, distance }))
      .filter(({ thing, distance }) => !this.free || distance < REACH[thing.kind]);
    if (!hits.length) return null;
    // A machine's box is roomy, to be easy to hit. With something else behind it,
    // such as its card or a board, only the machine itself is in the way.
    const found = hits.length < 2 ? hits[0]
      : hits.find(({ thing }) => thing.kind !== 'machine' || this.touches(thing)) ?? hits[0];
    if (!this.free) {
      const wall = this.wallAhead();
      if (wall && wall.distance < found.distance - 0.35) return null;
    }
    return found.thing;
  }

  private touches({ part, station }: { part: number; station: string }) {
    const machine = this.machine(part, station);
    const shape = machine && (machine.body ?? this.exact.shape(machine));
    return Boolean(shape) && this.ray.intersectObject(shape!, true).length > 0;
  }

  /** The spot on the floor under a point of the page. */
  floorAt(at: [number, number]): [number, number] | null {
    this.castFrom(at);
    const wall = this.wallAhead();
    return wall && wall.point.y < 0.3 && this.ground.near(wall.point.x, wall.point.z, 0.6) >= 0
      ? [wall.point.x, wall.point.z] : null;
  }

  private look(now: number) {
    this.lookedAt = now;
    if (this.bench.active) return;
    const thing = this.free || this.pointer ? this.thingAt(this.pointer) : null;
    if (JSON.stringify(thing) === JSON.stringify(this.thing)) return;
    this.thing = thing;
    this.outline.set(this.shapesOf(thing));
    this.events.onThing(thing);
    this.redraw();
  }

  private shapesOf(thing: Thing | null): Object3D[] {
    if (!thing) return [];
    if (thing.kind === 'board') return this.boards.filter(({ part }) => part === thing.part).map(({ target }) => target);
    const machine = this.machine(thing.part, thing.station);
    if (!machine) return [];
    if (thing.kind === 'card') return machine.card ? [machine.card.mesh] : [];
    return machine.holder.children.filter((part) => part !== machine.card?.mesh);
  }

  private resize() {
    const { clientWidth: w, clientHeight: h } = this.canvas.parentElement!;
    if (!w || !h) return;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.raise();
  }

  private raise() {
    const { clientWidth: w, clientHeight: h } = this.canvas;
    this.camera.setViewOffset(w, h, w * this.shift[0], h * this.shift[1], w, h);
    this.redraw();
  }

  private frame(now: number) {
    const dt = Math.min(0.1, (now - this.before) / 1000);
    this.before = now;
    const { visitor, ground, places } = this;
    const loaded = (x: number, z: number) => {
      const part = ground.part(x, z);
      return part < 0 || places[part] !== null;
    };
    const walking = visitor.update(dt, loaded);
    const moving = this.bench.update(dt) || walking;
    const part = Math.max(0, ground.part(...visitor.at));
    const state = { part, arrived: !visitor.moving, waiting: visitor.moving && !walking };
    const words = JSON.stringify(state);
    if (words !== this.said) { this.said = words; this.events.onMove(state); }
    const { clientWidth: wide, clientHeight: high } = this.canvas;
    const { right, bottom } = this.bench.covered;
    const shift = this.bench.active ? [right / 2 / wide, bottom / 2 / high] : [0, this.free ? 0 : LIFT];
    if (shift.some((goal, i) => goal !== this.shift[i])) {
      this.shift = this.shift.map((from, i) => {
        const to = from + (shift[i] - from) * Math.min(1, dt * 6);
        return Math.abs(to - shift[i]) < 1e-4 ? shift[i] : to;
      });
      this.raise();
    }
    if (now - this.lookedAt > 60) this.look(now);
    if (part !== this.printedPart && places[part]) {
      places[this.printedPart]?.machines.forEach(({ card }) => {
        if (!card) return;
        (card.face.uniforms.map.value as Texture).dispose();
        printCard(card, null);
      });
      this.printedPart = part;
      void this.printCards(part, places[part]!);
    }
    if (!moving && !this.dirty) return;
    this.dirty = moving;
    visitor.place(this.camera);
    this.bench.place(this.camera, wide, high);
    this.camera.updateMatrixWorld();
    this.sky.position.copy(this.camera.position);
    // From inside a room only that room and the aula can be seen.
    places.forEach((place, i) => { if (place) place.group.visible = part === 0 || i === 0 || i === part; });
    const spec = places[0]?.spec;
    if (spec) this.sky.material.color.setRGB(...spec.sky).multiplyScalar(gainOf(spec));
    // Whoever walks towards a door on their own finds the room open too.
    this.veils.forEach((veil, i) => {
      if (!veil || this.coming[i]) return;
      const { x, z } = veil.position;
      if (Math.hypot(x - visitor.at[0], z - visitor.at[1]) < 13) this.fetchPart(i).catch(this.events.onError);
    });
    this.exact.update(this.camera.position);
    for (const { group } of this.boards) group.visible = part === 0;
    this.renderer.setClearColor(0x000000, 1);
    this.renderer.render(this.scene, this.camera);
    if (this.bench.active) this.outline.set(this.bench.chosen);
    else if (this.benched) this.outline.set(this.shapesOf(this.thing));
    this.benched = this.bench.active;
    this.outline.draw(this.renderer, this.scene, this.camera);
  }

  dispose() {
    this.closed = true;
    this.renderer.setAnimationLoop(null);
    this.resizing.disconnect();
    this.exact.dispose();
    this.outline.dispose();
    disposeTree(this.scene);
    this.shelf.dispose();
    this.renderer.dispose();
  }
}
