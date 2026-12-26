// What a picture of the hall is drawn on before it is developed (picture.ts).
import { DepthTexture, HalfFloatType, LinearMipmapLinearFilter, UnsignedIntType, Vector2, WebGLRenderTarget } from 'three';

/** The glow is gathered from copies of the picture, each half as large as the last. */
export const COPIES = 5;

export class Film {
  readonly size = new Vector2();
  readonly drawn = new WebGLRenderTarget(1, 1, { type: HalfFloatType, samples: 4, depthTexture: new DepthTexture(1, 1, UnsignedIntType) });
  readonly floor = new WebGLRenderTarget(1, 1, { type: HalfFloatType, generateMipmaps: true, minFilter: LinearMipmapLinearFilter });
  readonly air = new WebGLRenderTarget(1, 1, { type: HalfFloatType, depthBuffer: false });
  readonly copies = Array.from({ length: COPIES }, () => new WebGLRenderTarget(1, 1, { type: HalfFloatType, depthBuffer: false }));

  /** `samples`: looks at each point, for smooth edges. */
  resize(x: number, y: number, samples: number) {
    if (this.size.x === x && this.size.y === y && this.drawn.samples === samples) return;
    this.size.set(x, y);
    const part = (share: number): [number, number] => [Math.max(1, Math.round(x * share)), Math.max(1, Math.round(y * share))];
    this.drawn.setSize(x, y);
    this.drawn.samples = samples;
    this.drawn.dispose();
    this.floor.setSize(...part(0.5));
    this.air.setSize(...part(0.5));
    this.copies.forEach((copy, i) => copy.setSize(...part(0.5 ** (i + 1))));
  }

  dispose() {
    for (const target of [this.drawn, this.floor, this.air, ...this.copies]) {
      target.depthTexture?.dispose();
      target.dispose();
    }
  }
}
