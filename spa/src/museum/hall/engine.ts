// The hall on the screen: draws, loads room by room, walks the visitor and says
// what happened. It knows nothing of React; MuseumView owns one of these.
import {
  AgXToneMapping, BackSide, CanvasTexture, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry, Raycaster, Scene,
  SphereGeometry, SRGBColorSpace, Vector2, Vector3, WebGLRenderer, type Object3D, type Texture,
} from 'three';
import { ExactModels, PICTURE, disposeTree } from './exact';
import { Bench } from './bench';
import { BareTable } from './bare';
import { BOARD_ROOM, boardsOf, printBoard, standBoard, type Board, type StandingBoard } from './board';
import { fetchFile, TextureShelf } from './files';
import { Ground, placed } from './ground';
import type { KitPart } from './kit';
import { Outline } from './outline';
import { drawBoard, drawCard, fontsReady, type Label } from './paper';
import { buildPlace, gainOf, printCard, type HallMachine, type Place, type TourPart, type Unit } from './place';
import { hasScreen, liveQuad } from './liveQuad';
import { Seat, screensOf } from './seat';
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
/** What one can open: a machine, the card beside it, a "Take it apart" button on that card, or the board at a room's entrance. */
export type Thing = { kind: 'machine' | 'card'; part: number; station: string }
  | { kind: 'apart'; part: number; station: string; unit: Unit }
  | { kind: 'board'; part: number };

const CRIMSON = '#94131a';
/** Metres from which a visitor can open a thing. */
const REACH = { machine: 3.4, card: 3.4, apart: 3.4, board: 6 };
/** The picture as the eye sees it, and how much it can be enlarged by hand. */
const WHOLE = { zoom: 1, x: 0.5, y: 0.5 };
const CLOSEST = 5;
/** Metres from a door at which one waits for its room. */
const DOORSTEP = 4;
const FOV = { machine: 44, room: 64 };

export async function loadTour(listed: ReadonlySet<string>): Promise<Tour> {
  const { parts } = await (await fetchFile('tour.json')).json() as { parts: TourPart[] };
  const stops = parts.flatMap((part, index) => {
    const move = placed(part.place);
    return part.walk.stops.flatMap((stop): Stop[] => {
      const machine = part.machines.find(({ key }) => key === stop.key);
      // A station that has left the lineup since the hall was baked is not shown.
      if (machine && machine.station !== false && !listed.has(machine.id)) return [];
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
  /** A machine being used. */
  readonly seat: Seat;
  private wasAway = false;
  private ground: Ground;
  private coming: (Promise<void> | null)[];
  private veils: (Mesh | null)[];
  private ray = new Raycaster();
  private resizing: ResizeObserver;
  private dirty = true;
  private before = performance.now();
  private said = '';
  private closed = false;
  /** Where the mouse is on the page while it is not captured. */
  pointer: [number, number] | null = null;
  private thing: Thing | null = null;
  private lookedAt = 0;
  /** How far the picture's middle is moved, as shares of its width and height. */
  private shift = [0, 0];
  /** How much the picture is enlarged, round which point of it, and where that is going. */
  private loupe = { ...WHOLE };
  private loupeGoal = { ...WHOLE };
  /** Called after each picture, for what the page draws over it. */
  onDrawn: (() => void) | null = null;
  private outline = new Outline();
  private boards: StandingBoard[] = [];
  private printedPart = -1;
  private live: { machine: HallMachine; picture: Texture; quad: Mesh | null } | null = null;
  /** The picture of the machine last used stays on its glass; it is the hall's own. */
  private desktop: CanvasTexture | null = null;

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
    this.scene.add(this.sky);
    const warmed = (root: Object3D) => warm(root, this.scene, this.renderer, this.camera, () => this.closed);
    this.exact = new ExactModels(this.renderer, this.scene, this.shelf, () => this.redraw(), warmed);
    this.bench = new Bench(this.exact, (place, machines) => BareTable.load(this.renderer, place, machines),
      (from, way, far) => this.clearance(from, way, far), () => this.redraw());
    this.seat = new Seat((machine) => {
      const quad = this.live?.machine === machine ? this.live.quad : null;
      const model = machine.body ?? this.exact.model(machine);
      return model && { model, screens: quad ? [quad] : screensOf(model) };
    }, () => this.redraw());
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
      await warm(place.group, this.scene, this.renderer, this.camera, () => this.closed);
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
    for (const { id, card, open = [] } of [...place.machines].sort((a, b) => far(a) - far(b))) {
      const label = this.labels.get(id);
      if (!card || !label) continue;
      if (this.closed || this.printedPart !== part) return;
      printCard(card, drawCard(label, color ?? CRIMSON, open.map(({ name }) => name)));
      this.redraw();
      await new Promise((resolve) => { setTimeout(resolve, 50); });
    }
  }

  redraw() { this.dirty = true; }

  /** The eye is not in the visitor's head, but at a machine or on its way back. */
  get away() { return this.bench.active || this.seat.active; }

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
    const { zoom, x, y } = this.loupe;
    const next = Math.min(CLOSEST, Math.max(1, zoom * by));
    const box = this.canvas.getBoundingClientRect();
    const middle = (at: number, a: number, b: number) => {
      const there = at + (a - 0.5) / zoom - (b - 0.5) / next;
      return Math.min(1 - 0.5 / next, Math.max(0.5 / next, there));
    };
    this.loupe = !this.seat.active ? { ...WHOLE, zoom: next } : {
      zoom: next,
      x: middle(x, (from[0] - box.left) / box.width, (to[0] - box.left) / box.width),
      y: middle(y, (from[1] - box.top) / box.height, (to[1] - box.top) / box.height),
    };
    this.loupeGoal = { ...this.loupe };
    this.raise();
  }

  private unzoom() {
    this.loupeGoal = { ...WHOLE };
    this.redraw();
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
    if (this.desktop && this.desktop !== picture) {
      this.desktop.dispose();
      this.desktop = null;
    }
    const machine = picture && this.machine(part, station);
    if (machine && picture) {
      const quad = machine.body ? liveQuad(machine.body, picture) : null;
      if (quad) machine.holder.add(quad);
      this.live = { machine, picture, quad };
      this.exact.show(machine, picture);
    }
    this.redraw();
  }

  /** Whether a machine stands there with a screen of its own to use it by. */
  usable(part: number, station: string) {
    const machine = this.machine(part, station);
    if (!machine) return false;
    if (machine.body) return hasScreen(machine.body);
    const model = this.exact.model(machine);
    return model !== null && screensOf(model).length > 0;
  }

  /** What a station's screen shows now, on a canvas for its stream to go on from. */
  still(part: number, station: string): HTMLCanvasElement {
    const canvas = document.createElement('canvas');
    [canvas.width, canvas.height] = [640, 480];
    const machine = this.machine(part, station);
    const picture = machine && (this.live?.machine === machine ? this.live.picture : this.exact.poster(machine));
    const image = picture?.image as VideoFrame | HTMLImageElement | ImageBitmap | HTMLCanvasElement | null | undefined;
    if (image) {
      [canvas.width, canvas.height] = 'displayWidth' in image
        ? [image.displayWidth, image.displayHeight] : [image.width, image.height];
    }
    // The stream's session asks for the same context again and gets this one.
    const context = canvas.getContext('2d', { alpha: false })!;
    try {
      if (image) context.drawImage(image, 0, 0);
    } catch {
      // A frame that closed meanwhile: the glass is dark until the stream begins.
    }
    return canvas;
  }

  /** Brings the eye to a machine, with this canvas on its glass; false when it cannot be used here. */
  sit(part: number, station: string, canvas: HTMLCanvasElement): boolean {
    const machine = this.machine(part, station);
    if (!machine) return false;
    const texture = new CanvasTexture(canvas);
    texture.colorSpace = SRGBColorSpace;
    texture.flipY = false; // the models' uvs start at the top left
    texture.minFilter = LinearMipmapLinearFilter;
    texture.anisotropy = 8;
    this.show(part, station, texture);
    this.desktop = texture;
    this.halt();
    return this.seat.sit(machine);
  }

  /** Gets up from it again. */
  rise() {
    this.unzoom();
    this.seat.rise();
  }

  /** Whether a point of the page is on the keyboard of the machine in use. */
  onKeyboard([x, y]: [number, number]) {
    const box = this.canvas.getBoundingClientRect();
    const [low, high] = [[Infinity, Infinity], [-Infinity, -Infinity]];
    for (const key of this.seat.keys) {
      const at = key.clone().project(this.camera);
      [((at.x + 1) / 2) * box.width, ((1 - at.y) / 2) * box.height].forEach((value, i) => {
        low[i] = Math.min(low[i], value);
        high[i] = Math.max(high[i], value);
      });
    }
    return [x - box.left, y - box.top].every((value, i) => value > low[i] - 8 && value < high[i] + 8);
  }

  /** The canvas on the glass has a new frame. */
  repaint() {
    const { desktop } = this;
    if (!desktop) return;
    const { width, height } = desktop.image as HTMLCanvasElement;
    const { userData } = desktop as { userData: { size?: string } };
    // A texture keeps the size it was first sent with.
    if (userData.size !== `${width}x${height}`) desktop.dispose();
    userData.size = `${width}x${height}`;
    desktop.needsUpdate = true;
    this.redraw();
  }

  /** Where on the picture of the machine in use a point of the page is, as shares
   *  from its top left. Off the glass null, or with `nearest` the nearest edge. */
  screenAt(at: [number, number], nearest = false): [number, number] | null {
    const { screens, middle } = this.seat;
    const uvAt = (spot: [number, number]) => {
      this.castFrom(spot);
      return this.ray.intersectObjects(screens, false)[0]?.uv ?? null;
    };
    let uv = uvAt(at);
    if (!uv && nearest && middle) {
      const box = this.canvas.getBoundingClientRect();
      const { x, y } = middle.project(this.camera);
      let inside: [number, number] = [box.left + ((x + 1) / 2) * box.width, box.top + ((1 - y) / 2) * box.height];
      let outside = at;
      uv = uvAt(inside);
      for (let i = 0; i < 12; i += 1) {
        const half: [number, number] = [(inside[0] + outside[0]) / 2, (inside[1] + outside[1]) / 2];
        const found = uvAt(half);
        if (found) [uv, inside] = [found, half];
        else outside = half;
      }
    }
    if (!uv) return null;
    const [left, top, width, height] = PICTURE[this.live?.machine.id ?? ''] ?? [0, 0, 1, 1];
    return [left + uv.x * width, top + uv.y * height];
  }

  /** `say` hears which part is chosen. */
  takeApart(part: number, station: string, unit: Unit, say: (part: KitPart | null) => void) {
    const [place, machine] = [this.places[part], this.machine(part, station)];
    if (!place || !machine) return Promise.reject(new Error(`${station} is not there to open`));
    this.halt();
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

  private wallAhead() {
    const walls = this.places.flatMap((place) => (place?.group.visible ? place.walls : []));
    return this.ray.intersectObjects(walls, false)[0] as ReturnType<Raycaster['intersectObject']>[0] | undefined;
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
      for (const { holder, target, card, id } of place.machines) {
        if (!holder.visible) continue;
        targets.set(target, { kind: 'machine', part, station: id });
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
      : hits.find(({ thing }) => thing.kind !== 'machine' || this.touches(thing)) ?? hits[0];
    // The box round a card stands before the buttons printed on it.
    const button = found.thing.kind === 'card' && hits.find(({ thing }) => thing.kind === 'apart');
    return (button || found).thing;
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
    if (this.away) return;
    const thing = this.thingAt(this.pointer);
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
    const { card } = machine;
    if (thing.kind === 'card') return card ? [card.mesh] : [];
    if (thing.kind === 'apart') return card?.buttons.filter(({ unit }) => unit === thing.unit).map(({ frame }) => frame) ?? [];
    const printed = new Set<Object3D | undefined>([card?.mesh, ...card?.buttons.map(({ frame }) => frame) ?? []]);
    return machine.holder.children.filter((part) => !printed.has(part));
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
    const { zoom, x, y } = this.loupe;
    this.camera.setViewOffset(
      w * zoom, h * zoom, w * (x * zoom - 0.5 + this.shift[0]), h * (y * zoom - 0.5 + this.shift[1]), w, h,
    );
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
    const { visitor, ground, places } = this;
    const loaded = (x: number, z: number) => {
      const part = ground.part(x, z);
      return (part < 0 || places[part] !== null) && !this.shut(x, z);
    };
    const walking = visitor.update(dt, loaded);
    const benching = this.bench.update(dt);
    const moving = this.seat.update(dt) || benching || walking;
    const part = Math.max(0, ground.part(...visitor.at));
    const state = { part, arrived: !visitor.moving, waiting: visitor.moving && !walking };
    const words = JSON.stringify(state);
    if (words !== this.said) { this.said = words; this.events.onMove(state); }
    const { clientWidth: wide, clientHeight: high } = this.canvas;
    const shift = [0, this.seat.active ? this.seat.covered / 2 / high : 0];
    if (shift.some((goal, i) => goal !== this.shift[i])) {
      this.shift = this.shift.map((from, i) => {
        const to = from + (shift[i] - from) * Math.min(1, dt * 6);
        return Math.abs(to - shift[i]) < 1e-4 ? shift[i] : to;
      });
      this.raise();
    }
    const { loupe, loupeGoal } = this;
    if (loupe.zoom !== loupeGoal.zoom) {
      const share = Math.abs(loupe.zoom - loupeGoal.zoom) < 0.004 ? 1 : 1 - Math.exp(-9 * dt);
      for (const key of ['zoom', 'x', 'y'] as const) loupe[key] = share === 1 ? loupeGoal[key] : loupe[key] + (loupeGoal[key] - loupe[key]) * share;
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
    this.bench.place(this.camera);
    this.seat.place(this.camera, wide, high);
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
    else if (this.seat.active) this.outline.set([]);
    else if (this.wasAway) this.outline.set(this.shapesOf(this.thing));
    this.wasAway = this.away;
    this.outline.draw(this.renderer, this.scene, this.camera);
    this.onDrawn?.();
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
