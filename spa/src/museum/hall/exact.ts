// The exact machine models (blender/hq). The far version stands there from the
// start; the near one is fetched when the visitor comes close. Their light is a
// picture of the baked hall taken from where the machine stands, lamps included.
import {
  Box3, Color, Group, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  PlaneGeometry, PMREMGenerator, Raycaster, Scene, SphereGeometry, Vector3,
  type Object3D, type Ray, type Texture, type WebGLRenderer, type WebGLRenderTarget,
} from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { fetchPacked, fetchTexture, modelFile, pictureOf, SMALL, type TextureShelf } from './files';
import { closest } from './closest';
import { calmLamps, darkOutside, partOn } from './fit';
import { Kit } from './kit';
import { FAR_SIZES, LEAN, NEAR_SIZES, smallTextures, TIGHT } from './lean';
import type { LampWords } from '../../three/streamClient/lamps';
import { hasPanel } from './lightPanels';
import { bringLamps, LiveParts } from './parts';
import { RoundPicture } from './round';
import { inLine } from './turns';
import { cover, gainOf, type HallMachine, type Lamp, type Place, type Unit } from './place';
import { pieceOf, seatedAt, surfaceName, surfaceOf } from './surfaces';
import { wholeGlass } from './tube';

export const DESK = 0.72;
/** How much of the light falls back from the paper that lies out of a printer. */
const PAPER_SHADE = 0.3;
/** As light as a tube's glass may be behind its picture. */
const PALE = 0.05;
/** Near versions shown at once, some 30 draws each, and held in memory for a visitor who turns back. */
const LIMITS = TIGHT ? { most: 1, kept: 1 } : LEAN ? { most: 2, kept: 3 } : { most: 3, kept: 8 };
/** The lamps of a light panel are on the near version only, and to be seen from across the room: it counts as so much nearer. */
const SHINES = LEAN ? 1 : 0.12;
const LIGHT_SIZE = 128; // pixels of a side of a light picture
const LIT = 16; // metres; from further away a neighbour's light will do

interface Exact {
  machine: HallMachine;
  place: Place;
  stand: Group;
  far: Object3D;
  near: Object3D | 'coming' | 'failed' | null;
  /** Stops the near version on its way. */
  stop: AbortController | null;
  /** The station's poster; null leaves the glass dark. */
  screen: Texture | null;
  /** The same picture whole, while the near version is there. */
  sharp: Texture | null;
  /** A kit of its parts stands in its place. */
  replaced: boolean;
  /** A model with moving parts that takes the place of both others. */
  standIn: Object3D | null;
  /** The same for one of the models that stand with it. */
  away: string | null;
  light: Texture | null;
  /** What that light was drawn on, and is freed by. */
  lit: WebGLRenderTarget | null;
  at: Vector3;
  /** The room it takes: a big machine is near when its front is, however far off its middle. */
  box: Box3;
}

type Print = Texture | ((own: Texture) => Texture);
/** A model whose paper is no mesh of its own has it in a material of this name. */
const PAPER_PAINT = 'terminal.paper';

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const farLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
if (LEAN) {
  loader.register(smallTextures(NEAR_SIZES));
  farLoader.register(smallTextures(FAR_SIZES));
}
// Models are unpacked one at a time: a room full at once would stop the picture.
let unpacking: Promise<unknown> = Promise.resolve();
async function fetchModel(name: string, by = loader, signal?: AbortSignal) {
  const raw = await fetchPacked(modelFile(name), signal);
  const made = unpacking.then(() => new Promise((resolve) => { setTimeout(resolve); })).then(() => {
    if (signal?.aborted) throw new DOMException('not needed any more', 'AbortError');
    return by.parseAsync(raw, '');
  });
  unpacking = made.catch(() => {});
  const { scene } = await made;
  const [, model, kind] = /([^/]+)\.(near|far|open)\.glb$/.exec(name)!;
  wholeGlass(scene, model, kind === 'far');
  return scene;
}

export const joinedName = (model: string) => `with ${model}`;

/** A machine's model with those that belong to it, such as a cabinet's terminal. */
async function fetchWhole({ hq, with: joined = [] }: HallMachine, kind: 'near' | 'far', signal?: AbortSignal) {
  const [whole, ...others] = await Promise.all([hq!, ...joined.map(({ model }) => model)]
    .map((name) => fetchModel(`hq/${name}.${kind}.glb`, kind === 'far' ? farLoader : loader, signal)));
  others.forEach((other, i) => {
    const { pos, rotY, screen } = joined[i];
    const holder = new Group();
    holder.name = joinedName(joined[i].model);
    holder.position.set(...pos);
    holder.rotation.y = rotY;
    holder.add(other);
    // The station's picture belongs on one screen only.
    if (!screen) other.traverse((part) => { if (part.name === 'screen') part.name = 'glass'; });
    whole.add(holder);
  });
  return whole;
}

/** Glass and glossy plastic, in which one sees the lamps and not only their shine. */
const SMOOTH = 0.1;

function lampMesh({ at, facing, size, radius, watts, color }: Lamp, gain: number) {
  // Watts to radiance: an even emitter sends pi x radiance from each square metre.
  const [w, h] = size ?? [0.1, 0.1];
  const area = radius ? 4 * Math.PI * radius ** 2 : w * h;
  const mesh = new Mesh(
    radius ? new SphereGeometry(radius, 12, 8) : new PlaneGeometry(w, h),
    new MeshBasicMaterial({ color: new Color(...color).multiplyScalar(watts / area / Math.PI * gain), toneMapped: false }),
  );
  mesh.position.set(...at);
  if (facing) mesh.quaternion.setFromUnitVectors(new Vector3(0, 0, 1), new Vector3(...facing).normalize());
  return mesh;
}

export function disposeTree(root: Object3D) {
  root.traverse((part) => {
    if (!(part instanceof Mesh)) return;
    part.geometry.dispose();
    for (const material of [part.material].flat()) {
      for (const value of Object.values(material)) if ((value as Texture | null)?.isTexture) (value as Texture).dispose();
      (material.userData.own as Texture | null | undefined)?.dispose();
      material.dispose();
    }
  });
}

/** Without its picture a screen stays dark, but the machine stands there. */
const unlit = (error: unknown) => {
  console.warn('[museum]', error);
  return null;
};

export class ExactModels {
  readonly all: Exact[] = [];
  /** The lamps and drives of the near models. */
  readonly parts = new LiveParts();
  private pmrem: PMREMGenerator;
  /** Light for a machine before any has been caught: none, but in a picture of the same
   *  size as all others, for which the machines' shaders are made. */
  private dark: WebGLRenderTarget;
  private live = new Map<HallMachine, Texture>();
  /** What lies printed on the paper of a printer that is a model without moving parts, or what draws it on
   *  the model's own picture of paper. */
  private printed = new Map<HallMachine, Print>();
  private closed = false;
  /** The light picture that is being taken, a side in each frame. */
  private taking: { exact: Exact; round: RoundPicture } | null = null;
  /** What shines in each place, for its light pictures. Kept, or their shader would be made anew for each. */
  private lamps = new Map<Place, Group>();
  /** The first place to come, which one sees from all others. */
  private entrance: Place | null = null;

  constructor(
    private renderer: WebGLRenderer,
    private scene: Scene,
    private shelf: TextureShelf,
    private changed: () => void,
    private warmed: (root: Object3D, signal?: AbortSignal, waited?: boolean) => Promise<void>,
  ) {
    this.pmrem = new PMREMGenerator(renderer);
    this.dark = this.pmrem.fromScene(new Scene(), 0, 0.1, 100, { size: LIGHT_SIZE });
  }

  async add(place: Place) {
    this.entrance ??= place;
    await Promise.all(place.machines.map((machine) => this.addMachine(place, machine)));
    place.group.updateMatrixWorld(true);
  }

  async addMachine(place: Place, machine: HallMachine) {
    if (!machine.hq) return;
    const picture = pictureOf(machine);
    const [far, shared] = await Promise.all([
      fetchWhole(machine, 'far'),
      picture ? this.shelf.lend(picture, SMALL).catch(unlit) : null,
    ]).catch((error: unknown) => {
      console.warn('[museum]', error); // one missing model leaves the others standing
      return [null, null];
    });
    if (!far) { if (picture) this.shelf.giveBack(picture); return; }
    // Several machines can have the same picture on, each its own part of it.
    const screen = machine.station === false && shared ? shared.clone() : shared;
    if (screen && screen !== shared) screen.needsUpdate = true;
    if (this.closed) { disposeTree(far); return; }
    const stand = new Group();
    stand.position.y = DESK;
    machine.holder.add(stand);
    stand.add(far);
    if (machine.floor) cover(machine, far);
    const at = stand.getWorldPosition(new Vector3()).add(new Vector3(0, machine.floor ? 1 : 0.3, 0));
    const exact: Exact = {
      machine, place, stand, far, near: null, stop: null, screen, sharp: null, replaced: false, standIn: null, away: null, light: null, lit: null, at,
      box: new Box3().setFromObject(far),
    };
    this.dress(exact, far);
    this.all.push(exact);
  }

  has(machine: HallMachine) { return this.all.some((exact) => exact.machine === machine); }

  /** Takes a machine away again that came later than its room. */
  removeMachine(machine: HallMachine) {
    const index = this.all.findIndex((candidate) => candidate.machine === machine);
    if (index < 0) return;
    const [exact] = this.all.splice(index, 1);
    if (this.taking?.exact === exact) this.stopTaking();
    this.live.delete(machine);
    this.printed.delete(machine);
    this.parts.forgetMachine(machine);
    exact.stop?.abort();
    this.dropKit(exact.stand);
    exact.lit?.dispose();
    exact.sharp?.dispose();
    if (machine.station === false) exact.screen?.dispose(); // its own copy
    const picture = pictureOf(machine);
    if (picture) this.shelf.giveBack(picture);
  }

  /** Lets go of all machines of a room that is left. */
  removePlace(place: Place) {
    for (const machine of place.machines) this.removeMachine(machine);
    place.around?.dispose();
    this.dropLamps(place);
    // Some that stay may have had only the light of one that went.
    for (const exact of this.all) if (!exact.light) this.dressAll(exact);
  }

  /** Puts a model with moving parts in a machine's place, or with null the machine itself again. */
  standIn(machine: HallMachine, model: Object3D | null) {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    if (!exact) return;
    exact.standIn = model;
    if (model) {
      exact.stand.add(model);
      model.updateMatrixWorld(true);
      if (exact.near instanceof Object) this.lightStandIn(exact, exact.near as Object3D, model);
      this.dress(exact, model);
    }
    this.changed();
  }

  /** The model with moving parts has no lamps of its own. */
  private lightStandIn(exact: Exact, near: Object3D, model: Object3D) {
    if (this.parts.has(model)) return;
    bringLamps(near, model);
    this.parts.prepare(model, exact.machine, this.isOn(exact));
  }

  /** `parts`: one that is taken apart, whose paper is its own. */
  private dress({ screen, sharp, far, light, place, machine }: Exact, group: Object3D, parts = false) {
    const gain = gainOf(place.spec);
    group.traverse((part) => {
      if (!(part instanceof Mesh) || !(part.material instanceof MeshStandardMaterial)) return;
      const { material } = part;
      let glare = 1;
      const name = surfaceName(machine.id, part);
      const whole = name && (this.live.get(machine) ?? (group === far ? null : sharp) ?? screen);
      const laid = whole ? surfaceOf(machine.id, name, whole) : null;
      const picture = laid ? pieceOf(whole as Texture, name!, laid.area) : whole;
      if (name === 'screen' || (laid && !laid.print)) {
        // The glass stays the model's own; only the picture is lit into it.
        if (picture) {
          const [left, top, width, height] = partOn(machine.id, picture, name!);
          darkOutside(material, machine.id, laid?.area);
          // The PDP-1's phosphor is pale in daylight, and thin dots of light would drown in it.
          const pale = Math.max(...material.color.toArray());
          if (pale > PALE) material.color.multiplyScalar(PALE / pale);
          picture.offset.set(left, top);
          picture.repeat.set(width, height);
          material.emissive.set('#fff');
          material.emissiveMap = picture;
          material.emissiveIntensity = place.spec.screens * gain;
          // Lamps mirrored in the glass must not hide what one reads there.
          glare = this.live.has(machine) ? 0.15 : 0.5;
        }
      }
      if (!parts && (part.name === 'paper' || material.name === PAPER_PAINT)) {
        const own = material.userData.own as Texture | null | undefined ?? material.map;
        const print = (laid?.print && picture) || this.printed.get(machine);
        material.userData.own = own;
        if (typeof print !== 'function') material.map = print ?? own;
        else if (own) material.map = print(own);
        // White under the lamps, and the print on it could not be seen.
        if (part.name === 'paper') material.color.setScalar(PAPER_SHADE);
      }
      if (material.roughness < SMOOTH) calmLamps(material);
      // Until the light has been caught a neighbour's will do, rather than none.
      material.envMap = light ?? this.all.find((other) => other.light)?.light ?? this.dark.texture;
      // The picture of the hall was drawn with its exposure in it.
      material.envMapIntensity = glare * ((material.userData as { sheen?: number }).sheen ?? 1);
      // Roughness and metalness are one image: drawn in two ways it would lie on the graphics card twice.
      for (const map of [material.map, material.normalMap, material.roughnessMap, material.metalnessMap]) if (map) map.anisotropy = 8;
      material.needsUpdate = true;
    });
  }

  /** Gives what lies on a machine's own desk the light of the machine, or only `things` that came to it. */
  relight(machine: HallMachine, things?: Object3D[]) {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    if (!exact) return;
    if (things) for (const thing of things) this.dress(exact, thing);
    else this.dressAll(exact);
  }

  private modelsOf({ machine: { guide }, far, near, standIn }: Exact) {
    return [far, near, standIn, guide?.own ? guide.root : null].filter((model) => model instanceof Object);
  }

  private dressAll(exact: Exact) { for (const model of this.modelsOf(exact)) this.dress(exact, model); }

  /** The station's running picture on the machine's own glass, or its poster again. */
  show(machine: HallMachine, picture: Texture | null) {
    if (picture) this.live.set(machine, picture);
    else this.live.delete(machine);
    const exact = this.all.find((candidate) => candidate.machine === machine);
    if (!exact) return;
    this.dressAll(exact);
  }

  /** Whether a machine is on: an exhibit with neither a picture nor a panel of its own is not. */
  private isOn({ machine, screen }: Exact) { return machine.station !== false || screen !== null || hasPanel(machine.id); }

  /** Lights its lamps by what it says; says whether anything looks different. */
  tell(machine: HallMachine, words: LampWords | null) {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    return exact ? this.parts.tell(machine, this.isOn(exact), words) : false;
  }

  /** How far a ray gets before it meets a machine as it stands from afar. */
  reaches(machine: HallMachine, { origin, direction }: Ray) {
    const shape = this.shape(machine);
    return (shape && new Raycaster(origin, direction).intersectObject(shape, true)[0]?.distance) ?? Infinity;
  }

  /** Lays a picture on the paper that comes out of a machine, or with null leaves it blank. */
  paper(machine: HallMachine, print: Print | null) {
    if (print) this.printed.set(machine, print);
    else if (!this.printed.delete(machine)) return;
    const exact = this.all.find((candidate) => candidate.machine === machine);
    if (exact) this.dressAll(exact);
  }

  /** What of a machine whoever sits at it looks at, by the name of the part. */
  seatedAt(machine: HallMachine) {
    return seatedAt(machine.id, this.live.get(machine) ?? this.poster(machine), this.parts.says(machine)?.on ?? []);
  }

  /** The model that stands there now: the near one once it has arrived. */
  model(machine: HallMachine): Object3D | null {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    return exact ? exact.standIn ?? (exact.near instanceof Object ? exact.near : exact.far) : null;
  }

  /** The poster on a machine's glass. */
  poster(machine: HallMachine): Texture | null {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    return exact?.sharp ?? exact?.screen ?? null;
  }

  /** Its simpler model, to find out what a ray hits. */
  shape(machine: HallMachine): Object3D | null {
    return this.all.find((exact) => exact.machine === machine)?.far ?? null;
  }

  /** Lights a place's machines now, before anybody sees them. */
  light(place: Place) {
    for (const exact of this.all) if (exact.place === place && !exact.light) while (!exact.light) this.catchLight(exact);
  }

  /** Goes on with the light of the machines that have none yet: those in sight first, and while nothing
   *  moves (`idle`) those of the rooms got ready ahead. One side of a picture a frame, so that nothing stutters. */
  lightNext(eye: Vector3, idle: boolean) {
    let next = this.taking?.exact;
    if (!next) {
      // Before a room stands in the hall there is nothing in it to catch.
      const waiting = this.all.filter(({ light, place: { group } }) => !light && group.parent !== null)
        .map((exact) => ({ exact, far: eye.distanceTo(exact.at) + (exact.place.group.visible ? 0 : 1e3) }))
        .filter(({ far }) => far < LIT || (idle && !LEAN));
      if (!waiting.length) return;
      next = waiting.reduce((a, b) => (b.far < a.far ? b : a)).exact;
    }
    this.catchLight(next);
    if (next.light && next.place.group.visible) this.changed();
  }

  /** `hurry`: a visitor on the way to a room
   *  that is not there yet leaves the line to the room; the near versions here are fetched after it.
   *  `first`: the machine they are at or look at. `passing`: they are on the way to a place. */
  update(eye: Vector3, hurry = false, first: HallMachine | null = null, passing = false) {
    const { fetch, show, forget } = closest(this.all.map((exact) => ({
      exact, distance: exact.box.distanceToPoint(eye) * (exact.place.group.visible && hasPanel(exact.machine.id) ? SHINES : 1), first: exact.machine === first, loaded: exact.near instanceof Object,
    })), LIMITS, LEAN && passing);
    forget.forEach(({ exact }) => this.forgetNear(exact));
    const [coming, shown] = [fetch, show].map((list) => new Set(list.map(({ exact }) => exact)));
    for (const exact of this.all) {
      const wanted = coming.has(exact);
      // What one has walked past must not stand in the line before what one looks at.
      if (hurry || !wanted) exact.stop?.abort();
      else if (wanted && !exact.near && !(exact.standIn && this.parts.has(exact.standIn))) this.fetchNear(exact);
      const near = exact.near instanceof Object ? exact.near : null;
      for (const { model } of exact.machine.with ?? []) {
        for (const whole of [exact.far, near]) {
          const other = whole?.getObjectByName(joinedName(model));
          if (other) other.visible = model !== exact.away;
        }
      }
      const gone = exact.replaced || exact.standIn !== null;
      if (near) near.visible = shown.has(exact) && !gone;
      exact.far.visible = !(shown.has(exact) && near) && !gone;
      if (exact.standIn) exact.standIn.visible = !exact.replaced;
    }
  }

  /** Draws the far versions only: all one can tell of a machine in the floor. */
  plainly(draw: () => void) {
    const near = this.all.filter((exact) => exact.near instanceof Object && exact.near.visible);
    const swap = (plain: boolean) => near.forEach((exact) => {
      (exact.near as Object3D).visible = !plain;
      exact.far.visible = plain;
    });
    swap(true);
    draw();
    swap(false);
  }

  private fetchNear(exact: Exact) {
    exact.near = 'coming';
    const stop = new AbortController();
    exact.stop = stop;
    const picture = exact.screen ? pictureOf(exact.machine) : null;
    Promise.all([
      fetchWhole(exact.machine, 'near', stop.signal),
      picture ? fetchTexture(picture, { repeat: false }).catch(unlit) : null,
    ]).then(async ([near, sharp]) => {
      const drop = () => { this.dropKit(near); sharp?.dispose(); exact.sharp = null; };
      // Its room may have been left meanwhile, or the machine itself.
      if (!this.all.includes(exact)) { drop(); return; }
      exact.sharp = sharp;
      this.parts.prepare(near, exact.machine, this.isOn(exact), exact.machine.hq);
      this.dress(exact, near);
      await this.warmed(near, stop.signal);
      if (this.closed || !this.all.includes(exact)) { drop(); return; }
      if (stop.signal.aborted) { drop(); stop.signal.throwIfAborted(); }
      exact.stop = null;
      exact.near = near;
      if (exact.standIn) {
        this.lightStandIn(exact, near, exact.standIn);
        this.dress(exact, exact.standIn);
      }
      // What was printed or shown while it was being warmed up is not on it yet.
      if (this.printed.has(exact.machine) || this.live.has(exact.machine)) this.dress(exact, near);
      exact.stand.add(near);
      near.updateMatrixWorld(true);
      this.changed();
    }).catch((error: unknown) => {
      exact.stop = null;
      if (stop.signal.aborted) {
        exact.near = null; // fetched anew when there is time for it
        this.changed();
        return;
      }
      exact.near = 'failed';
      console.warn('[museum]', error);
    });
  }

  /** A machine left far behind gives its memory back, and is fetched anew when needed. */
  private forgetNear(exact: Exact) {
    this.dropKit(exact.near as Object3D);
    exact.near = null;
    exact.sharp?.dispose();
    exact.sharp = null;
  }

  /** The parts of a machine that opens, lit like the machine itself. */
  async fetchKit(machine: HallMachine, unit: string): Promise<Kit> {
    const exact = this.all.find((candidate) => candidate.machine === machine);
    if (!exact) throw new Error(`${machine.id} is not there to open`);
    const kit = new Kit(await fetchModel(`hq/${unit}.open.glb`));
    this.dress(exact, kit.scene, true);
    await this.warmed(kit.scene, undefined, true);
    return kit;
  }

  standKit(machine: HallMachine, kit: Object3D, { pos = [0, 0, 0], rotY = 0 }: Unit) {
    kit.position.set(...pos);
    kit.rotation.y = rotY;
    this.all.find((candidate) => candidate.machine === machine)!.stand.add(kit);
    kit.updateMatrixWorld(true);
  }

  /** The parts need the room of the whole machine, its screen and leads too. A
   *  terminal that stands with a machine gives only its own. */
  hide(machine: HallMachine, hidden: boolean, { joined }: Unit) {
    const exact = this.all.find((candidate) => candidate.machine === machine)!;
    if (joined) exact.away = hidden ? joined : null;
    else exact.replaced = hidden;
  }

  dropKit(kit: Object3D) {
    this.parts.forget(kit);
    kit.traverse((part) => {
      // The hall's light and the picture on the glass are shared with others.
      if (part instanceof Mesh && part.material instanceof MeshStandardMaterial) {
        part.material.envMap = null;
        part.material.emissiveMap = null;
      }
    });
    kit.removeFromParent();
    disposeTree(kit);
  }

  /** Takes one more side of a machine's light picture, and after the last lights it. */
  private catchLight(exact: Exact) {
    if (this.taking?.exact !== exact) {
      this.stopTaking();
      this.taking = { exact, round: this.lookRound(exact.place, exact.at, LIGHT_SIZE, exact.machine.holder) };
      return;
    }
    const { round } = this.taking;
    if (!round.done) { round.next(); return; }
    exact.lit = this.pmrem.fromCubemap(round.target.texture);
    exact.light = exact.lit.texture;
    this.stopTaking();
    for (const model of this.modelsOf(exact)) {
      model.traverse((part) => {
        // Another light of the same size needs no other shader.
        if (part instanceof Mesh && part.material instanceof MeshStandardMaterial) part.material.envMap = exact.light;
      });
    }
  }

  private dropLamps(place: Place) {
    const lamps = this.lamps.get(place);
    if (lamps) disposeTree(lamps);
    this.lamps.delete(place);
  }

  private stopTaking() {
    this.taking?.round.dispose();
    this.taking = null;
  }

  /** Gives a place's copper, tables and floors something to mirror. `atOnce`: nothing is on the screen yet. */
  async surround(place: Place, atOnce: boolean) {
    const round = this.lookRound(place, place.shine.middle.value as Vector3, LEAN ? 128 : 256);
    while (!round.done && !this.closed) {
      if (atOnce) round.next(); else await inLine(() => { if (!this.closed) round.next(); }, true);
    }
    if (this.closed) { round.dispose(); return; }
    place.around = round.target;
    place.shine.around.value = place.around.texture;
    place.shine.reach.value = place.reach;
  }

  /** A picture of a place all round a point, its lamps as bright as they are. The machines are left
   *  out: their light on each other is too faint to be worth the time. `without`: the machine whose
   *  light it is; without one it is blurred for a surface to mirror. */
  private lookRound(place: Place, at: Vector3, size: number, without?: Object3D) {
    const lamps = this.lamps.get(place) ?? new Group();
    if (!this.lamps.has(place)) for (const lamp of place.spec.lamps) lamps.add(lampMesh(lamp, gainOf(place.spec)));
    this.lamps.set(place, lamps);
    return new RoundPicture(this.renderer, this.scene, {
      at, size, lamps, room: place.group, blurred: !without,
      hidden: () => [
        ...(without ? [without] : []), ...this.all.map(({ machine: { holder } }) => holder),
        // Of the other rooms nothing is seen from here.
        ...this.all.map((exact) => exact.place).filter((other) => other !== place && other !== this.entrance).map(({ group }) => group),
      ],
    });
  }

  dispose() {
    this.closed = true;
    this.stopTaking();
    for (const place of [...this.lamps.keys()]) this.dropLamps(place);
    this.pmrem.dispose();
    this.dark.dispose();
    for (const exact of this.all) {
      exact.lit?.dispose();
      exact.sharp?.dispose();
      if (exact.machine.station === false) exact.screen?.dispose(); // its own copy
      disposeTree(exact.stand);
    }
  }
}
