export type Point3 = [number, number, number];

export interface LocalPlacementVariation {
  offset: Point3;
  yaw: number;
}

export interface ExhibitVariation {
  machine: LocalPlacementVariation;
  keyboard: LocalPlacementVariation;
  mouse: LocalPlacementVariation;
  placard: LocalPlacementVariation & { lean: number };
  aging: {
    yellowing: number;
    valueOffset: number;
    roughnessOffset: number;
  };
}

/** Deterministic pseudo-random in [-1, 1]: the same exhibit is always set down
 *  the same slightly crooked way, on every visit and in every test. */
export function stableVariation(id: string, salt: number): number {
  let hash = 2166136261 ^ salt;
  for (let index = 0; index < id.length; index += 1) {
    hash = Math.imul(hash ^ id.charCodeAt(index), 16777619);
  }
  return (hash >>> 0) / 0xffffffff * 2 - 1;
}

/** The same source in [0, 1]. */
export function unitVariation(id: string, salt: number): number {
  return (stableVariation(id, salt) + 1) / 2;
}

function signedRange(id: string, salt: number, min: number, max: number): number {
  const variation = stableVariation(id, salt);
  const magnitude = min + Math.abs(variation) * (max - min);
  return (variation < 0 ? -1 : 1) * magnitude;
}

const degrees = (value: number) => value * Math.PI / 180;

export function exhibitVariation(id: string): ExhibitVariation {
  return {
    machine: {
      offset: [signedRange(id, 151, 0.01, 0.04), 0, signedRange(id, 157, 0.01, 0.04)],
      yaw: degrees(signedRange(id, 163, 1, 4)),
    },
    keyboard: {
      offset: [signedRange(id, 167, 0.01, 0.05), 0, signedRange(id, 173, 0.01, 0.04)],
      yaw: degrees(signedRange(id, 179, 1, 4)),
    },
    mouse: {
      offset: [signedRange(id, 181, 0.015, 0.05), 0, signedRange(id, 191, 0.015, 0.05)],
      yaw: degrees(signedRange(id, 193, 2, 9)),
    },
    placard: {
      offset: [stableVariation(id, 197) * 0.03, 0, stableVariation(id, 211) * 0.03],
      yaw: degrees(signedRange(id, 223, 2, 7)),
      lean: degrees(signedRange(id, 227, 1, 4)),
    },
    aging: {
      yellowing: unitVariation(id, 229) * 0.055,
      valueOffset: stableVariation(id, 233) * 0.04,
      roughnessOffset: stableVariation(id, 239) * 0.07,
    },
  };
}
