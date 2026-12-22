import * as THREE from 'three';
import { load, reportBytes } from './files.js';
import { Ground, placed } from './ground.js';
import { Visitor, aim } from './visitor.js';
import { buildPlace, gainOf } from './place.js';
import { ExactModels } from './exact.js';

const $ = (id) => document.getElementById(id);
const canvas = $('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.AgXToneMapping;
const camera = new THREE.PerspectiveCamera(60, 1, 0.05, 250);
const scene = new THREE.Scene();
const sky = new THREE.Mesh(new THREE.SphereGeometry(200, 24, 12), new THREE.MeshBasicMaterial({ side: THREE.BackSide }));
scene.add(sky);

let dirty = true;
const redraw = () => { dirty = true; };
const exact = new ExactModels(renderer, scene, redraw);

let received = 0;
reportBytes((bytes) => {
  received += bytes;
  $('bytes').textContent = `Loading the hall, ${(received / 1e6).toFixed(0)} MB`;
});

// --- the tour ------------------------------------------------------------------
const tour = await load('tour.json');
const { parts } = tour;
const ground = new Ground(parts);
const visitor = new Visitor(ground);
const VIEW = { machine: 44, entrance: 64 };

const stops = parts.flatMap((part, partIndex) => {
  const move = placed(part.place);
  return part.walk.stops.map((stop) => {
    const machine = part.machines.find((m) => m.key === stop.key);
    const at = move(stop.stand);
    const [lx, lz] = move([stop.look[0], stop.look[2]]);
    return {
      part: partIndex, machine, at, key: stop.key,
      view: { ...aim(at, [lx, stop.look[1], lz]), fov: machine ? VIEW.machine : VIEW.entrance },
    };
  });
});
let here = 0;

// --- loading: the aula first, then the room one is heading for, then the rest ---
const places = parts.map(() => null);
const coming = parts.map(() => null);
const veils = parts.map((part) => {
  // A soft glow closes a tunnel until its room has arrived.
  if (!part.walk.door) return null;
  const veil = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 3.4), new THREE.MeshBasicMaterial({ color: '#efe6d6', side: THREE.DoubleSide }));
  const [x, z] = placed(part.place)(part.walk.door);
  veil.position.set(x, 1.6, z);
  veil.rotation.y = part.place.rotY;
  scene.add(veil);
  return veil;
});
function fetchPart(index) {
  coming[index] ??= buildPlace(parts[index]).then(async (place) => {
    scene.add(place.group);
    places[index] = place;
    if (veils[index]) scene.remove(veils[index]);
    redraw();
    describe();
    await exact.add(place).catch((error) => console.warn(error));
    redraw();
  }).catch((error) => { coming[index] = null; throw error; });
  return coming[index];
}
/** On a phone a room comes when one heads for it; elsewhere all come in time. */
async function fetchRest() {
  if (matchMedia('(pointer: coarse)').matches || navigator.connection?.saveData) return;
  for (let i = 1; i < parts.length; i += 1) {
    await fetchPart(i).catch((error) => console.warn(error)); // eslint-disable-line no-await-in-loop
  }
}
const ready = (x, z) => { const part = ground.part(x, z); return part < 0 || Boolean(places[part]); };

// --- words ---------------------------------------------------------------------
let free = false;
function describe() {
  const stop = stops[here];
  const part = parts[free ? Math.max(0, ground.part(...visitor.at)) : stop.part];
  const index = parts.indexOf(part);
  const machine = free ? null : stop.machine;
  $('kicker').textContent = machine ? [machine.machine, machine.year].filter(Boolean).join(', ')
    : index ? `${part.machines.length} machines` : 'Kernel Hive';
  $('name').textContent = machine ? machine.name : part.label;
  $('wait').hidden = Boolean(places[index]) || !visitor.trip;
  document.querySelectorAll('#eras button').forEach((button, i) =>
    button.setAttribute('aria-pressed', String(i === index)));
}

const begun = () => { $('hint').hidden = true; };

function go(index) {
  begun();
  const next = ((index % stops.length) + stops.length) % stops.length;
  const stop = stops[next];
  here = next;
  free = false;
  fetchPart(stop.part).catch(fail);
  if (!visitor.walk(stop.at, stop.view)) visitor.stand(stop.at, stop.view);
  redraw();
  describe();
}
function fail(error) {
  console.error(error);
  $('loading').hidden = true;
  $('error').hidden = false;
  $('error').textContent = `The museum did not load (${error.message}). Reload the page.`;
}

$('eras').replaceChildren(...parts.map((part, i) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = part.label;
  if (part.color) button.style.setProperty('--era', part.color);
  button.onclick = () => go(stops.findIndex((stop) => stop.part === i));
  return button;
}));

// --- input ---------------------------------------------------------------------
const ray = new THREE.Raycaster();
function under(event) {
  const box = canvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2(
    ((event.clientX - box.left) / box.width) * 2 - 1, 1 - ((event.clientY - box.top) / box.height) * 2,
  ), camera);
  const loaded = places.filter((place) => place?.group.visible);
  const [found] = ray.intersectObjects(loaded.flatMap((p) => p.machines.map((m) => m.target)), false);
  return { found, loaded };
}
/** A machine's stop, a spot on the floor, or nothing. Walls are in the way of both. */
function pick(event) {
  const { found, loaded } = under(event);
  const [wall] = ray.intersectObjects(loaded.flatMap((p) => p.walls), false);
  if (found && !(wall && wall.distance < found.distance - 0.35)) {
    const place = loaded.find((p) => p.machines.some((m) => m.target === found.object));
    const { key } = place.machines.find((m) => m.target === found.object);
    return { stop: stops.findIndex((s) => s.key === key && s.part === places.indexOf(place)) };
  }
  if (wall && wall.point.y < 0.3 && ground.near(wall.point.x, wall.point.z, 0.6) >= 0) {
    return { floor: [wall.point.x, wall.point.z] };
  }
  return {};
}

let grip = null;
canvas.addEventListener('pointerdown', (event) => {
  if (grip) return;
  grip = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: 0 };
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', (event) => {
  if (!grip) { canvas.style.cursor = under(event).found ? 'pointer' : 'grab'; return; }
  if (event.pointerId !== grip.id) return;
  const [dx, dy] = [event.clientX - grip.x, event.clientY - grip.y];
  grip.moved += Math.abs(dx) + Math.abs(dy);
  Object.assign(grip, { x: event.clientX, y: event.clientY });
  if (grip.moved <= 6) return;
  const scale = (camera.fov * Math.PI) / 180 / canvas.clientHeight;
  visitor.look(dx * scale, dy * scale);
  canvas.style.cursor = 'grabbing';
  redraw();
});
const release = (event) => {
  if (!grip || event.pointerId !== grip.id) return;
  const clicked = event.type === 'pointerup' && grip.moved <= 6;
  grip = null;
  canvas.style.cursor = 'grab';
  if (!clicked) return;
  const { stop, floor } = pick(event);
  if (stop >= 0) go(stop);
  else if (floor) { begun(); free = true; visitor.walk(floor); redraw(); describe(); }
};
canvas.addEventListener('pointerup', release);
canvas.addEventListener('pointercancel', release);

let pulled = 0;
let rest = 0;
let lastWheel = 0;
canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  // One notch, or one trackpad flick, is one step of the tour.
  const now = performance.now();
  if (now < rest) { if (now - lastWheel < 120) rest = Math.max(rest, now + 120); lastWheel = now; return; }
  if (now - lastWheel > 300) pulled = 0;
  lastWheel = now;
  pulled += event.deltaMode === 1 ? event.deltaY * 24 : event.deltaY;
  if (Math.abs(pulled) < 60) return;
  rest = now + 450;
  go(here + Math.sign(pulled));
  pulled = 0;
}, { passive: false });

addEventListener('keydown', (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  const key = event.key.toLowerCase();
  if ('wasd'.includes(key) || key === 'shift') {
    visitor.keys.add(key);
    if (key !== 'shift') { begun(); free = true; describe(); redraw(); }
    return;
  }
  if (event.key === 'ArrowRight' || event.key === 'ArrowDown') go(here + 1);
  else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') go(here - 1);
  else if (event.key === 'Escape' || event.key === 'Home') go(0);
  else return;
  event.preventDefault();
});
addEventListener('keyup', (event) => { visitor.keys.delete(event.key.toLowerCase()); });
addEventListener('blur', () => visitor.keys.clear());
$('previous').onclick = () => go(here - 1);
$('next').onclick = () => go(here + 1);

// --- drawing -------------------------------------------------------------------
function resize() {
  const { clientWidth: w, clientHeight: h } = canvas.parentElement;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // The controls cover the foot of the picture, so its middle sits a little higher.
  camera.setViewOffset(w, h, 0, Math.round(h * 0.045), w, h);
  redraw();
}
new ResizeObserver(resize).observe(canvas.parentElement);

function show() {
  visitor.place(camera);
  camera.updateMatrixWorld();
  sky.position.copy(camera.position);
  // From inside a room only that room and the aula can be seen.
  const inside = ground.part(...visitor.at);
  places.forEach((place, i) => { if (place) place.group.visible = inside <= 0 || i === 0 || i === inside; });
  const { spec } = places[0];
  sky.material.color.setRGB(...spec.sky).multiplyScalar(gainOf(spec));
  // Whoever walks towards a door on their own finds the room open too.
  parts.forEach((part, i) => {
    if (coming[i] || !veils[i]) return;
    const { x, z } = veils[i].position;
    if (Math.hypot(x - camera.position.x, z - camera.position.z) < 13) fetchPart(i).catch((error) => console.warn(error));
  });
  exact.update(camera.position);
}

let before = performance.now();
let lastPart = -1;
function frame(now) {
  const dt = Math.min(0.1, (now - before) / 1000);
  before = now;
  const moving = visitor.update(dt, ready);
  if (!moving && !dirty) return;
  dirty = moving;
  show();
  renderer.render(scene, camera);
  const part = ground.part(...visitor.at);
  if (part !== lastPart || !visitor.trip) { lastPart = part; describe(); }
}

// For tests and pictures.
window.museum = {
  stops: stops.map((s) => `${s.part}:${s.key}`),
  go,
  jump(name) {
    const stop = stops[this.stops.indexOf(name)];
    begun();
    here = stops.indexOf(stop);
    free = false;
    visitor.stand(stop.at, stop.view);
    describe();
    redraw();
  },
  visitor, ground, places, renderer, scene, camera, exact,
  look: (x, z, yaw, pitch = 0, fov = 60) => { visitor.stand([x, z], { yaw, pitch, fov }); redraw(); },
  info: () => ({ moving: Boolean(visitor.trip), loaded: places.filter(Boolean).length, here, ...renderer.info.render }),
};

try {
  describe();
  await fetchPart(0);
  visitor.stand(stops[0].at, stops[0].view);
  resize();
  renderer.setAnimationLoop(frame);
  $('loading').hidden = true;
  fetchRest();
} catch (error) { fail(error); }
