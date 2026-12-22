import * as THREE from 'three';
import { buildHall, load, reportBytes } from './hall.js';
import { houseVisit, museumVisit, spiralVisit } from './visits.js';

const HALLS = {
  museum: {
    file: 'museum', visit: museumVisit, title: 'Museum',
    idea: 'An entrance hall and a room for each era. Walk from machine to machine as in a real museum.',
    hint: 'Click a machine, or scroll to move on. Drag to look around.',
    look: { screens: 1.05, exposure: 0.86, contrast: 1.2, richness: 1.12, tone: THREE.AgXToneMapping, haze: { color: '#d9dcdc', amount: 0.004 } },
  },
  spiral: {
    file: 'spiral', visit: spiralVisit, title: 'Spiral',
    idea: 'One ramp winds up through the years. At night, lit by the screens.',
    hint: 'Scroll or drag to glide along the ramp. Pick an era to fly across the void.',
    look: { screens: 1.35, exposure: 1.25, tone: THREE.ACESFilmicToneMapping, haze: { color: '#0d1730', amount: 0.012 } },
  },
  house: {
    file: 'house', visit: houseVisit, title: 'Doll’s house',
    idea: 'The front wall is off, so you see every era at once.',
    hint: 'Click a room, then a machine. Scroll to go in and out.',
    look: { lawn: '#8ea36b', screens: 1.15, exposure: 1.0, contrast: 1.08, richness: 0.98, tone: THREE.AgXToneMapping },
  },
};

const $ = (id) => document.getElementById(id);
const canvas = $('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
const camera = new THREE.PerspectiveCamera(50, 1, 0.06, 200);
const scene = new THREE.Scene();
let layout;
let hall = null;
let visit = null;
let current = null;
let dirty = true;
let shownStop = -1;

let received = 0;
reportBytes((bytes) => {
  received += bytes;
  $('bytes').textContent = `Loading, ${(received / 1e6).toFixed(0)} MB`;
});

function resize() {
  const { clientWidth: w, clientHeight: h } = canvas.parentElement;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // The controls cover the foot of the picture, so its middle sits a little higher.
  camera.setViewOffset(w, h, 0, Math.round(h * 0.055), w, h);
  camera.updateProjectionMatrix();
  dirty = true;
}
const watch = new ResizeObserver(resize);
watch.observe(canvas.parentElement);

function describe() {
  const stop = visit.stops[visit.at];
  if (visit.at === shownStop) return;
  shownStop = visit.at;
  const eras = layout.museum.rooms;
  const place = stop.room === null ? 'Entrance hall' : eras[stop.room]?.label;
  $('kicker').textContent = stop.kind === 'machine' ? `${stop.machine.year}, ${place}`
    : stop.kind === 'era' ? `${eras[stop.room].desks.filter((d) => d.key).length} machines` : HALLS[current].title;
  $('name').textContent = stop.kind === 'machine' ? stop.machine.name : stop.name;
  $('idea').hidden = stop.kind !== 'all';
  document.querySelectorAll('#eras button').forEach((button, i) => {
    button.setAttribute('aria-pressed', String(i === 0 ? stop.kind === 'all' : stop.room === i - 1));
  });
}

function go(index) {
  if (!visit) return;
  const n = visit.stops.length;
  visit.go(((index % n) + n) % n);
  dirty = true;
  describe();
}

async function open(name) {
  if (current === name) return;
  current = name;
  document.body.dataset.hall = name;
  document.querySelectorAll('#halls button').forEach((button) =>
    button.setAttribute('aria-pressed', String(button.dataset.hall === name)));
  const { file, visit: makeVisit, look, idea, hint } = HALLS[name];
  $('idea').textContent = `${idea} ${hint}`;
  $('loading').hidden = false;
  $('error').hidden = true;
  try {
    layout ??= await load('layout.json');
    const built = await buildHall(file, look, layout[file]);
    if (current !== name) return;
    if (hall) scene.remove(hall.group);
    hall = built;
    scene.add(hall.group);
    scene.background = new THREE.Color(hall.spec.background);
    renderer.toneMapping = look.tone;
    renderer.toneMappingExposure = look.exposure;
    visit = makeVisit(layout);
    shownStop = -1;
    $('eras').replaceChildren(...['Overview', ...layout.museum.rooms.map((r) => r.label)].map((label, i) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      button.onclick = () => go(i === 0 ? 0 : visit.stops.findIndex((s) => s.kind === 'era' && s.room === i - 1));
      return button;
    }));
    go(0);
    $('loading').hidden = true;
  } catch (error) {
    console.error(error);
    $('loading').hidden = true;
    $('error').hidden = false;
    $('error').textContent = `The hall did not load (${error.message}). Reload the page.`;
    current = null;
  }
}

// --- input -------------------------------------------------------------------
const ray = new THREE.Raycaster();
function machineAt(event) {
  const box = canvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2(
    (event.clientX - box.left) / box.width * 2 - 1, 1 - (event.clientY - box.top) / box.height * 2,
  ), camera);
  const [found] = ray.intersectObjects(hall.targets, false);
  if (!found) return -1;
  // A machine in the next room is not under the pointer: the wall is.
  const [wall] = ray.intersectObjects(hall.walls, false);
  return wall && wall.distance < found.distance - 0.3 ? -1 : found.object.userData.order;
}
function choose(order) {
  const stop = visit.stops[visit.at];
  const machine = visit.stops.findIndex((s) => s.kind === 'machine' && s.order === order);
  const { room } = visit.stops[machine];
  // From outside the doll's house, a click picks the room before the machine.
  if (current === 'house' && stop.kind === 'all') {
    go(visit.stops.findIndex((s) => s.kind === 'era' && s.room === room));
  } else go(machine);
}

let grip = null;
canvas.addEventListener('pointerdown', (event) => {
  if (!visit || grip) return;
  grip = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: 0 };
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', (event) => {
  if (!visit) return;
  if (!grip) { canvas.style.cursor = machineAt(event) >= 0 ? 'pointer' : 'grab'; return; }
  if (event.pointerId !== grip.id) return;
  const [dx, dy] = [event.clientX - grip.x, event.clientY - grip.y];
  grip.moved += Math.abs(dx) + Math.abs(dy);
  Object.assign(grip, { x: event.clientX, y: event.clientY });
  if (grip.moved > 6) { visit.drag(dx, dy); dirty = true; canvas.style.cursor = 'grabbing'; }
});
const release = (event) => {
  if (!grip || event.pointerId !== grip.id) return;
  const clicked = event.type === 'pointerup' && grip.moved <= 6;
  grip = null;
  if (!clicked) return;
  const order = machineAt(event);
  if (order >= 0) choose(order);
};
canvas.addEventListener('pointerup', release);
canvas.addEventListener('pointercancel', release);

let pulled = 0;
let rest = 0;
let lastWheel = 0;
canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  if (!visit) return;
  const dy = event.deltaMode === 1 ? event.deltaY * 24 : event.deltaY;
  if (visit.wheel) { visit.wheel(dy); dirty = true; describe(); return; }
  // One notch, or one trackpad flick, is one step.
  const now = performance.now();
  if (now < rest) { if (now - lastWheel < 120) rest = Math.max(rest, now + 120); lastWheel = now; return; }
  if (now - lastWheel > 300) pulled = 0;
  lastWheel = now;
  pulled += dy;
  if (Math.abs(pulled) < 60) return;
  const inward = current === 'house' ? pulled < 0 : null;
  rest = now + 450;
  if (inward === null) go(visit.at + Math.sign(pulled));
  else if (inward) { const order = machineAt(event); if (order >= 0) choose(order); }
  else {
    const stop = visit.stops[visit.at];
    go(stop.kind === 'machine' ? visit.stops.findIndex((s) => s.kind === 'era' && s.room === stop.room) : 0);
  }
  pulled = 0;
}, { passive: false });

addEventListener('keydown', (event) => {
  if (!visit || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === 'ArrowRight' || event.key === 'ArrowDown') go(visit.at + 1);
  else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') go(visit.at - 1);
  else if (event.key === 'Escape' || event.key === 'Home') go(0);
  else return;
  event.preventDefault();
});
$('previous').onclick = () => go(visit.at - 1);
$('next').onclick = () => go(visit.at + 1);
document.querySelectorAll('#halls button').forEach((button) => {
  button.onclick = () => { location.hash = button.dataset.hall; };
});
const fromHash = () => open(HALLS[location.hash.slice(1)] ? location.hash.slice(1) : 'museum');
addEventListener('hashchange', fromHash);

let before = performance.now();
renderer.setAnimationLoop((now) => {
  const dt = Math.min(0.1, (now - before) / 1000);
  before = now;
  if (!visit || !hall) return;
  const moving = visit.update(dt, camera, camera.aspect);
  if (!moving && !dirty) return;
  dirty = moving;
  renderer.render(scene, camera);
  describe();
});

// For taking pictures of a hall without waiting for the walk there.
window.halls = {
  open, stops: () => visit?.stops.map((s) => (s.kind === 'machine' ? s.machine.key : s.kind === 'era' ? `era${s.room}` : 'all')),
  jump(key) {
    go(this.stops().indexOf(key));
    for (let i = 0; i < 400; i += 1) if (!visit.update(0.05, camera, camera.aspect)) break;
    dirty = true;
  },
  /** Where a machine is on screen, in CSS pixels; null for a room or a machine behind the camera. */
  where(key) {
    const order = layout[HALLS[current].file].machines.findIndex((machine) => machine.key === key);
    if (order < 0) return null;
    const p = hall.targets[order].getWorldPosition(new THREE.Vector3()).project(camera);
    return p.z > 1 ? null : [(p.x + 1) / 2 * canvas.clientWidth, (1 - p.y) / 2 * canvas.clientHeight];
  },
  info: () => ({ moving: dirty, ready: $('loading').hidden && Boolean(hall), current, ...renderer.info.render }),
};

resize();
fromHash();
