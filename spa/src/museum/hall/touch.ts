// What a visitor opens and shuts on a machine with a hand, and the lamps it shows by
// itself: ties the live parts of the models (parts.ts) to the machines that stand there.
import { Vector3, type PerspectiveCamera, type Ray } from 'three';
import type { LampWords } from '../../three/streamClient/lamps';
import type { ExactModels } from './exact';
import type { HallMachine, Place } from './place';
import type { Thing } from './tour';
import { REACH } from './under';

/** Metres that the simple model, which tells what is in the way, may be thicker than the exact one. */
const THICK = 0.012;
/** And for a part behind a flap: the simple model has that shut, and it can bulge. */
const DEEP = 0.08;

export type Teller = (station: string, words: LampWords | null) => void;

export class Touch {
  constructor(
    private exact: ExactModels,
    private find: (part: number, station: string) => HallMachine | null,
    private ray: (at: [number, number] | null) => Ray,
    private redraw: () => void,
  ) {}

  /** The part of a machine that a ray hits; a machine is not in its own way with what stands out of it. */
  private on(machine: HallMachine, ray: Ray) {
    const model = this.exact.model(machine);
    const hit = model?.visible && machine.holder.visible ? this.exact.parts.hit(model, ray) : null;
    return model && hit && hit.distance < REACH.part && hit.distance < this.exact.reaches(machine, ray) + (hit.deep ? DEEP : THICK) ? { ...hit, model } : null;
  }

  /** What a click on a machine or beside it opens or shuts, before anything else there is to open. */
  under(ray: Ray, part: number, place: Place | null, thing: Thing | null): Thing | null {
    if (!place?.group.visible || (thing && thing.kind !== 'machine')) return thing;
    let best: { thing: Thing; distance: number } | null = null;
    for (const machine of place.machines) {
      const hit = this.on(machine, ray);
      if (!hit || hit.distance >= (best?.distance ?? Infinity)) continue;
      const about = this.exact.parts.about(hit.model, hit.id)!;
      const name = about.moves ? `${about.open ? 'Open' : 'Shut'}: ${about.name}` : about.name;
      best = { thing: { kind: 'part', part, station: machine.id, id: hit.id, name }, distance: hit.distance };
    }
    return best?.thing ?? thing;
  }

  /** The part of the machine in use under a point of the page. */
  at(part: number, station: string, at: [number, number]): string | null {
    const machine = this.find(part, station);
    return (machine && this.on(machine, this.ray(at))?.id) ?? null;
  }

  /** How wide the place is that one hits a part by, as a share of the height of the picture. */
  width(part: number, station: string, id: string, camera: PerspectiveCamera) {
    const machine = this.find(part, station);
    const model = machine && this.exact.model(machine);
    const room = model && this.exact.parts.room(model, id);
    if (!room) return 0;
    const up = new Vector3(0, 1, 0).transformDirection(camera.matrixWorld).multiplyScalar(room.wide / 2);
    return Math.abs(room.at.clone().add(up).project(camera).y - room.at.clone().sub(up).project(camera).y) / 2;
  }

  click(part: number, station: string, id: string) {
    const machine = this.find(part, station);
    const model = machine && this.exact.model(machine);
    if (!model) return;
    this.exact.parts.click(model, id);
    this.redraw();
  }

  shape(part: number, station: string, id: string) {
    const machine = this.find(part, station);
    const model = machine && this.exact.model(machine);
    const node = model && this.exact.parts.node(model, id);
    return node ? [node] : [];
  }

  /** Hear with it what each machine says of its lamps (useDriveSound.ts, usePrinterSound.ts). */
  readonly tellers = new Set<Teller>();

  /** What the machine says of its lamps and drives; null when nobody listens to it any more. */
  tell(part: number, station: string, words: LampWords | null) {
    this.tellers.forEach((teller) => teller(station, words));
    const machine = this.find(part, station);
    if (machine && this.exact.tell(machine, words)) this.redraw();
  }

  /** How far away a machine is, or its drive with that lamp, and how much to the right of where one looks, from -1 to 1. */
  toMachine(part: number, station: string, lamp?: string): { far: number; right: number } | null {
    const machine = this.find(part, station);
    if (!machine) return null;
    // A drive is where its lamp is.
    const node = lamp === undefined ? null : this.exact.model(machine)?.getObjectByName(`lamp_${lamp}`);
    return this.toPoint((node ?? machine.holder).getWorldPosition(new Vector3()));
  }

  /** The same for a point of the hall. */
  toPoint(at: Vector3) {
    const { origin, direction } = this.ray(null);
    const way = at.clone().sub(origin);
    const right = new Vector3(-direction.z, 0, direction.x).normalize();
    return { far: way.length(), right: way.normalize().dot(right) };
  }

  shut(machine: HallMachine) { this.exact.parts.shut(machine); }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    const { moved, lit } = this.exact.parts.update(dt);
    if (lit) this.redraw();
    return moved;
  }
}
