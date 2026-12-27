// Sends a picture to the graphics card in pieces. A large one at once would stop the
// page for a tenth of a second and more, which one sees while walking.
import { SRGBColorSpace, Texture, type WebGLRenderer } from 'three';
import { LEAN } from './lean';
import { inLine } from './turns';

const PIECE = [2048, 256];
/** Pictures up to this many pixels go at once. */
const SMALL = 1024 * 512;

/** The corners of the pieces of a picture: left, top, right, bottom. */
export function piecesOf(width: number, height: number): [number, number, number, number][] {
  const pieces: [number, number, number, number][] = [];
  for (let y = 0; y < height; y += PIECE[1]) {
    for (let x = 0; x < width; x += PIECE[0]) pieces.push([x, y, Math.min(width, x + PIECE[0]), Math.min(height, y + PIECE[1])]);
  }
  return pieces;
}

const PASS = [`#version 300 es
  void main() { gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0); }`, `#version 300 es
  precision highp float;
  precision highp sampler2D;
  uniform sampler2D raw;
  out vec4 seen;
  void main() {
    vec4 s = texelFetch(raw, ivec2(gl_FragCoord.xy), 0);
    seen = vec4(mix(s.rgb / 12.92, pow((s.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, s.rgb)), s.a);
  }`];

/** Textures of one image that are alike in all this are one and the same on the graphics card. */
const kindOf = (texture: Texture) => [
  texture.wrapS, texture.wrapT, texture.magFilter, texture.minFilter, texture.anisotropy, texture.internalFormat, texture.format,
  texture.type, texture.generateMipmaps, texture.premultiplyAlpha, texture.flipY, texture.unpackAlignment, texture.colorSpace,
].join();

interface Known { __webglTexture: WebGLTexture; __version?: number }

/** One for each graphics context. */
export class Uploads {
  /** Pictures on their way, for others that need them too. */
  private coming = new Map<Texture, Promise<void>>();
  /** By image and kind, those sent in pieces or on their way: whether all of it got there. */
  private sent = new WeakMap<Texture['source'], Map<string, Promise<boolean>>>();
  private pass: { program: WebGLProgram; shape: WebGLVertexArrayObject } | null = null;

  constructor(private renderer: WebGLRenderer) {}

  private known(texture: Texture) { return this.renderer.properties.get(texture) as Known; }

  /** `stopped`: nobody needs it any more. `waited`: a visitor waits for it. */
  send(texture: Texture, stopped: () => boolean, waited = false): Promise<void> {
    const known = this.coming.get(texture);
    if (known) return known;
    const { renderer } = this;
    const image = texture.image as unknown;
    // One that lets go of its image once it is sent has to go whole, and a phone has no room for a second copy.
    if (LEAN || !(image instanceof ImageBitmap) || image.width * image.height <= SMALL || texture.onUpdate || texture.flipY
      || this.known(texture).__version === texture.version) return inLine(() => { if (!stopped()) renderer.initTexture(texture); }, false, waited);
    const coming = this.once(texture, image, stopped, waited).finally(() => this.coming.delete(texture));
    this.coming.set(texture, coming);
    return coming;
  }

  /** The parts of a machine are many textures of few images: each image goes over once. */
  private async once(texture: Texture, image: ImageBitmap, stopped: () => boolean, waited: boolean) {
    const [{ source }, kind] = [texture, kindOf(texture)];
    const kinds = this.sent.get(source) ?? new Map<string, Promise<boolean>>();
    this.sent.set(source, kinds);
    for (let other = kinds.get(kind); other; other = kinds.get(kind)) {
      if (await other) {
        // three.js finds it on the card.
        await inLine(() => { if (!stopped()) this.renderer.initTexture(texture); }, false, waited);
        return;
      }
      if (kinds.get(kind) === other) kinds.delete(kind); // nobody waited for the rest of it
    }
    const sending = this.inPieces(texture, image, stopped, waited);
    kinds.set(kind, sending.catch(() => false));
    await sending;
  }

  /** Makes a picture's place on the card, with nothing in it yet. */
  private reserve(texture: Texture) {
    texture.source.dataReady = false;
    this.renderer.initTexture(texture);
    texture.source.dataReady = true;
  }

  private async inPieces(texture: Texture, image: ImageBitmap, stopped: () => boolean, waited: boolean) {
    const colours = texture.colorSpace === SRGBColorSpace;
    // Chrome on a Mac takes eight times as long for a picture in sRGB. It goes over as plain numbers,
    // and the card itself writes them into the picture; not a bit of it differs.
    const raw = colours ? new Texture(image) : texture;
    const { generateMipmaps } = texture;
    if (colours) Object.assign(raw, { generateMipmaps: false, flipY: false, version: 1 });
    try {
      await inLine(() => this.reserve(raw), false, waited);
      for (const [left, top, right, bottom] of piecesOf(image.width, image.height)) {
        await inLine(() => {
          if (stopped()) return;
          this.piece(raw, image, [left, top, right, bottom]);
        }, true, waited);
        if (stopped()) return false;
      }
      let whole = false;
      await inLine(() => {
        if (stopped()) return;
        whole = true;
        if (colours) {
          this.reserve(texture);
          this.write(raw, texture, image);
        }
        // The smaller copies are made from the whole picture.
        if (generateMipmaps) this.renderer.getContext().generateMipmap(this.bind(texture));
      }, true, waited);
      return whole;
    } finally {
      if (colours) raw.dispose();
    }
  }

  private bind(texture: Texture) {
    const { TEXTURE_2D, TEXTURE0 } = this.renderer.getContext();
    this.renderer.state.activeTexture(TEXTURE0);
    this.renderer.state.bindTexture(TEXTURE_2D, this.known(texture).__webglTexture);
    return TEXTURE_2D;
  }

  /** As copyTextureToTexture, which asks the card for its settings each time and waits for the answer. */
  private piece(texture: Texture, image: ImageBitmap, [left, top, right, bottom]: [number, number, number, number]) {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    const { state } = this.renderer;
    const to = this.bind(texture);
    state.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    state.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    state.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    const part = (row: number, x: number, y: number) => {
      state.pixelStorei(gl.UNPACK_ROW_LENGTH, row);
      state.pixelStorei(gl.UNPACK_SKIP_PIXELS, x);
      state.pixelStorei(gl.UNPACK_SKIP_ROWS, y);
    };
    part(image.width, left, top);
    gl.texSubImage2D(to, 0, left, top, right - left, bottom - top, gl.RGBA, gl.UNSIGNED_BYTE, image);
    part(0, 0, 0);
  }

  /** Makes the card ready to write pictures, which stops the page for a moment. */
  prepare() {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    const [one, frame] = [gl.createTexture(), gl.createFramebuffer()];
    this.pass ??= this.makePass(gl);
    gl.bindTexture(gl.TEXTURE_2D, one);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.SRGB8_ALPHA8, 1, 1);
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, one, 0);
    gl.useProgram(this.pass.program);
    gl.bindVertexArray(this.pass.shape);
    gl.bindTexture(gl.TEXTURE_2D, null);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.deleteFramebuffer(frame);
    gl.deleteTexture(one);
    this.renderer.resetState();
  }

  private write(raw: Texture, texture: Texture, { width, height }: ImageBitmap) {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    this.pass ??= this.makePass(gl);
    const [to, frame] = [this.known(texture).__webglTexture, gl.createFramebuffer()];
    for (const what of [gl.BLEND, gl.CULL_FACE, gl.DEPTH_TEST, gl.SCISSOR_TEST, gl.STENCIL_TEST]) gl.disable(what);
    gl.colorMask(true, true, true, true);
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, to, 0);
    gl.viewport(0, 0, width, height);
    gl.useProgram(this.pass.program);
    gl.bindVertexArray(this.pass.shape);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.known(raw).__webglTexture);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.deleteFramebuffer(frame);
    // three.js does not know what was bound here.
    this.renderer.resetState();
  }

  private makePass(gl: WebGL2RenderingContext) {
    const program = gl.createProgram();
    [gl.VERTEX_SHADER, gl.FRAGMENT_SHADER].forEach((kind, i) => {
      const shader = gl.createShader(kind)!;
      gl.shaderSource(shader, PASS[i]);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
      gl.deleteShader(shader);
    });
    gl.linkProgram(program);
    return { program, shape: gl.createVertexArray() };
  }
}
