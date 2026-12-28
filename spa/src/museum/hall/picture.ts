// From the drawn hall to the picture on the page, as a camera would take it: the
// floor's mirror before it, then sunbeams in the air, the glow of what is brighter
// than white, darker corners and the tone curve. A phone goes without all this. A computer that
// is too slow for it draws fewer points while something moves (pace.ts).
import {
  AddEquation, Box3, CustomBlending, DepthTexture, Matrix4, Mesh, MeshBasicMaterial, OneFactor,
  NormalBlending, OneMinusSrcAlphaFactor, OrthographicCamera, PerspectiveCamera, PlaneGeometry, ShaderMaterial, SrcAlphaFactor,
  UnsignedIntType, Vector2, Vector3, WebGLRenderTarget, ZeroFactor,
  type BufferGeometry, type IUniform, type Material, type Object3D, type Scene, type Texture, type WebGLRenderer,
} from 'three';
import { CardClock } from './clock';
import { COPIES, Film } from './film';
import { PLAIN } from './lean';
import { Pace, type Fineness } from './pace';
import type { Place } from './place';
import { atWork } from './turns';
import { floorInSight, MIRROR, mirroringFloors, underFloor } from './shine';

/** Height of what the floor mirrors: above the carpets, which lie on it. */
const ABOVE = 0.02;
const SUN_MAP = 2048;
/** Milliseconds after the last motion until the picture is as sharp as it gets. */
const RESTS_MS = 120;

const FULL = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const pass = (fragmentShader: string, uniforms: Record<string, IUniform>, more = {}) => new ShaderMaterial({
  vertexShader: FULL, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...more,
});

const BEAMS = `
  uniform sampler2D depth;
  uniform sampler2D shade;
  uniform mat4 unproject;
  uniform mat4 toSun;
  uniform vec3 eye;
  uniform vec3 dome;
  varying vec2 vUv;
  void main() {
    vec4 end = unproject * vec4(vUv * 2.0 - 1.0, texture2D(depth, vUv).r * 2.0 - 1.0, 1.0);
    vec3 way = end.xyz / end.w - eye;
    float far = length(way);
    way /= far;
    // Only the air inside the hall: the dome taken as half an egg.
    vec3 a = way / dome;
    vec3 b = eye / dome;
    float half_ = dot(a, b);
    float inside = half_ * half_ - dot(a, a) * (dot(b, b) - 1.0);
    gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0);
    if (inside <= 0.0) return;
    float near = max(0.0, (-half_ - sqrt(inside)) / dot(a, a));
    far = min(far, (-half_ + sqrt(inside)) / dot(a, a));
    if (far <= near) return;
    float noise = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    float step_ = (far - near) / float(STEPS);
    float lit = 0.0;
    for (int i = 0; i < STEPS; i++) {
      vec4 at = toSun * vec4(eye + way * (near + (float(i) + noise) * step_), 1.0);
      vec3 seen = at.xyz * 0.5 + 0.5;
      lit += step(seen.z - 0.002, texture2D(shade, seen.xy).r);
    }
    gl_FragColor.r = lit * step_;
  }`;

const SMALLER = `
  uniform sampler2D from;
  uniform vec2 texel;
  uniform float only;
  varying vec2 vUv;
  void main() {
    vec3 sum = vec3(0.0);
    for (int i = 0; i < 4; i++) {
      vec3 seen = texture2D(from, vUv + texel * vec2(i < 2 ? -1.0 : 1.0, i % 2 == 0 ? -1.0 : 1.0)).rgb;
      // A single broken pixel would grow over the whole picture.
      if (!(seen.r + seen.g + seen.b < 1e5)) seen = vec3(0.0);
      // One very bright point would flicker as it passes from pixel to pixel.
      float most = max(seen.r, max(seen.g, seen.b));
      if (only > 0.0) seen *= max(0.0, most - only) / max(most, 1e-4) / (1.0 + 0.15 * most);
      sum += seen;
    }
    gl_FragColor = vec4(sum * 0.25, 1.0);
  }`;

const LARGER = `
  uniform sampler2D from;
  uniform vec2 texel;
  varying vec2 vUv;
  void main() {
    vec3 sum = texture2D(from, vUv).rgb * 4.0;
    for (int i = 0; i < 4; i++) {
      vec2 way = i == 0 ? vec2(1.0, 0.0) : i == 1 ? vec2(0.0, 1.0) : i == 2 ? vec2(1.0, 1.0) : vec2(1.0, -1.0);
      float share = i < 2 ? 2.0 : 1.0;
      sum += share * (texture2D(from, vUv + way * texel).rgb + texture2D(from, vUv - way * texel).rgb);
    }
    gl_FragColor = vec4(sum / 16.0, 1.0);
  }`;

const DEVELOP = `
  uniform sampler2D drawn;
  uniform sampler2D glow;
  uniform sampler2D beams;
  uniform vec2 beamTexel;
  uniform vec3 sun;
  uniform float glowing;
  uniform float corners;
  varying vec2 vUv;
  void main() {
    vec4 found = texture2D(drawn, vUv);
    vec3 seen = found.rgb;
    // Nine looks at every point for nothing would take a slow card a tenth of its time.
    if (sun.r > 0.0) {
      float air = 0.0;
      for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) air += textureLod(beams, vUv + vec2(x, y) * 1.3 * beamTexel, 0.0).r;
      seen += sun * air / 9.0;
    }
    if (glowing > 0.0) seen += textureLod(glow, vUv, 0.0).rgb * glowing;
    vec2 out_ = vUv - 0.5;
    seen *= 1.0 - corners * smoothstep(0.1, 0.6, dot(out_, out_) * 1.4);
    gl_FragColor = vec4(seen, 1.0);
    #include <tonemapping_fragment>
    // Paper held before the eye is shown as it is (asItIs).
    gl_FragColor.rgb = mix(min(found.rgb, 1.0), gl_FragColor.rgb, found.a);
    #include <colorspace_fragment>
    // Even walls show steps of colour without a little noise.
    gl_FragColor.rgb += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
  }`;

/** The sun over the entrance hall, as blender/halls/concepts/kaari.py has it. */
const SUN = { way: new Vector3(0.42, -1, -0.62).normalize(), color: new Vector3(1, 0.86, 0.66) };

const LOOK = { glow: 0.07, beams: 0.012, corners: 0.2 };

/** Keeps the tone curve and the sunbeams off a see-through thing that is to be read. */
export function asItIs(mesh: Mesh<BufferGeometry, Material>) {
  Object.assign(mesh.material, {
    blendSrc: SrcAlphaFactor, blendDst: OneMinusSrcAlphaFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: OneMinusSrcAlphaFactor,
  });
  // Straight onto the page the hole it leaves would show what lies behind the canvas.
  mesh.onBeforeRender = ({ getRenderTarget }) => { mesh.material.blending = getRenderTarget() ? CustomBlending : NormalBlending; };
}

class Picture {
  /** One for a picture that stands still, and one for a moving one, which may be smaller. */
  private films = { rest: new Film(), motion: new Film() };
  private film = this.films.rest;
  private shade: WebGLRenderTarget | null = null;
  private sheet = new Mesh(new PlaneGeometry(2, 2));
  private flat = new OrthographicCamera();
  private under = new PerspectiveCamera();
  private beams = pass(BEAMS, {
    depth: { value: null }, shade: { value: null }, unproject: { value: new Matrix4() },
    toSun: { value: new Matrix4() }, eye: { value: new Vector3() }, dome: { value: new Vector3(1, 1, 1) },
  }, { defines: { STEPS: 28 } });
  private smaller = pass(SMALLER, { from: { value: null }, texel: { value: new Vector2() }, only: { value: 0 } });
  private larger = pass(LARGER, { from: { value: null }, texel: { value: new Vector2() } }, {
    transparent: true, blending: CustomBlending, blendEquation: AddEquation, blendSrc: OneFactor, blendDst: OneFactor,
  });
  private develop = pass(DEVELOP, {
    drawn: { value: null }, glow: { value: null }, beams: { value: null },
    beamTexel: { value: new Vector2() }, sun: { value: new Vector3() }, glowing: { value: 0 }, corners: { value: 0 },
  }, { toneMapped: true });
  /** 1 while one walks, 0 at a machine, whose screen is to be read. */
  private airy = 1;
  private floors: ReturnType<typeof mirroringFloors> = [];

  /** `plainly` draws the hall with only so much in it as a blurred mirror shows. */
  constructor(private renderer: WebGLRenderer, private plainly: (draw: () => void) => void) {
    this.sheet.frustumCulled = false;
    this.under.matrixAutoUpdate = false;
    this.under.matrixWorldAutoUpdate = false;
  }

  /** Floors that mirror, for which the hall is drawn a second time. */
  lay(walls: Mesh[]) { this.floors.push(...mirroringFloors(walls)); }

  /** Finds out where the sun falls through the dome. Nothing in the hall moves, so once is enough. */
  shine(walls: Mesh[], dome: Vector3, from: Place['spec']['sun']) {
    if (from) {
      SUN.way.fromArray(from.way).normalize();
      SUN.color.fromArray(from.color);
    }
    const { renderer } = this;
    const reach = Math.hypot(dome.x, dome.y) * 1.05;
    const sun = new OrthographicCamera(-reach, reach, reach, -reach, 1, reach * 4);
    sun.position.copy(SUN.way).multiplyScalar(-reach * 2);
    sun.lookAt(0, 0, 0);
    sun.updateMatrixWorld();
    this.shade = new WebGLRenderTarget(SUN_MAP, SUN_MAP, { depthTexture: new DepthTexture(SUN_MAP, SUN_MAP, UnsignedIntType) });
    const plain = new MeshBasicMaterial({ side: 2 });
    const before = renderer.autoClear;
    renderer.setRenderTarget(this.shade);
    renderer.clear();
    renderer.autoClear = false;
    for (const wall of walls) {
      const { material } = wall;
      wall.material = plain;
      renderer.render(wall, sun);
      wall.material = material;
    }
    renderer.autoClear = before;
    renderer.setRenderTarget(null);
    plain.dispose();
    const { uniforms } = this.beams;
    uniforms.shade.value = this.shade.depthTexture;
    (uniforms.toSun.value as Matrix4).multiplyMatrices(sun.projectionMatrix, sun.matrixWorldInverse);
    (uniforms.dome.value as Vector3).copy(dome);
  }

  /** `ratio`: how many points to draw for each of the page's. */
  private load(ratio: number, motion: boolean) {
    const full = this.renderer.getDrawingBufferSize(new Vector2());
    const share = Math.min(1, ratio / this.renderer.getPixelRatio());
    this.film = motion && share < 1 ? this.films.motion : this.films.rest;
    const [x, y] = [Math.round(full.x * share), Math.round(full.y * share)];
    // Four samples for each pixel of a very large picture would be too many, and so they are for
    // one that moves and still has more pixels than the page.
    this.film.resize(x, y, x * y > 5e6 || (this.film === this.films.motion && ratio > 1) ? 2 : 4);
    const { drawn, air, copies, size } = this.film;
    this.beams.uniforms.depth.value = drawn.depthTexture;
    Object.assign(this.develop.uniforms.drawn, { value: drawn.texture });
    Object.assign(this.develop.uniforms.glow, { value: copies[0].texture });
    Object.assign(this.develop.uniforms.beams, { value: air.texture });
    (this.develop.uniforms.beamTexel.value as Vector2).set(1 / air.width, 1 / air.height);
    (MIRROR.screen.value as Vector2).copy(size);
  }

  private run(material: ShaderMaterial, to: WebGLRenderTarget | null) {
    this.sheet.material = material;
    this.renderer.setRenderTarget(to);
    this.renderer.render(this.sheet, this.flat);
  }

  private mirror(scene: Scene, camera: PerspectiveCamera) {
    const { under, renderer } = this;
    const { view, lens } = underFloor(camera.matrixWorldInverse, camera.projectionMatrix, ABOVE);
    under.matrixWorldInverse.copy(view);
    under.matrixWorld.copy(view).invert();
    under.projectionMatrix.copy(lens);
    under.projectionMatrixInverse.copy(lens).invert();
    Object.assign(MIRROR.mirror, { value: null });
    MIRROR.mirrored.value = 0;
    renderer.setRenderTarget(this.film.floor);
    this.plainly(() => renderer.render(scene, under));
    MIRROR.mirror.value = this.film.floor.texture;
    MIRROR.mirrored.value = this.airy;
  }

  /** `outside`: one is where the sun comes in. `still`: one sits at a machine. `motion`: something moves. */
  draw(scene: Scene, camera: PerspectiveCamera, { outside, still, dt, motion, ratio, bare }: {
    outside: boolean; still: boolean; dt: number; motion: boolean;
  } & Fineness) {
    const { renderer } = this;
    this.load(ratio, motion);
    const goal = still || bare ? 0 : 1;
    this.airy += (goal - this.airy) * Math.min(1, dt * 5);
    if (Math.abs(this.airy - goal) < 0.01) this.airy = goal;
    // Only the entrance hall has such a floor: elsewhere it is seldom in the picture.
    const mirrored = this.airy > 0 && floorInSight(this.floors, camera);
    if (mirrored) this.mirror(scene, camera);
    renderer.setRenderTarget(this.film.drawn);
    // Where everything stands was worked out for the mirror just now.
    scene.matrixWorldAutoUpdate = !mirrored;
    renderer.render(scene, camera);
    scene.matrixWorldAutoUpdate = true;
    MIRROR.mirrored.value = 0;
    MIRROR.mirror.value = null;

    const beaming = outside && this.shade && this.airy;
    if (beaming) {
      const { uniforms } = this.beams;
      (uniforms.unproject.value as Matrix4).multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse);
      (uniforms.eye.value as Vector3).setFromMatrixPosition(camera.matrixWorld);
      this.run(this.beams, this.film.air);
    }
    if (this.airy) this.gather();
    const { uniforms } = this.develop;
    (uniforms.sun.value as Vector3).copy(SUN.color).multiplyScalar(beaming ? LOOK.beams * this.airy : 0);
    uniforms.glowing.value = LOOK.glow * this.airy;
    uniforms.corners.value = LOOK.corners * this.airy;
    this.run(this.develop, null);
    return this.airy !== goal;
  }

  /** The glow: what is brighter than white, halved again and again and laid together. */
  private gather() {
    const { drawn, size, copies } = this.film;
    let from: Texture = drawn.texture;
    let [w, h] = [size.x, size.y];
    const by = (material: ShaderMaterial, to: WebGLRenderTarget) => {
      material.uniforms.from.value = from;
      (material.uniforms.texel.value as Vector2).set(1 / w, 1 / h);
      this.run(material, to);
    };
    copies.forEach((copy, i) => {
      this.smaller.uniforms.only.value = i ? 0 : 3;
      by(this.smaller, copy);
      [from, w, h] = [copy.texture, copy.width, copy.height];
    });
    this.renderer.autoClear = false;
    for (let i = COPIES - 2; i >= 0; i -= 1) {
      by(this.larger, copies[i]);
      [from, w, h] = [copies[i].texture, copies[i].width, copies[i].height];
    }
    this.renderer.autoClear = true;
  }

  dispose() {
    for (const film of Object.values(this.films)) film.dispose();
    this.shade?.depthTexture?.dispose();
    this.shade?.dispose();
    for (const material of [this.beams, this.smaller, this.larger, this.develop]) material.dispose();
    this.sheet.geometry.dispose();
  }
}

const tall = (thing: Object3D) => new Box3().setFromObject(thing).max.y;

/** Draws the hall as well as the computer can, and more plainly on a phone. */
export class Darkroom {
  private picture: Picture | null;
  private pace = new Pace();
  private clock: CardClock;
  /** Where the eye was in the last picture, and when it or anything else last moved. */
  private eye = new Matrix4();
  private lens = new Matrix4();
  private movedAt = -Infinity;
  private wasMoving = false;

  constructor(private renderer: WebGLRenderer, plainly: (draw: () => void) => void) {
    const able = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
    this.clock = new CardClock(renderer);
    this.picture = PLAIN || !able ? null : new Picture(renderer, plainly);
  }

  /** Whether things that come now will be drawn on a picture first, which takes other shaders than the page. */
  get develops() { return this.picture !== null; }

  /** A place now stands in the hall. The entrance hall is the one with clear glass in its roof. */
  open({ walls, group, spec }: Pick<Place, 'walls' | 'group' | 'spec'>, sunny: boolean) {
    this.picture?.lay(walls);
    if (!sunny) return;
    const shell = new Box3().setFromObject(group.children.reduce((a, b) => (tall(b) > tall(a) ? b : a)));
    this.picture?.shine(walls, shell.max, spec.sun);
  }

  /** Draws once in each way before anybody sees it: the card gets ready for each kind of drawing the first time. */
  prime(scene: Scene, camera: PerspectiveCamera) {
    for (const ratio of [1, Infinity]) this.picture?.draw(scene, camera, { outside: true, still: false, dt: 0, motion: ratio === 1, ratio, bare: false });
  }

  /** Says whether the next picture will differ although nothing in the hall moves. What only looks different,
   *  such as a lamp or a screen, is not `moving`: the picture would go back and forth between coarse and sharp.
   *  `slight`: a pen moves over a page one reads. Only a slow computer draws that as motion, or the pen would lag. */
  draw(scene: Scene, camera: PerspectiveCamera, { part, still, dt, moving, slight }: {
    part: number; still: boolean; dt: number; moving: boolean; slight: boolean;
  }) {
    const { picture, pace } = this;
    if (picture) {
      const now = performance.now();
      const turned = !this.eye.equals(camera.matrixWorld) || !this.lens.equals(camera.projectionMatrix);
      this.eye.copy(camera.matrixWorld);
      this.lens.copy(camera.projectionMatrix);
      if (moving || turned || (slight && pace.moving.bare)) this.movedAt = now;
      const motion = now - this.movedAt < RESTS_MS;
      pace.on(this.renderer.getPixelRatio());
      if (motion && this.wasMoving) pace.saw(dt, this.clock.last, atWork());
      this.wasMoving = motion;
      // A picture drawn while something moved is drawn once more when it rests.
      const draw = () => picture.draw(scene, camera, { outside: part === 0, still, dt, motion, ...(motion ? pace.moving : pace.resting) });
      return (motion ? this.clock.time(draw) : draw()) || motion;
    }
    this.renderer.render(scene, camera);
    return false;
  }

  dispose() { this.picture?.dispose(); }
}
