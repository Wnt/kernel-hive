import { BoxGeometry, Group, Mesh, Object3D } from 'three';
import { describe, expect, it } from 'vitest';
import { componentAt, meshesOf } from './component';
import type { Unit } from './place';
import release from './release.json';
import units from './units.json';

/** A model with these groups, each one mesh, as GLTFLoader leaves it. */
function model(...names: string[]) {
  const made = new Group();
  for (const name of names) made.add(Object.assign(new Mesh(new BoxGeometry()), { name }));
  return made;
}
const unit = (name: string, joined?: string): Unit => ({ unit: name, name, open: 1, joined });
const at = (root: Object3D, ...names: string[]) => names.map((name, i) => ({ object: root.getObjectByName(name)!, distance: 1 + i * 0.1 }));

describe('what a click on a machine means', () => {
  const mac = { id: 'macsys1', open: [unit('mac128k')] };
  const whole = model('computer', 'keyboard', 'mouse', 'cables', 'screen');

  it('is to use it on its screen, and to take it apart on its case', () => {
    expect(componentAt(at(whole, 'screen', 'computer'), mac)).toBe('use');
    expect(componentAt(at(whole, 'computer', 'screen'), mac)).toBe(mac.open[0]);
  });

  it('is to use it through a pane right before the screen', () => {
    const [pane, screen] = at(whole, 'computer', 'screen');
    expect(componentAt([pane, { ...screen, distance: pane.distance + 0.01 }], mac)).toBe('use');
  });

  it('is to use it on a monitor that does not come apart, beside it, and while only its simple model is there', () => {
    const pc = { id: 'win311', open: [unit('valuepoint')] };
    expect(componentAt(at(model('monitor', 'system'), 'monitor'), pc)).toBe('use');
    expect(componentAt([], pc)).toBe('use');
    expect(componentAt(at(model('far', 'screen'), 'far'), pc)).toBe('use');
  });

  it('goes by the group that a lamp or a button is on', () => {
    const root = model('lamp_power', 'lamp_monitor', 'system');
    root.getObjectByName('lamp_power')!.userData.hq = '{"of": "system"}';
    root.getObjectByName('lamp_monitor')!.userData.hq = '{"of": "monitor"}';
    const pc = { id: 'win311', open: [unit('valuepoint')] };
    expect(componentAt(at(root, 'lamp_power'), pc)).toBe(pc.open[0]);
    expect(componentAt(at(root, 'lamp_monitor', 'system'), pc)).toBe('use');
  });

  it('tells a disk from its computer, and a terminal from its cabinet', () => {
    const lisa = { id: 'lisa', open: [unit('lisapro'), unit('lisapro_disk')] };
    expect(componentAt(at(model('profile', 'system'), 'profile'), lisa)).toBe(lisa.open[1]);
    const its = { id: 'its', open: [unit('ks10_racks'), unit('vt52', 'vt52')] };
    const root = model('cabinet', 'cables');
    const beside = Object.assign(model('terminal', 'glass'), { name: 'with vt52' });
    root.add(beside);
    expect(componentAt(at(beside, 'terminal'), its)).toBe(its.open[1]);
    expect(componentAt(at(beside, 'glass'), its)).toBe(its.open[1]);
    expect(componentAt(at(root, 'cables'), its)).toBe('use');
  });

  it('is always to take apart an exhibit, but for the one that takes jobs at its console', () => {
    const cray = { id: 'crayxmp', station: false as const, open: [unit('crayxmp')] };
    expect(componentAt([], cray)).toBe(cray.open[0]);
    const ibm = { id: 'ibm7094', station: false as const, open: [unit('ibm7094'), unit('cpu_ibm7094', 'cpu_ibm7094')] };
    const root = model('console');
    root.add(Object.assign(model('frame_1', 'frame_2'), { name: 'with cpu_ibm7094' }));
    expect(componentAt(at(root, 'console'), ibm)).toBe('use');
    expect(componentAt(at(root, 'frame_1'), ibm)).toBe(ibm.open[1]);
    expect(componentAt(at(root, 'frame_2'), ibm)).toBe(ibm.open[1]);
  });

  it('is shown by a line round all that it is about', () => {
    expect(meshesOf(whole, mac, 'use').map(({ name }) => name)).toEqual(['screen']);
    const lit = model('screen', 'lit lamps', '');
    expect(meshesOf(lit, mac, 'use').map(({ name }) => name)).toEqual(['screen']);
    expect(meshesOf(whole, mac, mac.open[0]).map(({ name }) => name)).toEqual(['computer', 'keyboard', 'mouse', 'cables']);
  });
});

it('knows what every unit of the release stands in for', () => {
  const released = Object.keys(release.files).flatMap((name) => /^hq\/(.+)\.open\.glb\.gz$/.exec(name)?.[1] ?? []);
  expect(Object.keys(units).sort()).toEqual(released.sort());
  expect(Object.values(units).filter((groups) => !groups.length)).toEqual([]);
});
