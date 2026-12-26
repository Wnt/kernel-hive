// Which way each point of a surface looks. Without three.js, as a worker does it (normals.worker.ts).

/** How far apart two faces may lean and still be one round surface, as a cosine. */
const ROUND = 0.6;
/** A face narrower than this, in metres, says little about which way the surface looks. */
const SLIVER = 0.004;

/** Numbers the places of a shape's points: those at the same half millimetre share one. */
function placesOf(at: ArrayLike<number>, count: number) {
  // A Map of keys takes ten times as long for the hundred thousand points of the entrance hall.
  const mask = 2 ** Math.ceil(Math.log2(count * 2 + 2)) - 1;
  const slots = new Int32Array(mask + 1);
  const cells = new Int32Array(count * 3);
  const places = new Int32Array(count);
  let found = 0;
  for (let i = 0; i < count; i += 1) {
    const x = Math.round(at[i * 3] * 2000);
    const y = Math.round(at[i * 3 + 1] * 2000);
    const z = Math.round(at[i * 3 + 2] * 2000);
    let hash = Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791);
    hash ^= hash >>> 15;
    let slot = hash & mask;
    for (; slots[slot]; slot = (slot + 1) & mask) {
      const cell = (slots[slot] - 1) * 3;
      if (cells[cell] === x && cells[cell + 1] === y && cells[cell + 2] === z) break;
    }
    if (!slots[slot]) {
      cells[found * 3] = x;
      cells[found * 3 + 1] = y;
      cells[found * 3 + 2] = z;
      found += 1;
      slots[slot] = found;
    }
    places[i] = slots[slot] - 1;
  }
  return places;
}

/** Gives a shape normals. The baker cuts surfaces apart for its picture of the light;
 *  here points at the same place are one again where the surface is round. */
export function normalsOf(at: ArrayLike<number>, index: ArrayLike<number> | null): Float32Array<ArrayBuffer> {
  const count = at.length / 3;
  const corners = index ?? Uint32Array.from({ length: count }, (_, i) => i);
  const places = placesOf(at, count);
  // At each place: the faces there, as a chain of their corners, and the angle each fills.
  const first = new Int32Array(count).fill(-1);
  const next = new Int32Array(corners.length);
  const weights = new Float64Array(corners.length);
  const faces = new Float64Array(corners.length);
  const own = new Float32Array(count * 3);
  for (let t = 0; t < corners.length; t += 3) {
    const [a, b, c] = [corners[t] * 3, corners[t + 1] * 3, corners[t + 2] * 3];
    const [abX, abY, abZ] = [at[b] - at[a], at[b + 1] - at[a + 1], at[b + 2] - at[a + 2]];
    const [bcX, bcY, bcZ] = [at[c] - at[b], at[c + 1] - at[b + 1], at[c + 2] - at[b + 2]];
    const [caX, caY, caZ] = [at[a] - at[c], at[a + 1] - at[c + 1], at[a + 2] - at[c + 2]];
    const [x, y, z] = [abY * bcZ - abZ * bcY, abZ * bcX - abX * bcZ, abX * bcY - abY * bcX];
    const area = Math.sqrt(x * x + y * y + z * z);
    if (!area) continue;
    const ab = Math.sqrt(abX * abX + abY * abY + abZ * abZ);
    const bc = Math.sqrt(bcX * bcX + bcY * bcY + bcZ * bcZ);
    const ca = Math.sqrt(caX * caX + caY * caY + caZ * caZ);
    faces[t] = x / area;
    faces[t + 1] = y / area;
    faces[t + 2] = z / area;
    // Places are whole steps of half a millimetre or so, which turns a sliver any way.
    const sure = Math.min(1, area / Math.max(ab, bc, ca) / SLIVER);
    const atA = Math.acos(Math.max(-1, Math.min(1, -(abX * caX + abY * caY + abZ * caZ) / (ab * ca))));
    const atB = Math.acos(Math.max(-1, Math.min(1, -(abX * bcX + abY * bcY + abZ * bcZ) / (ab * bc))));
    weights[t] = atA * sure;
    weights[t + 1] = atB * sure;
    weights[t + 2] = (Math.PI - atA - atB) * sure;
    for (let k = t; k < t + 3; k += 1) {
      const i = corners[k];
      for (let axis = 0; axis < 3; axis += 1) own[i * 3 + axis] += faces[t + axis] * weights[k];
      next[k] = first[places[i]];
      first[places[i]] = k;
    }
  }
  const out = new Float32Array(own.length);
  for (let i = 0; i < count; i += 1) {
    const long = Math.hypot(own[i * 3], own[i * 3 + 1], own[i * 3 + 2]) || 1;
    const [lookX, lookY, lookZ] = [own[i * 3] / long, own[i * 3 + 1] / long, own[i * 3 + 2] / long];
    let [x, y, z] = [0, 0, 0];
    for (let k = first[places[i]]; k >= 0; k = next[k]) {
      const f = k - (k % 3);
      const lean = faces[f] * lookX + faces[f + 1] * lookY + faces[f + 2] * lookZ;
      if (Math.abs(lean) <= ROUND) continue;
      // Two sheets back to back, wound the other way round, are one surface too.
      const share = lean < 0 ? -weights[k] : weights[k];
      x += faces[f] * share;
      y += faces[f + 1] * share;
      z += faces[f + 2] * share;
    }
    const all = Math.hypot(x, y, z);
    out[i * 3] = all ? x / all : lookX;
    out[i * 3 + 1] = all ? y / all : lookY;
    out[i * 3 + 2] = all ? z / all : lookZ;
  }
  return out;
}
