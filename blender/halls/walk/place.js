// Builds one part of the museum from what cook.py wrote. All light is in the
// files: every surface is colour x light, with nothing left to compute per frame.
import * as THREE from 'three';
import { load, texture } from './files.js';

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
  void main() {
    vUv = uv;
    #ifdef LIGHT_IN_VERTEX
      vLight = light.rgb;
    #else
      vLight = light;
    #endif
    #ifdef EXHIBIT
      vAlbedo = vec4(pow(max(albedo.rgb, 1e-4), vec3(2.2)), albedo.a);
    #else
      vAlbedo = vec4(1.0, 1.0, 1.0, 0.0);
    #endif
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }`;
const FRAGMENT = `
  uniform sampler2D map;
  uniform sampler2D lightMap;
  uniform vec3 color;
  uniform float range;
  uniform float gain;
  uniform float emit;
  uniform float screens;
  uniform float opacity;
  uniform float contrast;
  uniform float richness;
  varying vec2 vUv;
  varying vec4 vAlbedo;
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
    vec3 seen = surface * light * gain;
    // A touch of contrast and colour, before the tone curve softens both.
    seen = 0.2 * pow(max(seen, 1e-5) / 0.2, vec3(contrast));
    seen = max(mix(vec3(dot(seen, vec3(0.2126, 0.7152, 0.0722))), seen, richness), 0.0);
    // One bad pixel would blacken every machine lit by a picture of the hall.
    if (!(seen.r + seen.g + seen.b < 1e4)) seen = vec3(0.0);
    gl_FragColor = vec4(seen, opacity);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

// Blender's pictures were judged with a stronger tone curve, which holds white back.
const HOLD = 0.8;
export const gainOf = (spec) => HOLD * 2 ** spec.exposure;
const LOOK = { contrast: { value: 1.16 }, richness: { value: 1.14 } };

function shader(defines, uniforms, opacity = 1) {
  return new THREE.ShaderMaterial({
    defines,
    vertexShader: VERTEX,
    fragmentShader: FRAGMENT,
    side: THREE.DoubleSide,
    transparent: opacity < 1,
    depthWrite: opacity === 1,
    uniforms: {
      map: { value: null }, lightMap: { value: null }, color: { value: new THREE.Color(1, 1, 1) },
      range: { value: 1 }, gain: { value: 1 }, emit: { value: 0 }, screens: { value: 1 },
      opacity: { value: opacity }, ...LOOK, ...uniforms,
    },
  });
}

/** Undo cook.py's 16-bit packing. flip: pictures have their first row at the top. */
function widen(raw, { offset, low, step }, count, flip = false) {
  const width = low.length;
  const packed = new Uint16Array(raw, offset, count * width);
  const out = new Float32Array(packed.length);
  for (let i = 0; i < out.length; i += 1) out[i] = low[i % width] + packed[i] * step[i % width];
  if (flip) for (let i = 1; i < out.length; i += 2) out[i] = 1 - out[i];
  return new THREE.BufferAttribute(out, width);
}

const box = new THREE.BoxGeometry(1.1, 0.7, 0.8);

export async function buildPlace(part) {
  const name = part.file;
  const [spec, raw, lightMap, atlas] = await Promise.all([
    load(`${name}.json`), load(`${name}.bin`, 'binary'),
    texture(`${name}-light.webp`, { srgb: false, repeat: false, mipmaps: false }),
    texture('atlas.webp', { repeat: false }),
  ]);
  const group = new THREE.Group();
  group.position.set(...spec.place.pos);
  group.rotation.y = spec.place.rotY;
  const shared = { range: { value: spec.range }, gain: { value: gainOf(spec) } };

  await Promise.all(spec.meshes.map(async (mesh) => {
    const material = spec.materials[mesh.material];
    const small = mesh.kind === 'small';
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', widen(raw, mesh.position, mesh.vertices));
    geometry.setAttribute('uv', widen(raw, mesh.uv, mesh.vertices, true));
    geometry.setAttribute('light', small
      ? new THREE.BufferAttribute(new Uint8Array(raw, mesh.light, mesh.vertices * 4), 4, true)
      : widen(raw, mesh.light, mesh.vertices, true));
    const Index = mesh.vertices < 65536 ? Uint16Array : Uint32Array;
    geometry.setIndex(new THREE.BufferAttribute(new Index(raw, mesh.index, mesh.indices), 1));
    const map = material.tex ? await texture(`tex/${material.tex}`) : null;
    const defines = {};
    if (small) defines.LIGHT_IN_VERTEX = '';
    if (map) defines.HAS_MAP = '';
    const built = new THREE.Mesh(geometry, shader(defines, {
      ...shared, map: { value: map }, lightMap: { value: lightMap },
      color: { value: new THREE.Color(material.color) }, emit: { value: material.emit },
    }, material.alpha ?? 1));
    built.userData.wall = (material.alpha ?? 1) === 1;
    group.add(built);
  }));

  const exhibitMaterial = shader({ LIGHT_IN_VERTEX: '', HAS_MAP: '', EXHIBIT: '' }, {
    ...shared, map: { value: atlas }, screens: { value: spec.screens },
  });
  const machines = spec.machines.map((baked, i) => {
    const machine = { ...baked, hq: part.machines[i].hq, with: part.machines[i].with };
    const holder = new THREE.Group();
    holder.matrixAutoUpdate = false;
    holder.matrix.fromArray(machine.matrix);
    for (const kind of ['body', 'card']) {
      if (!machine[kind] || (kind === 'body' && machine.hq)) continue;
      const { offset, vertices, triangles, light } = machine[kind];
      const geometry = new THREE.BufferGeometry();
      const packed = new Int16Array(raw, offset, vertices * 4);
      const positions = new Float32Array(vertices * 3);
      for (let i = 0; i < vertices; i += 1) {
        for (let k = 0; k < 3; k += 1) positions[i * 3 + k] = packed[i * 4 + k] / spec.scale;
      }
      let at = offset + vertices * 8;
      geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
      geometry.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(raw, at, vertices * 2), 2, true));
      at += vertices * 4;
      geometry.setAttribute('albedo', new THREE.BufferAttribute(new Uint8Array(raw, at, vertices * 4), 4, true));
      at += vertices * 4;
      geometry.setAttribute('light', new THREE.BufferAttribute(new Uint8Array(raw, light, vertices * 4), 4, true));
      geometry.setIndex(new THREE.BufferAttribute(new Uint16Array(raw, at, triangles * 3), 1));
      holder.add(new THREE.Mesh(geometry, exhibitMaterial));
    }
    const target = new THREE.Mesh(box);
    target.visible = false;
    target.position.y = 1.02;
    holder.add(target);
    group.add(holder);
    return { ...machine, holder, target };
  });
  group.updateMatrixWorld(true);
  return { group, machines, spec, walls: group.children.filter((mesh) => mesh.userData.wall) };
}
