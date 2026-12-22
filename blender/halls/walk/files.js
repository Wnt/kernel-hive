import * as THREE from 'three';

const files = new Map();
let onBytes = () => {};
export const reportBytes = (listener) => { onBytes = listener; };

/** Fetch once, and count what has arrived for the progress line. */
export function load(name, kind = 'json') {
  if (!files.has(name)) {
    const coming = (async () => {
      const response = await fetch(name);
      if (!response.ok) throw new Error(`${name}: ${response.status}`);
      const reader = response.body.getReader();
      const parts = [];
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        onBytes(value.length);
      }
      const blob = new Blob(parts);
      if (kind === 'json') return JSON.parse(await blob.text());
      if (kind === 'binary') return blob.arrayBuffer();
      return createImageBitmap(blob, { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    })();
    files.set(name, coming);
    coming.catch(() => files.delete(name)); // so that it can be tried again
  }
  return files.get(name);
}

const textures = new Map();
export function texture(name, { srgb = true, repeat = true, mipmaps = true } = {}) {
  if (!textures.has(name)) {
    const coming = (async () => {
      const made = new THREE.Texture(await load(name, 'image'));
      made.flipY = false; // ImageBitmaps ignore it; uvs are turned instead
      if (srgb) made.colorSpace = THREE.SRGBColorSpace;
      if (repeat) made.wrapS = made.wrapT = THREE.RepeatWrapping;
      made.generateMipmaps = mipmaps;
      if (!mipmaps) made.minFilter = THREE.LinearFilter;
      made.anisotropy = 8;
      made.needsUpdate = true;
      return made;
    })();
    textures.set(name, coming);
    coming.catch(() => textures.delete(name));
  }
  return textures.get(name);
}
