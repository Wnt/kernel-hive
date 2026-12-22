// Loads a baked hall and puts it on screen. All light is in the files: every
// surface is colour x light, with nothing left to compute per frame.
import * as THREE from 'three';

const VERTEX = `
  attribute vec4 albedo;
  #ifdef LIGHT_IN_VERTEX
    attribute vec4 light;
    varying vec3 vLight;
  #else
    attribute vec2 light;
    varying vec2 vLight;
  #endif
  varying vec2 vUv;
  varying vec4 vAlbedo;
  varying float vDepth;
  void main() {
    vUv = uv;
    #ifdef LIGHT_IN_VERTEX
      vLight = light.rgb;
    #else
      vLight = light;
    #endif
    #ifdef EXHIBIT
      vAlbedo = vec4(pow(albedo.rgb, vec3(2.2)), albedo.a);
    #else
      vAlbedo = vec4(1.0, 1.0, 1.0, 0.0);
    #endif
    vec4 eye = modelViewMatrix * vec4(position, 1.0);
    vDepth = -eye.z;
    gl_Position = projectionMatrix * eye;
  }`;
const FRAGMENT = `
  uniform sampler2D map;
  uniform sampler2D lightMap;
  uniform vec3 color;
  uniform float range;
  uniform float emit;
  uniform float screens;
  uniform vec3 hazeColor;
  uniform float haze;
  uniform float contrast;
  uniform float richness;
  varying vec2 vUv;
  varying vec4 vAlbedo;
  varying float vDepth;
  #ifdef LIGHT_IN_VERTEX
    varying vec3 vLight;
  #else
    varying vec2 vLight;
  #endif
  void main() {
    vec3 surface = color * vAlbedo.rgb;
    #ifdef HAS_MAP
      surface *= texture2D(map, vUv).rgb;
    #endif
    #ifdef LIGHT_IN_VERTEX
      vec3 light = vLight;
    #else
      vec3 light = texture2D(lightMap, vLight).rgb;
    #endif
    light *= light * range;
    if (emit > 0.0) light = vec3(emit);
    light = mix(light, vec3(screens), step(0.5, vAlbedo.a));
    vec3 seen = surface * light;
    // A touch of contrast and colour, before the tone curve softens both.
    seen = 0.2 * pow(max(seen, 0.0) / 0.2, vec3(contrast));
    seen = max(mix(vec3(dot(seen, vec3(0.2126, 0.7152, 0.0722))), seen, richness), 0.0);
    seen = mix(hazeColor, seen, exp(-haze * vDepth));
    gl_FragColor = vec4(seen, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

const files = new Map();
let onBytes = () => {};
export const reportBytes = (listener) => { onBytes = listener; };

/** Fetch once, and count what has arrived for the progress line. */
export function load(name, kind = 'json') {
  if (!files.has(name)) {
    files.set(name, (async () => {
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
    })());
  }
  return files.get(name);
}

const textures = new Map();
async function texture(name, { srgb = true, repeat = true, mipmaps = true } = {}) {
  if (!textures.has(name)) {
    textures.set(name, (async () => {
      const made = new THREE.Texture(await load(name, 'image'));
      made.flipY = false; // ImageBitmaps ignore it; uvs are turned instead
      if (srgb) made.colorSpace = THREE.SRGBColorSpace;
      if (repeat) made.wrapS = made.wrapT = THREE.RepeatWrapping;
      made.generateMipmaps = mipmaps;
      if (!mipmaps) made.minFilter = THREE.LinearFilter;
      made.anisotropy = 8;
      made.needsUpdate = true;
      return made;
    })());
  }
  return textures.get(name);
}

function shader(defines, uniforms) {
  return new THREE.ShaderMaterial({
    defines,
    vertexShader: VERTEX,
    fragmentShader: FRAGMENT,
    side: THREE.DoubleSide,
    uniforms: {
      map: { value: null }, lightMap: { value: null }, color: { value: new THREE.Color(1, 1, 1) },
      range: { value: 1 }, emit: { value: 0 }, screens: { value: 1 },
      hazeColor: { value: new THREE.Color(0, 0, 0) }, haze: { value: 0 },
      contrast: { value: 1 }, richness: { value: 1 }, ...uniforms,
    },
  });
}

const flipped = (array) => {
  const out = Float32Array.from(array);
  for (let i = 1; i < out.length; i += 2) out[i] = 1 - out[i];
  return out;
};

export async function buildHall(name, look, layout) {
  const [spec, raw, lightMap, index, exhibits, atlas] = await Promise.all([
    load(`${name}.json`), load(`${name}.bin`, 'binary'),
    texture(`${name}-light.webp`, { srgb: false, repeat: false }),
    load('exhibits-index.json'), load('exhibits.bin', 'binary'),
    texture('atlas.webp', { repeat: false }),
  ]);
  const group = new THREE.Group();
  const shared = {
    range: { value: spec.range },
    hazeColor: { value: new THREE.Color(look.haze?.color ?? '#000000') },
    haze: { value: look.haze?.amount ?? 0 },
    contrast: { value: look.contrast ?? 1 },
    richness: { value: look.richness ?? 1 },
  };
  const attribute = (Type, offset, count, size, normalized = false) =>
    new THREE.BufferAttribute(new Type(raw, offset, count * size), size, normalized);

  const walls = [];
  await Promise.all(spec.meshes.map(async (mesh) => {
    const material = spec.materials[mesh.material];
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', attribute(Float32Array, mesh.position, mesh.vertices, 3));
    geometry.setAttribute('uv', new THREE.BufferAttribute(
      flipped(new Float32Array(raw, mesh.uv, mesh.vertices * 2)), 2));
    const small = mesh.kind === 'small';
    geometry.setAttribute('light', small
      ? attribute(Uint8Array, mesh.light, mesh.vertices, 4, true)
      : new THREE.BufferAttribute(flipped(new Float32Array(raw, mesh.light, mesh.vertices * 2)), 2));
    geometry.setIndex(attribute(Uint32Array, mesh.index, mesh.indices, 1));
    const map = material.tex ? await texture(`tex/${material.tex}`) : null;
    const defines = {};
    if (small) defines.LIGHT_IN_VERTEX = '';
    if (map) defines.HAS_MAP = '';
    const built = new THREE.Mesh(geometry, shader(defines, {
      ...shared, map: { value: map }, lightMap: { value: lightMap },
      color: { value: new THREE.Color(material.color) },
      emit: { value: material.emit },
    }));
    walls.push(built);
    group.add(built);
  }));

  const exhibitMaterial = shader({ LIGHT_IN_VERTEX: '', HAS_MAP: '', EXHIBIT: '' }, {
    ...shared, map: { value: atlas }, screens: { value: look.screens },
  });
  const targets = [];
  const hit = new THREE.BoxGeometry(1.1, 0.75, 0.8);
  layout.machines.forEach((machine, order) => {
    const holder = new THREE.Group();
    holder.position.set(...machine.pos);
    holder.rotation.y = machine.rotY;
    for (const [part, light] of Object.entries(spec.exhibitLight[machine.key])) {
      const { offset, vertices, triangles } = index.exhibits[machine.id][part];
      const geometry = new THREE.BufferGeometry();
      const positions = new Float32Array(vertices * 3);
      const packed = new Int16Array(exhibits, offset, vertices * 4);
      for (let i = 0; i < vertices; i += 1) {
        for (let k = 0; k < 3; k += 1) positions[i * 3 + k] = packed[i * 4 + k] / index.scale;
      }
      let at = offset + vertices * 8;
      geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
      geometry.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(exhibits, at, vertices * 2), 2, true));
      at += vertices * 4;
      geometry.setAttribute('albedo', new THREE.BufferAttribute(new Uint8Array(exhibits, at, vertices * 4), 4, true));
      at += vertices * 4;
      geometry.setAttribute('light', attribute(Uint8Array, light, vertices, 4, true));
      geometry.setIndex(new THREE.BufferAttribute(new Uint16Array(exhibits, at, triangles * 3), 1));
      holder.add(new THREE.Mesh(geometry, exhibitMaterial));
    }
    const target = new THREE.Mesh(hit);
    target.visible = false;
    target.position.y = 1.0;
    target.userData.order = order;
    holder.add(target);
    targets.push(target);
    group.add(holder);
  });
  for (const sign of spec.signs) group.add(...drawSign(sign));
  if (look.lawn) { // the baked grass ends; this carries its colour to the horizon
    const lawn = new THREE.Mesh(
      new THREE.PlaneGeometry(500, 500), new THREE.MeshBasicMaterial({ color: look.lawn, toneMapped: false }),
    );
    lawn.rotation.x = -Math.PI / 2;
    lawn.position.y = -layout.slab - 0.06;
    group.add(lawn);
  }
  group.updateMatrixWorld(true);
  return { group, targets, walls, spec };
}

const FONT = '"Familjen Grotesk", "Helvetica Neue", Arial, sans-serif';

function drawSign({ text, style, sub, color = '#ffffff', pos, rotY, size: [width, height] }) {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = Math.round(1024 * height / width);
  const c = canvas.getContext('2d');
  const { width: w, height: h } = canvas;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  const fit = (weight, most, room = 0.9) => {
    let px = most;
    do { c.font = `${weight} ${px}px ${FONT}`; px -= 4; } while (c.measureText(text).width > w * room);
  };
  let strength = 1;
  if (style === 'board') {
    c.fillStyle = '#fbf9f2';
    c.fillRect(0, 0, w, h);
    c.fillStyle = '#231f1a';
    fit(700, h * 0.5);
    c.fillText(text, w / 2, h * 0.44);
    ['#5f9e3f', '#e3b52c', '#dc7a2a', '#c43c36', '#7d4c91', '#3a83b8'].forEach((stripe, i) => {
      c.fillStyle = stripe;
      c.fillRect(w * (0.2 + i * 0.1), h * 0.77, w * 0.1, h * 0.06);
    });
    strength = 1.5;
  } else if (style === 'board-era') {
    c.fillStyle = color;
    c.fillRect(0, 0, w, h);
    c.fillStyle = '#fffdf6';
    fit(700, h * 0.36);
    c.fillText(text, w / 2, h * 0.45);
    c.font = `500 ${h * 0.085}px ${FONT}`;
    c.fillText(sub, w / 2, h * 0.7);
    strength = 0.9;
  } else if (style === 'neon') {
    c.fillStyle = color;
    fit(500, h * 0.52, 0.74);
    c.shadowColor = color;
    for (const blur of [70, 24]) { c.shadowBlur = blur; c.fillText(text, w / 2, h / 2); }
    c.shadowBlur = 0;
    c.fillStyle = '#ffffff';
    c.globalAlpha = 0.45;
    c.fillText(text, w / 2, h / 2);
    strength = 1.7;
  } else {
    c.fillStyle = color;
    fit(700, h * 0.8);
    c.fillText(text, w / 2, h / 2);
    strength = 0.95;
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  const seeThrough = style === 'neon' || style === 'paint';
  const material = new THREE.MeshBasicMaterial({
    map, transparent: seeThrough, depthWrite: !seeThrough,
    color: new THREE.Color(strength, strength, strength),
    blending: style === 'neon' ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, height), material);
  mesh.position.set(...pos);
  mesh.rotation.y = rotY;
  return [mesh];
}
