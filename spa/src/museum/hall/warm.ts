// The first time a thing is drawn its shaders are compiled and its pictures and
// shapes are sent to the graphics card, which stops the picture for a moment.
// Here that is done ahead, a little in each frame.
import {
  HalfFloatType, Mesh, ShaderMaterial, WebGLRenderTarget,
  type Material, type Object3D, type PerspectiveCamera, type Scene, type Texture, type WebGLRenderer,
} from 'three';
import { keepOnCard, LEAN } from './lean';
import { inLine } from './turns';
import { Uploads } from './upload';

const next = () => new Promise((resolve) => { setTimeout(resolve, 12); }); // also in a hidden tab

function texturesOf(material: Material): Texture[] {
  const values = material instanceof ShaderMaterial
    ? Object.values(material.uniforms).map(({ value }) => value as unknown) : Object.values(material) as unknown[];
  return values.filter((value): value is Texture => {
    const texture = value as Texture | null;
    // What was drawn by the card itself is there already.
    return Boolean(texture?.isTexture && texture.image) && !(texture as Texture & { isRenderTargetTexture?: boolean }).isRenderTargetTexture;
  });
}

/** Shaders that stay for good. */
const kept = new WeakSet<object>();
const uploads = new WeakMap<WebGLRenderer, Uploads>();
function uploadsOf(renderer: WebGLRenderer) {
  const made = uploads.get(renderer) ?? new Uploads(renderer);
  uploads.set(renderer, made);
  return made;
}

/** developed: the hall is drawn on a picture that goes through the darkroom first. `atOnce`: nothing is on the
 *  screen yet that could stop. `waited`: a visitor asked for it, and it goes before the rest. */
export async function warm(
  root: Object3D, scene: Scene, renderer: WebGLRenderer, camera: PerspectiveCamera, developed: boolean, stopped: () => boolean, atOnce = false, waited = false,
) {
  root.updateMatrixWorld(true);
  const meshes: Mesh[] = [];
  root.traverse((part) => { if (part instanceof Mesh && part.visible) meshes.push(part); });
  // As film.ts has it: what the card prepares for a drawing depends on what it is drawn on.
  const point = new WebGLRenderTarget(1, 1, developed ? { type: HalfFloatType, samples: 4 } : {});
  // Shaders differ by what they draw on: the page itself, or a picture still to be developed (picture.ts).
  const before = renderer.getRenderTarget();
  if (developed) renderer.setRenderTarget(point);
  renderer.compile(root, camera, scene);
  renderer.setRenderTarget(before);
  // Not compileAsync: it throws in a timer and never ends when the hall closes meanwhile.
  const programs = () => renderer.info.programs as unknown as { isReady: () => boolean; usedTimes: number }[];
  while (!stopped() && !programs().every((program) => program.isReady())) await next();
  // A shader goes with the last thing drawn by it, and to make it again stops the page. There are some sixty.
  if (!LEAN) for (const program of programs()) if (!kept.has(program)) { kept.add(program); program.usedTimes += 1; }
  const draw = (mesh: Mesh) => {
    const [{ frustumCulled }, target] = [mesh, renderer.getRenderTarget()];
    mesh.frustumCulled = false;
    if (developed) renderer.setRenderTarget(point);
    renderer.render(mesh, camera);
    renderer.setRenderTarget(target);
    mesh.frustumCulled = frustumCulled;
  };
  const textures = [...new Set(meshes.flatMap((mesh) => [mesh.material].flat().flatMap(texturesOf)))];
  if (atOnce) {
    if (!LEAN) uploadsOf(renderer).prepare();
    for (const texture of textures) renderer.initTexture(texture);
    for (const mesh of meshes) draw(mesh);
  } else {
    for (const texture of textures) if (!stopped()) await uploadsOf(renderer).send(texture, stopped, waited);
    for (const mesh of meshes) if (!stopped()) await inLine(() => { if (!stopped()) draw(mesh); }, false, waited);
  }
  if (LEAN && !stopped()) keepOnCard(root, renderer);
  point.dispose();
}
