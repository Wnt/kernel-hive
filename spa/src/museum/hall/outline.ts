// A line round the thing the visitor is looking at. Its shape is drawn white on
// black, and every point of the picture near that white but outside it is inked.
import {
  Color, DoubleSide, Mesh, MeshBasicMaterial, OrthographicCamera, PlaneGeometry, ShaderMaterial, Vector2,
  WebGLRenderTarget, type Object3D, type PerspectiveCamera, type Scene, type WebGLRenderer,
} from 'three';

const LAYER = 1;

export class Outline {
  private things: Object3D[] = [];
  private mask = new WebGLRenderTarget(1, 1, { depthBuffer: false });
  private white = new MeshBasicMaterial({ color: '#fff', side: DoubleSide });
  private ink = new ShaderMaterial({
    transparent: true,
    depthTest: false,
    depthWrite: false,
    uniforms: {
      mask: { value: this.mask.texture }, texel: { value: new Vector2() }, color: { value: new Color('#c8201a') },
    },
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `
      uniform sampler2D mask;
      uniform vec2 texel;
      uniform vec3 color;
      varying vec2 vUv;
      float ring(float radius) {
        float most = 0.0;
        for (int i = 0; i < 12; i++) {
          float a = float(i) * 0.5236;
          most = max(most, texture2D(mask, vUv + vec2(cos(a), sin(a)) * radius * texel).r);
        }
        return most;
      }
      void main() {
        float outside = 1.0 - texture2D(mask, vUv).r;
        float white = ring(1.6);
        float inked = ring(4.0);
        gl_FragColor = vec4(mix(color, vec3(1.0), white), max(white, inked) * outside);
        #include <colorspace_fragment>
      }`,
  });
  private sheet = new Mesh(new PlaneGeometry(2, 2), this.ink);
  private flat = new OrthographicCamera();

  constructor() { this.sheet.frustumCulled = false; }

  /** Things are marked anew each time, as a machine's near model may have come meanwhile. */
  set(things: Object3D[]) {
    for (const thing of this.things) thing.traverse((part) => part.layers.disable(LAYER));
    this.things = things;
  }

  draw(renderer: WebGLRenderer, scene: Scene, camera: PerspectiveCamera) {
    if (!this.things.length) return;
    for (const thing of this.things) thing.traverse((part) => part.layers.enable(LAYER));
    const size = renderer.getSize(new Vector2());
    const scale = Math.min(1.5, renderer.getPixelRatio());
    this.mask.setSize(Math.round(size.x * scale), Math.round(size.y * scale));
    (this.ink.uniforms.texel.value as Vector2).set(1 / size.x, 1 / size.y);
    renderer.setRenderTarget(this.mask);
    renderer.setClearColor(0x000000, 0);
    camera.layers.set(LAYER);
    scene.overrideMaterial = this.white;
    renderer.render(scene, camera);
    scene.overrideMaterial = null;
    camera.layers.set(0);
    renderer.setRenderTarget(null);
    renderer.autoClear = false;
    renderer.render(this.sheet, this.flat);
    renderer.autoClear = true;
  }

  dispose() {
    this.sheet.geometry.dispose();
    this.mask.dispose();
    this.white.dispose();
    this.ink.dispose();
  }
}
