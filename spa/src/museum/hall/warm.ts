// The first time a thing is drawn its shaders are compiled and its pictures and
// shapes are sent to the graphics card, which stops the picture for a moment.
// Here that is done ahead, a little in each frame.
import {
  Mesh, MeshBasicMaterial, ShaderMaterial, WebGLRenderTarget,
  type Material, type Object3D, type PerspectiveCamera, type Scene, type Texture, type WebGLRenderer,
} from 'three';
import { keepOnCard, LEAN } from './lean';

const AT_ONCE_MS = 4;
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

/** developed: the hall is drawn on a picture that goes through the darkroom first. */
export async function warm(root: Object3D, scene: Scene, renderer: WebGLRenderer, camera: PerspectiveCamera, developed: boolean, stopped: () => boolean) {
  root.updateMatrixWorld(true);
  const meshes: Mesh[] = [];
  root.traverse((part) => { if (part instanceof Mesh && part.visible) meshes.push(part); });
  const point = new WebGLRenderTarget(1, 1);
  // Shaders differ by what they draw on: the page itself, or a picture still to be developed (picture.ts).
  const before = renderer.getRenderTarget();
  if (developed) renderer.setRenderTarget(point);
  renderer.compile(root, camera, scene);
  renderer.setRenderTarget(before);
  // Not compileAsync: it throws in a timer and never ends when the hall closes meanwhile.
  const programs = () => renderer.info.programs as unknown as { isReady: () => boolean }[];
  while (!stopped() && !programs().every((program) => program.isReady())) await next();
  const plain = new MeshBasicMaterial();
  const work = [
    ...[...new Set(meshes.flatMap((mesh) => [mesh.material].flat().flatMap(texturesOf)))]
      .map((texture) => () => renderer.initTexture(texture)),
    ...meshes.map((mesh) => () => {
      // Any material will do to send a shape; the plainest is the quickest.
      const [{ material, frustumCulled }, target] = [mesh, renderer.getRenderTarget()];
      Object.assign(mesh, { material: plain, frustumCulled: false });
      renderer.setRenderTarget(point);
      renderer.render(mesh, camera);
      renderer.setRenderTarget(target);
      Object.assign(mesh, { material, frustumCulled });
    }),
  ];
  let began = performance.now();
  for (const one of work) {
    if (stopped()) break;
    one();
    if (performance.now() - began > AT_ONCE_MS) {
      await next();
      began = performance.now();
    }
  }
  if (LEAN && !stopped()) keepOnCard(root, renderer);
  point.dispose();
  plain.dispose();
}
