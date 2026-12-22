// The hall on the screen: draws, loads room by room, walks the visitor and says
// what happened. It knows nothing of React; MuseumView owns one of these.
import {
  AgXToneMapping, BackSide, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry, Raycaster, Scene,
  SphereGeometry, Vector2, WebGLRenderer, type Texture,
} from 'three';
import { ExactModels, disposeTree } from './exact';
import { fetchFile, TextureShelf } from './files';
import { Ground, placed } from './ground';
import { buildPlace, gainOf, type HallMachine, type Place, type TourPart } from './place';
import { liveQuad } from './liveQuad';
import { aim, Visitor, type View } from './visitor';

export interface Stop {
  /** `<station>` at its place in a room, `aula:<station>` for a highlight, `aula`, `room:<n>`. */
  key: string;
  part: number;
  station: string | null;
  at: [number, number];
  view: View;
}
export interface Tour { parts: TourPart[]; stops: Stop[] }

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
  return { parts, stops };
}

interface Events {
  /** Something in view changed that the page shows in words. */
  onMove: (state: { part: number; arrived: boolean; waiting: boolean }) => void;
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
  private ground: Ground;
  private coming: (Promise<void> | null)[];
  private veils: (Mesh | null)[];
  private ray = new Raycaster();
  private resizing: ResizeObserver;
  private dirty = true;
  private before = performance.now();
  private said = '';
  private closed = false;
  private live: { machine: HallMachine; quad: Mesh | null } | null = null;

  constructor(
    private canvas: HTMLCanvasElement,
    private tour: Tour,
    private listed: ReadonlySet<string>,
    private events: Events,
  ) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = AgXToneMapping;
    this.scene.add(this.sky);
    this.exact = new ExactModels(this.renderer, this.scene, this.shelf, () => this.redraw());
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
    this.visitor.stand(stop.at, stop.view);
    this.renderer.setAnimationLoop((now) => this.frame(now));
    // On a phone a room comes when one heads for it; elsewhere all come in time.
    if (window.matchMedia('(pointer: coarse)').matches) return;
    for (let i = 1; i < this.places.length && !this.closed; i += 1) {
      await this.fetchPart(i).catch(() => {});
    }
  }

  private fetchPart(index: number) {
    this.coming[index] ??= buildPlace(this.tour.parts[index], this.shelf).then((place) => {
      if (this.closed) { disposeTree(place.group); return; }
      for (const machine of place.machines) machine.holder.visible = this.listed.has(machine.id);
      this.scene.add(place.group);
      this.places[index] = place;
      const veil = this.veils[index];
      if (veil) this.scene.remove(veil);
      this.redraw();
      this.exact.add(place).then(() => this.redraw(), (error: unknown) => console.warn('[museum]', error));
    }).catch((error: unknown) => {
      this.coming[index] = null;
      throw error;
    });
    return this.coming[index]!;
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

  machine(part: number, station: string): HallMachine | null {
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

  /** The stop of the machine under a point of the canvas, a spot on the floor, or neither. */
  pick(clientX: number, clientY: number, machinesOnly = false): { stop?: Stop; floor?: [number, number] } {
    const box = this.canvas.getBoundingClientRect();
    this.ray.setFromCamera(new Vector2(
      ((clientX - box.left) / box.width) * 2 - 1, 1 - ((clientY - box.top) / box.height) * 2,
    ), this.camera);
    const shown = this.places.flatMap((place, part) => (place?.group.visible ? [{ place, part }] : []));
    const machines = shown.flatMap(({ place, part }) =>
      place.machines.filter(({ holder }) => holder.visible).map((machine) => ({ machine, part })));
    const [found] = this.ray.intersectObjects(machines.map(({ machine }) => machine.target), false);
    if (machinesOnly && !found) return {};
    const [wall] = this.ray.intersectObjects(shown.flatMap(({ place }) => place.walls), false);
    if (found && !(wall && wall.distance < found.distance - 0.35)) {
      const { machine, part } = machines.find((one) => one.machine.target === found.object)!;
      return { stop: this.tour.stops.find((stop) => stop.part === part && stop.station === machine.id) };
    }
    if (wall && wall.point.y < 0.3 && this.ground.near(wall.point.x, wall.point.z, 0.6) >= 0) {
      return { floor: [wall.point.x, wall.point.z] };
    }
    return {};
  }

  private resize() {
    const { clientWidth: w, clientHeight: h } = this.canvas.parentElement!;
    if (!w || !h) return;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    // The card covers the foot of the picture, so its middle sits a little higher.
    this.camera.setViewOffset(w, h, 0, Math.round(h * 0.045), w, h);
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
    const moving = visitor.update(dt, loaded);
    const part = Math.max(0, ground.part(...visitor.at));
    const state = { part, arrived: !visitor.trip && visitor.keys.size === 0, waiting: visitor.trip !== null && !moving };
    const words = JSON.stringify(state);
    if (words !== this.said) { this.said = words; this.events.onMove(state); }
    if (!moving && !this.dirty) return;
    this.dirty = moving;
    visitor.place(this.camera);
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
    this.renderer.render(this.scene, this.camera);
  }

  dispose() {
    this.closed = true;
    this.renderer.setAnimationLoop(null);
    this.resizing.disconnect();
    this.exact.dispose();
    disposeTree(this.scene);
    this.shelf.dispose();
    this.renderer.dispose();
  }
}
