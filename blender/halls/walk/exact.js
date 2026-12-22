// The exact machine models (blender/hq). The far version stands there from the
// start; the near one is fetched when the visitor comes close. Their light is a
// picture of the baked hall taken from where the machine stands, lamps included.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { load, texture } from './files.js';
import { gainOf } from './place.js';

const DESK = 0.72;
const NEAR = 6.5;
const MOST = 3; // near versions shown at once, some 30 draws each
const loader = new GLTFLoader();
loader.setMeshoptDecoder(MeshoptDecoder);
// The page's security policy lets <img>, not fetch, open the pictures inside a model.
loader.register((parser) => {
  parser.textureLoader = new THREE.TextureLoader(parser.options.manager);
  return { name: 'pictures-as-images' };
});
const model = async (name) => (await loader.parseAsync(await load(name, 'binary'), '')).scene;

/** A machine's model with those that belong to it, such as a cabinet's terminal. */
async function fetchWhole({ hq, with: joined = [] }, kind) {
  const [whole, ...others] = await Promise.all([hq, ...joined.map((other) => other.model)]
    .map((name) => model(`hq/${name}.${kind}.glb`)));
  others.forEach((other, i) => {
    const { pos, rotY, screen } = joined[i];
    const holder = new THREE.Group();
    holder.position.set(...pos);
    holder.rotation.y = rotY;
    holder.add(other);
    // The station's picture belongs on one screen only.
    if (!screen) other.traverse((part) => { if (part.name === 'screen') part.name = 'glass'; });
    whole.add(holder);
  });
  return whole;
}

function lampMesh({ at, facing, size, radius, watts, color }) {
  // Watts to radiance: an even emitter sends pi x radiance from each square metre.
  const area = radius ? 4 * Math.PI * radius ** 2 : size[0] * size[1];
  const light = new THREE.Color(...color).multiplyScalar(watts / area / Math.PI);
  const mesh = new THREE.Mesh(
    radius ? new THREE.SphereGeometry(radius, 12, 8) : new THREE.PlaneGeometry(...size),
    new THREE.MeshBasicMaterial({ color: light, toneMapped: false }),
  );
  mesh.position.set(...at);
  if (facing) mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...facing).normalize());
  return mesh;
}

export class ExactModels {
  constructor(renderer, scene, changed) {
    Object.assign(this, { renderer, scene, changed });
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.all = [];
  }

  async add(place) {
    const gain = gainOf(place.spec);
    await Promise.all(place.machines.filter((m) => m.hq).map(async (machine) => {
      const stand = new THREE.Group();
      stand.position.y = DESK;
      machine.holder.add(stand);
      const [far, screen] = await Promise.all([
        fetchWhole(machine, 'far'), texture(`hq/${machine.hq}.screen.webp`, { repeat: false })]);
      const exact = { machine, place, stand, far, screen, gain, near: null, light: null,
        at: stand.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.3, 0)) };
      this.dress(exact, far);
      stand.add(far);
      this.all.push(exact);
    }));
    place.group.updateMatrixWorld(true);
  }

  dress({ screen, gain, light, place }, group) {
    group.traverse((part) => {
      if (!part.isMesh) return;
      if (part.name === 'screen' || part.parent.name === 'screen') {
        // The glass stays the model's own; only the picture is lit into it.
        part.material.emissive.set('#fff');
        part.material.emissiveMap = screen;
        part.material.emissiveIntensity = place.spec.screens * gainOf(place.spec);
      }
      part.material.envMap = light;
      part.material.envMapIntensity = gain;
      for (const kind of ['map', 'normalMap', 'roughnessMap']) if (part.material[kind]) part.material[kind].anisotropy = 8;
      part.material.needsUpdate = true;
    });
  }

  /** One light picture a frame at most, so that nothing stutters. */
  update(eye) {
    const dark = this.all.find((exact) => !exact.light);
    if (dark) { this.catchLight(dark); this.changed(); return; }
    const nearest = this.all.map((exact) => [eye.distanceTo(exact.at), exact])
      .sort((a, b) => a[0] - b[0]).filter(([distance], i) => distance < NEAR && i < MOST).map(([, exact]) => exact);
    for (const exact of this.all) {
      const wanted = nearest.includes(exact);
      if (wanted && !exact.near) {
        exact.near = 'coming';
        fetchWhole(exact.machine, 'near').then((near) => {
          this.dress(exact, near);
          exact.near = near;
          exact.stand.add(near);
          near.updateMatrixWorld(true);
          this.changed();
        }).catch((error) => { exact.near = 'failed'; console.warn(error); });
      }
      const close = wanted && exact.near?.isObject3D;
      exact.far.visible = !close;
      if (exact.near?.isObject3D) exact.near.visible = close;
    }
  }

  catchLight(exact) {
    const { place, gain } = exact;
    const target = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
    const eye = new THREE.CubeCamera(0.05, 120, target);
    eye.position.copy(exact.at);
    const lamps = new THREE.Group();
    for (const lamp of place.spec.lamps) lamps.add(lampMesh(lamp));
    place.group.add(lamps);
    const { visible } = place.group;
    place.group.visible = true;
    exact.machine.holder.visible = false;
    // The hall is drawn with its exposure in, so the lamps get it too, and it comes off again below.
    lamps.children.forEach((lamp) => lamp.material.color.multiplyScalar(gain));
    eye.update(this.renderer, this.scene);
    exact.machine.holder.visible = true;
    place.group.visible = visible;
    place.group.remove(lamps);
    lamps.children.forEach((lamp) => { lamp.geometry.dispose(); lamp.material.dispose(); });
    exact.light = this.pmrem.fromCubemap(target.texture).texture;
    target.dispose();
    exact.gain = 1;
    this.dress(exact, exact.far);
    if (exact.near?.isObject3D) this.dress(exact, exact.near);
  }
}
