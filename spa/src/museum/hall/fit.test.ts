import { MeshStandardMaterial, Texture, type WebGLProgramParametersWithUniforms, type WebGLRenderer } from 'three';
import { describe, expect, it } from 'vitest';
import { darkOutside, partOn, sizeOf } from './fit';

const picture = (width: number, height: number) => new Texture({ width, height } as HTMLCanvasElement);

describe('the part of a picture that fills the glass', () => {
  it('leaves bars above and below a wide desktop on a tube', () => {
    const [left, top, width, height] = partOn('winxp', picture(1680, 1050));
    expect([left, width]).toEqual([0, 1]);
    expect(height).toBeCloseTo(1.2);
    expect(top).toBeCloseTo(-0.1);
  });

  it('leaves bars beside an old desktop on a wide screen', () => {
    const [left, top, width, height] = partOn('sculpt', picture(1024, 768));
    expect([top, height]).toEqual([0, 1]);
    expect(width).toBeCloseTo(4 / 3);
    expect(left).toBeCloseTo(-1 / 6);
  });

  it('knows a video by the size of its picture, not of its element', () => {
    const video = new Texture({ width: 0, height: 0, videoWidth: 1024, videoHeight: 768 } as HTMLVideoElement);
    expect(sizeOf(video)).toEqual([1024, 768]);
  });

  it('spreads every other picture over the whole glass', () => {
    expect(partOn('freedos', picture(720, 400))).toEqual([0, 0, 1, 1]);
    expect(partOn('winxp', picture(1024, 768))).toEqual([0, 0, 1, 1]);
    expect(partOn('macosx', picture(1680, 1050))).toEqual([0, 0, 1, 1]); // the Cinema HD Display is as wide
    expect(partOn('winxp', null)).toEqual([0, 0, 1, 1]);
  });

  it('shows the Macintosh\'s own 512 by 342 dots, without the bars they are sent between', () => {
    const [left, top, width, height] = partOn('macsys1', picture(1024, 768));
    expect([left, width]).toEqual([0, 1]);
    expect(top * 768).toBeCloseTo(42, 0);
    expect((width * 1024) / (height * 768)).toBeCloseTo(512 / 342, 2);
  });

  it('leaves the same narrow rim on all four sides of GEOS', () => {
    // The desktop in the station's picture of 768 by 544: columns 64 to 704, rows 70 to 470.
    const [left, top, width, height] = partOn('c64', picture(768, 544));
    const rims = [(64 / 768 - left) / width, (left + width - 704 / 768) / width, (70 / 544 - top) / height, (top + height - 470 / 544) / height];
    for (const rim of rims) { expect(rim).toBeGreaterThan(0.03); expect(rim).toBeLessThan(0.05); }
  });
});

describe('how a picture is drawn into the glass', () => {
  const lit = (id: string) => {
    const material = new MeshStandardMaterial();
    const shader = { fragmentShader: '#include <emissivemap_fragment>' } as WebGLProgramParametersWithUniforms;
    darkOutside(material, id);
    material.onBeforeCompile(shader, null as unknown as WebGLRenderer);
    return { text: shader.fragmentShader, key: material.customProgramCacheKey() };
  };

  it('lies on each tube by itself, and on no other machine', () => {
    const [pair, one] = [lit('cdc6600'), lit('freedos')];
    expect(pair.text).toContain('texture2D( emissiveMap, pairUv )');
    expect(pair.text).not.toContain('#include');
    expect(one.text).not.toContain('pairUv');
    expect(pair.key).not.toBe(one.key);
  });

  it('darkens the thin lines of the Star, and nobody else\'s', () => {
    const [star, one] = [lit('star'), lit('freedos')];
    expect(star.text).toContain('emissive * pow(emissiveColor.rgb, vec3(2.50))');
    expect(one.text).not.toContain('emissive * pow(');
    expect(star.key).not.toBe(one.key);
  });

  it('darkens on a coloured screen only what is darker than a light grey around it', () => {
    const [indigo2, star, dotted] = [lit('indigo2'), lit('star'), lit('datarover')];
    expect(indigo2.text).toContain('* onGrey *');
    expect(indigo2.text).not.toContain('emissive * pow(');
    for (const { text, key } of [star, dotted]) {
      expect(text).not.toContain('onGrey');
      expect(key).not.toBe(indigo2.key);
    }
  });

  it('keeps the corners of the raster inside the glass', () => {
    const share = Number(/\) - 0\.5\) \/ ([\d.]+)/.exec(lit('cdc6600').text)![1]);
    // blender/hq/machines/cdc6600/console.py: a picture 270 mm wide behind an opening of 132 mm radius;
    // scripts/cdc/window_tubes.c: the raster is 0.96 of its half of the picture.
    const corner = (270 * share * 0.96 * Math.SQRT2) / 2;
    expect(corner).toBeLessThan(132);
    expect(corner).toBeGreaterThan(128);
  });
});

describe('a picture that shares its window with others', () => {
  it('ends at its own edge on the glass, not at that of the window', () => {
    const material = new MeshStandardMaterial();
    const shader = { fragmentShader: '#include <emissivemap_fragment>' } as WebGLProgramParametersWithUniforms;
    darkOutside(material, 'pdp7', partOn('pdp7', picture(1920, 1080)));
    material.onBeforeCompile(shader, null as unknown as WebGLRenderer);
    expect(shader.fragmentShader).toContain('(vEmissiveMapUv - vec2(0.44062, 0.00556)) / vec2(0.55625, 0.98889)');
    expect(material.customProgramCacheKey()).not.toBe('dark outside');
  });
});
