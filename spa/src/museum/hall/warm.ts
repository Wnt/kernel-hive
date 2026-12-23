// The first time a thing is drawn its pictures and shapes are sent to the
// graphics card, which stops the picture for a moment. Here that is done ahead,
// a little in each frame, into a single point nobody sees.
import { Mesh, WebGLRenderTarget, type Object3D, type PerspectiveCamera, type WebGLRenderer } from 'three';

const AT_ONCE_MS = 4;
const frame = () => new Promise(requestAnimationFrame);

export async function warm(root: Object3D, renderer: WebGLRenderer, camera: PerspectiveCamera, stopped: () => boolean) {
  const point = new WebGLRenderTarget(1, 1);
  const meshes: Mesh[] = [];
  root.updateMatrixWorld(true);
  root.traverse((part) => { if (part instanceof Mesh && part.visible) meshes.push(part); });
  let began = 0;
  for (const mesh of meshes) {
    if (performance.now() - began > AT_ONCE_MS) {
      await frame();
      began = performance.now();
    }
    if (stopped()) break;
    const { frustumCulled } = mesh;
    mesh.frustumCulled = false;
    renderer.setRenderTarget(point);
    renderer.render(mesh, camera);
    renderer.setRenderTarget(null);
    mesh.frustumCulled = frustumCulled;
  }
  point.dispose();
}
