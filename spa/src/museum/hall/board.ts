// The board at a room's entrance, on the outer side of its tunnel's mouth.
import {
  BufferAttribute, CanvasTexture, Color, Group, Mesh, MeshBasicMaterial, PlaneGeometry, type Texture,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { placed } from './ground';
import type { TourPart } from './place';

export interface Board { part: number; at: [number, number]; rotY: number }
export interface StandingBoard extends Board { group: Group; target: Mesh; face: MeshBasicMaterial }

/** Metres from the room's door back to where its tunnel opens to the hall, and to the side of the lane. */
const BEFORE_DOOR = 10.6;
const BESIDE_LANE = 2.6;
/** Room taken on the floor, the visitor's own width included. */
export const BOARD_ROOM = 0.58;
const [WIDE, HIGH] = [0.72, 1.575];

export function boardsOf(parts: TourPart[]): Board[] {
  return parts.flatMap(({ place, walk }, part) => {
    if (!walk.door) return [];
    const side = place.pos[0] < 0 ? -1 : 1;
    return [{ part, at: placed(place)([BESIDE_LANE * side, walk.door[1] + BEFORE_DOOR]), rotY: place.rotY }];
  });
}

/** A soft patch of shade on what a thing stands on, `wide` by `deep` metres. */
export function shadow(wide = 1.5, deep = 0.75) {
  const canvas = document.createElement('canvas');
  Object.assign(canvas, { width: 128, height: 128 });
  const pen = canvas.getContext('2d')!;
  const fade = pen.createRadialGradient(64, 64, 8, 64, 64, 64);
  fade.addColorStop(0, 'rgba(30, 18, 10, 0.55)');
  fade.addColorStop(1, 'rgba(30, 18, 10, 0)');
  pen.fillStyle = fade;
  pen.fillRect(0, 0, 128, 128);
  const made = new Mesh(new PlaneGeometry(wide, deep), new MeshBasicMaterial({
    map: new CanvasTexture(canvas), transparent: true, depthWrite: false, toneMapped: false,
  }));
  made.rotation.x = -Math.PI / 2;
  // Above the carpet lanes and the round spots on them (kaari.py: LANE_Y, 0.018).
  made.position.y = 0.024;
  return made;
}

/** A solid whose sides are lit as if the light came from above. */
export function solid(size: [number, number, number], radius: number, color: string, light: number) {
  const geometry = new RoundedBoxGeometry(...size, 4, radius);
  const { normal } = geometry.attributes;
  const shades = new Float32Array(normal.count * 3);
  for (let i = 0; i < normal.count; i += 1) shades.fill(0.68 + 0.24 * normal.getY(i) + 0.1 * normal.getZ(i), i * 3, i * 3 + 3);
  geometry.setAttribute('color', new BufferAttribute(shades, 3));
  return new Mesh(geometry, new MeshBasicMaterial({ color: new Color(color).multiplyScalar(light), vertexColors: true }));
}

/** light: how bright white paper is in this hall. */
export function standBoard(board: Board, light: number): StandingBoard {
  const group = new Group();
  group.position.set(board.at[0], 0, board.at[1]);
  group.rotation.y = board.rotY;
  const foot = solid([0.62, 0.05, 0.36], 0.02, '#c98a55', light);
  foot.position.y = 0.035;
  const body = solid([WIDE + 0.06, HIGH + 0.06, 0.07], 0.03, '#f4efe6', light * 1.35);
  body.position.y = 0.06 + (HIGH + 0.06) / 2;
  const face = new MeshBasicMaterial({ color: new Color('#fff').multiplyScalar(light * 1.5) });
  const front = new Mesh(new PlaneGeometry(WIDE, HIGH), face);
  const { uv } = front.geometry.attributes;
  for (let i = 0; i < uv.count; i += 1) uv.setY(i, 1 - uv.getY(i)); // printed from the top left
  front.position.set(0, body.position.y, 0.0365);
  const target = body;
  group.add(shadow(), foot, body, front);
  return { ...board, group, target, face };
}

export function printBoard({ face }: StandingBoard, picture: Texture) {
  face.map = picture;
  face.needsUpdate = true;
}
