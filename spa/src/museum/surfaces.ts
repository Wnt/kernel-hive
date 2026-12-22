import { useEffect, useMemo } from 'react';
import {
  CanvasTexture,
  RepeatWrapping,
  SRGBColorSpace,
  type Texture,
} from 'three';
import { stableVariation, unitVariation } from '../scene/exhibitVariation';

// Textures painted at runtime: everything that carries text, repeats on the
// building's own module, or bakes a room's soft light into a surface.

type Paint = (context: CanvasRenderingContext2D, width: number, height: number) => void;

export function paintTexture(width: number, height: number, paint: Paint): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext('2d');
  if (!context) throw new Error('2d canvas unavailable');
  paint(context, width, height);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

export function usePainted(make: () => CanvasTexture): CanvasTexture {
  // `make` must be stable (module-level or useCallback'd).
  const texture = useMemo(make, [make]);
  useEffect(() => () => texture.dispose(), [texture]);
  return texture;
}

/** A clone of a shared texture that repeats every `metres` over a surface. */
export function useTiled(
  source: Texture,
  size: readonly [number, number],
  metres: number,
  albedo = false,
): Texture {
  const [width, height] = size;
  const texture = useMemo(() => {
    const clone = source.clone();
    clone.wrapS = RepeatWrapping;
    clone.wrapT = RepeatWrapping;
    clone.repeat.set(width / metres, height / metres);
    clone.anisotropy = 8;
    if (albedo) clone.colorSpace = SRGBColorSpace;
    clone.needsUpdate = true;
    return clone;
  }, [albedo, height, metres, source, width]);
  useEffect(() => () => texture.dispose(), [texture]);
  return texture;
}

export const CEILING_MODULE = 2.4;
const CEILING_TILES = 4;

/** 2.4 m square of suspended ceiling: 4 x 4 mineral tiles with one troffer. */
export const ceilingTexture = () => paintTexture(1024, 1024, (context, size) => {
  const tile = size / CEILING_TILES;
  for (let row = 0; row < CEILING_TILES; row += 1) {
    for (let column = 0; column < CEILING_TILES; column += 1) {
      const id = `tile-${row}-${column}`;
      const tone = 196 + stableVariation(id, 3) * 5;
      context.fillStyle = `rgb(${tone}, ${tone}, ${tone - 2})`;
      context.fillRect(column * tile, row * tile, tile, tile);
      for (let speck = 0; speck < 900; speck += 1) {
        const x = column * tile + unitVariation(id, speck * 2 + 11) * tile;
        const y = row * tile + unitVariation(id, speck * 2 + 12) * tile;
        context.fillStyle = `rgba(92, 94, 98, ${0.12 + unitVariation(id, speck + 5000) * 0.3})`;
        context.fillRect(x, y, 1 + speck % 3, 1 + (speck >> 2) % 2);
      }
    }
  }
  // Light spilling onto the tiles around the troffer in the module's middle.
  const glow = context.createRadialGradient(
    size / 2, size / 2, tile * 0.5, size / 2, size / 2, tile * 2,
  );
  glow.addColorStop(0, 'rgba(255, 252, 244, 0.5)');
  glow.addColorStop(0.5, 'rgba(255, 252, 244, 0.12)');
  glow.addColorStop(1, 'rgba(40, 46, 56, 0.16)');
  context.fillStyle = glow;
  context.fillRect(0, 0, size, size);
  for (let line = 0; line <= CEILING_TILES; line += 1) {
    const at = line * tile;
    context.fillStyle = '#8f9296';
    context.fillRect(at - 6, 0, 12, size);
    context.fillRect(0, at - 6, size, 12);
    context.fillStyle = '#dcdedd';
    context.fillRect(at - 4, 0, 8, size);
    context.fillRect(0, at - 4, size, 8);
  }
});

/** Contact shade where a wall meets the floor and the ceiling. */
export const wallShadeTexture = () => paintTexture(4, 256, (context, width, height) => {
  const shade = context.createLinearGradient(0, 0, 0, height);
  shade.addColorStop(0, 'rgba(30, 28, 32, 0.42)');
  shade.addColorStop(0.09, 'rgba(30, 28, 32, 0.14)');
  shade.addColorStop(0.3, 'rgba(30, 28, 32, 0)');
  shade.addColorStop(0.6, 'rgba(30, 28, 32, 0.03)');
  shade.addColorStop(0.9, 'rgba(30, 28, 32, 0.3)');
  shade.addColorStop(1, 'rgba(30, 28, 32, 0.55)');
  context.fillStyle = shade;
  context.fillRect(0, 0, width, height);
});

/** An overcast street seen through net-bright glass: soft and overexposed. */
export const outsideTexture = () => paintTexture(512, 384, (context, width, height) => {
  const sky = context.createLinearGradient(0, 0, 0, height);
  sky.addColorStop(0, '#f7fbff');
  sky.addColorStop(0.55, '#e6eef5');
  sky.addColorStop(1, '#c9d2d8');
  context.fillStyle = sky;
  context.fillRect(0, 0, width, height);
  // Drawn off-canvas so only the blurred shadow lands: canvas filters are not
  // available in every browser, shadows are.
  const soft = (color: string, x: number, y: number, w: number, h: number, blur: number) => {
    context.shadowColor = color;
    context.shadowBlur = blur;
    context.shadowOffsetX = 2000;
    context.fillStyle = '#000';
    context.fillRect(x - 2000, y, w, h);
  };
  soft('rgba(206, 186, 170, 0.85)', -20, 110, 250, 220, 14);
  soft('rgba(222, 215, 203, 0.9)', 240, 80, 300, 250, 14);
  for (let index = 0; index < 7; index += 1) {
    soft('rgba(140, 156, 170, 0.75)', 16 + index * 74, 150, 30, 62, 8);
    soft('rgba(150, 160, 170, 0.6)', 16 + index * 74, 246, 34, 60, 8);
  }
  soft('rgba(150, 156, 160, 0.8)', -20, 330, 560, 80, 10);
  soft('rgba(96, 112, 128, 0.8)', 300, 304, 130, 34, 10);
});

/** The soft shade a room's furniture leaves on its floor. Rectangles are given
 *  in metres from the floor's centre. */
export function floorShade(
  width: number,
  depth: number,
  furniture: ReadonlyArray<{ x: number; z: number; w: number; d: number; strength?: number }>,
) {
  const scale = 48;
  return paintTexture(Math.ceil(width * scale), Math.ceil(depth * scale), (context, w, h) => {
    for (const [x0, y0, x1, y1] of [
      [0, 0, scale * 0.9, 0], [w, 0, w - scale * 0.9, 0],
      [0, 0, 0, scale * 0.9], [0, h, 0, h - scale * 0.9],
    ]) {
      const edge = context.createLinearGradient(x0, y0, x1, y1);
      edge.addColorStop(0, 'rgba(10, 13, 18, 0.5)');
      edge.addColorStop(1, 'rgba(10, 13, 18, 0)');
      context.fillStyle = edge;
      context.fillRect(0, 0, w, h);
    }
    for (const item of furniture) {
      context.shadowColor = `rgba(8, 11, 16, ${item.strength ?? 0.72})`;
      context.shadowBlur = scale * 0.42;
      context.shadowOffsetX = 4000;
      context.fillStyle = '#000';
      context.fillRect(
        (item.x - item.w / 2 + width / 2) * scale - 4000,
        (item.z - item.d / 2 + depth / 2) * scale,
        item.w * scale,
        item.d * scale,
      );
    }
  });
}
