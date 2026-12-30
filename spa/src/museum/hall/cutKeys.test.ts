import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Ray, Vector3 } from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { describe, expect, it } from 'vitest';
import { STAR } from '../board/xeroxBoards';
import { ZX81 } from '../board/sinclairBoards';
import { MODEL_M } from '../board/pcBoards';
import type { Board } from '../board/boardTypes';
import { CutKeys } from './cutKeys';

const PITCH = 0.01905;
/** A desk with a keyboard whose caps are one shape, as blender/hq leaves them, somewhere in a hall.
 *  `turn`: how it stands on the desk; `shift`: how far its top row is from where the drawing has it. */
function desk(board: Board, { turn = 0, shift = 0 } = {}) {
  const model = new Group();
  const keyboard = new Group();
  keyboard.name = 'keyboard';
  const caps = board.full.keys.map(({ x, y, w, h }) => {
    const cap = new BoxGeometry(w * PITCH - 0.001, 0.008, h * PITCH - 0.001);
    return cap.translate((x + w / 2) * PITCH, 0.03 - 0.002 * y, (y + h / 2) * PITCH + (y === 0 ? shift : 0));
  });
  const keys = new Mesh(mergeGeometries(caps), new MeshStandardMaterial());
  const tray = new Mesh(new BoxGeometry(0.5, 0.02, 0.2).translate(0.2, 0, 0.07), new MeshStandardMaterial());
  keyboard.add(tray, keys);
  keyboard.rotation.y = turn;
  model.add(keyboard);
  model.position.set(4, 0.7, -2);
  model.rotation.y = 2.2;
  model.updateMatrixWorld(true);
  const over = (id: string, off = 0) => {
    const { x, y, w, h } = board.full.keys.find((key) => key.id === id)!;
    const at = new Vector3((x + w / 2) * PITCH + off, 0.2, (y + h / 2) * PITCH + (y === 0 ? shift : 0));
    return new Ray(keys.localToWorld(at), new Vector3(0, -1, 0));
  };
  return { model, keys, over, bed: CutKeys.of(model, board.full.keys) };
}

describe('the keyboard of an ordinary computer', () => {
  it.each([['a PC', MODEL_M, {}], ['a Star', STAR, {}], ['one that stands askew', MODEL_M, { turn: 0.3 }], ['one with its top row elsewhere', MODEL_M, { shift: 0.008 }]])(
    'is cut into the keys of its drawing: %s', (_, board, how) => {
      const { bed, over } = desk(board, how);
      expect(bed?.ids).toHaveLength(board.full.keys.length);
      for (const { id } of board.full.keys) expect(bed!.at(over(id), 0)).toBe(id);
    },
  );

  it('takes a press between two keys for the nearer one, and knows its case', () => {
    const { bed, over } = desk(MODEL_M);
    expect(bed!.at(over('KeyG', PITCH / 2 - 0.0001), 2)).toBe('KeyG');
    expect(bed!.at(over('Escape', -0.02), 2)).toBeNull();
    expect(bed!.touches(over('Escape', -0.02))).toBe(true);
    expect(bed!.touches(over('Escape', -0.1))).toBe(false);
  });

  it('has a key go down by itself, and come back into its shape', () => {
    const { bed, keys, model } = desk(STAR);
    const before = [...keys.geometry.index!.array];
    expect(bed!.update(1, new Map([['F7', 1]]))).toBe(true);
    const key = keys.parent!.children[2] as Mesh;
    expect(key.position.y).toBeLessThan(-0.002);
    expect([...keys.geometry.index!.array]).not.toEqual(before);
    bed!.update(1, new Map());
    expect(keys.parent!.children).toHaveLength(2);
    expect([...keys.geometry.index!.array]).toEqual(before);
    expect(model.children).toHaveLength(1);
  });

  it('is left alone where the drawing does not fit', () => {
    const { model } = desk(STAR);
    expect(CutKeys.of(model, MODEL_M.full.keys)).toBeNull();
  });

  it('has the fields of a printed film where their print is', () => {
    const model = new Group();
    const film = new Mesh(new BoxGeometry(0.1608, 0.001, 0.0639), new MeshStandardMaterial({ name: 'system.film' }));
    model.add(film);
    model.updateMatrixWorld(true);
    const bed = CutKeys.of(model, ZX81.full.keys, 'zx81')!;
    const under = (x: number, y: number) => bed.at(new Ray(new Vector3(x / 1000, 0.2, 0.03195 - (y - 3.65) / 1000), new Vector3(0, -1, 0)), 0.01);
    // Millimetres from the middle and from the front edge of the computer, as zx81/art.py draws them: a key's left end and its right.
    expect([under(-69, 15), under(-59, 15), under(-55, 15), under(57, 15), under(67.5, 15)]).toEqual(['ShiftLeft', 'ShiftLeft', 'KeyZ', 'Space', 'Space']);
    expect([under(-73.5, 56), under(-66, 42), under(-62.5, 29), under(74, 29)]).toEqual(['Digit1', 'KeyQ', 'KeyA', 'Enter']);
    expect([under(-70.5, 15), under(-57.5, 15), under(-69, 11)]).toEqual([null, null, null]);
  });
});
