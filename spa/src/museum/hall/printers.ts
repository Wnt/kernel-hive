// The printers of the hall that can be used: the one that stands in its room, and
// the one that comes beside a machine one prints from. Both show the one printer
// there is.
import type { Object3D, Raycaster } from 'three';
import { disposeTree, type ExactModels } from './exact';
import type { Ground } from './ground';
import { besideSpot, guestPrinter, sightsOf, TABLE_ROOM } from './guest';
import type { HallMachine, Place } from './place';
import type { Ink } from './ink';
import { PrinterRig, type PrinterState } from './printer';
import type { Spot } from './printerParts';
import type { Stop } from './tour';
import type { Visitor } from './visitor';
import { pocket } from '../pocket';

/** Metres one may walk from a printer that came before it goes away again. */
const NEARBY = 7;
export type Aimed = Spot | 'pile' | 'sign';

interface Guest { machine: HallMachine; place: Place; part: number; at: [number, number]; beside: string; unblock: () => void }

export class Printers {
  private rigs = new Map<HallMachine, PrinterRig>();
  private waking = new Set<HallMachine>();
  private guest: Guest | null = null;
  private used: HallMachine | null = null;
  private states = new Map<HallMachine, PrinterState>();
  private aimed: Aimed | null = null;
  /** Parts of the station page's drawing that need the visitor, such as the door before a paper jam. */
  private calls: string[] = [];
  private closed = false;
  /** What this visitor has written on the printed sheets. */
  readonly ink: Ink = pocket.ink;

  constructor(
    private exact: ExactModels,
    private ground: Ground,
    private visitor: Visitor,
    private redraw: () => void,
    private left: () => void,
  ) {}

  /** The one being used. */
  get rig(): PrinterRig | null { return (this.used && this.rigs.get(this.used)) ?? null; }

  /** The station beside which the printer came. */
  get beside() { return this.guest?.beside ?? null; }

  /** A pen moves in the visitor's hand, or back to its place. */
  get writes() { return this.rig?.writes ?? false; }

  poseOf(machine: HallMachine) { return this.rigs.get(machine)?.pose ?? null; }

  /** Gives a printer its moving parts. Until they have come its closed model stands there. */
  async wake(machine: HallMachine) {
    if (this.rigs.has(machine) || this.waking.has(machine)) return;
    this.waking.add(machine);
    try {
      const { scene } = await this.exact.fetchKit(machine, 'm477');
      if (this.closed || !this.exact.has(machine) || (machine.sign && this.guest?.machine !== machine)) { this.exact.dropKit(scene); return; }
      const rig = new PrinterRig(scene, this.redraw, this.ink, machine.sign !== undefined);
      // Its lead is plugged in, and nothing tells of what goes through it.
      this.exact.tell(machine, { by: 'printer', has: ['net'], on: ['net'], open: [] });
      this.exact.standIn(machine, scene);
      rig.stand();
      this.rigs.set(machine, rig);
      const state = this.states.get(machine);
      if (state) this.show(machine, state);
    } catch (error) {
      console.warn('[museum]', error);
    } finally {
      this.waking.delete(machine);
    }
  }

  show(machine: HallMachine, state: PrinterState) {
    this.states.set(machine, state);
    const rig = this.rigs.get(machine);
    if (!rig) return;
    rig.show(state);
    // A sheet that has just come has no light of its own, and would be black.
    this.exact.relight(machine, rig.things);
  }

  use(machine: HallMachine | null) {
    if (!machine) this.rig?.leave();
    this.used = machine;
    [this.aimed, this.calls] = [null, []];
  }

  call(parts: string[]) {
    this.calls = parts;
    this.redraw();
  }

  /** Brings a printer beside a machine, before no card as read from `stops`; false when there is no room for it. */
  async bring(place: Place, part: number, by: HallMachine, name: string, color: string, stops: Pick<Stop, 'station' | 'at'>[]): Promise<boolean> {
    if (this.guest?.beside === by.id && this.guest.part === part) return true;
    this.sendAway();
    const { elements } = by.holder.matrixWorld;
    const spot = besideSpot([elements[12], elements[14]], [elements[8], elements[10]], this.visitor.at,
      (x, z) => ([part, -1].includes(this.ground.part(x, z)) ? this.ground.clearance(x, z) : -1),
      sightsOf(place, stops, { station: by.id, at: this.visitor.at }));
    if (!spot) return false;
    const machine = guestPrinter(place, spot, { name, color });
    const guest = { machine, place, part, at: spot.at, beside: by.id, unblock: this.ground.block(...spot.at, TABLE_ROOM) };
    this.guest = guest;
    place.group.add(machine.holder);
    machine.holder.updateMatrixWorld(true);
    place.machines.push(machine);
    this.redraw();
    await this.exact.addMachine(place, machine);
    // It may have been sent away before its model came.
    if (this.guest !== guest) { this.exact.removeMachine(machine); return true; }
    machine.holder.updateMatrixWorld(true);
    this.redraw();
    await this.wake(machine);
    return true;
  }

  sendAway() {
    const { guest } = this;
    if (!guest) return;
    const { machine, place, unblock } = guest;
    this.guest = null;
    if (this.used === machine) this.use(null);
    this.rigs.get(machine)?.dispose();
    this.rigs.delete(machine);
    this.states.delete(machine);
    unblock();
    place.machines.splice(place.machines.indexOf(machine), 1);
    this.exact.removeMachine(machine);
    machine.holder.removeFromParent();
    disposeTree(machine.holder);
    this.redraw();
  }

  /** The printers of a room that is left. */
  forget(place: Place) {
    for (const machine of place.machines) {
      this.rigs.get(machine)?.dispose();
      this.rigs.delete(machine);
      this.states.delete(machine);
    }
  }

  /** What of the printer in use a ray hits first; null beside it. */
  hit(ray: Raycaster): Aimed | null {
    const { used, rig } = this;
    if (!rig) return null;
    const found = rig.hit(ray);
    if (found) return found;
    return used?.sign && ray.intersectObject(used.sign, false).length ? 'sign' : null;
  }

  aim(at: Aimed | null) {
    if (this.aimed === at) return;
    this.aimed = at;
    this.redraw();
  }

  /** What a line goes round while a printer is used. */
  get outlined(): Object3D[] {
    const { rig, aimed, used } = this;
    if (!rig || rig.held.open) return [];
    if (aimed === 'sign') return used?.sign ? [used.sign] : [];
    if (aimed) return rig.shapeOf(aimed);
    return this.calls.flatMap((part) => rig.spotsOf(part).slice(0, 1).flatMap((spot) => rig.shapeOf(spot)));
  }

  update(dt: number, seated: boolean): boolean {
    let moved = false;
    for (const rig of this.rigs.values()) moved = rig.update(dt) || moved;
    const { guest, visitor: { at: [x, z] } } = this;
    if (guest && !seated && (this.ground.part(x, z) !== guest.part || Math.hypot(x - guest.at[0], z - guest.at[1]) > NEARBY)) {
      this.sendAway();
      this.left();
      return true;
    }
    return moved;
  }

  dispose() {
    this.closed = true;
    for (const rig of this.rigs.values()) rig.dispose();
  }
}
