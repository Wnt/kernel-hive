// The display of a device beside a machine, such as the MT-32's: one line of characters
// of 5 by 7 dots, lit from behind. In the model it is a dark pane named `lcd`; what it
// says comes with the lamps (docs/lab/HQ-LIVE-PARTS.md).
import { BufferAttribute, CanvasTexture, Mesh, MeshBasicMaterial, SRGBColorSpace, type BufferGeometry } from 'three';
import { asItIs } from './picture';

/** The node of the model. */
export const DISPLAY = 'lcd';
/** Stands for a part that sounds. */
export const BLOCK = '\u2588';
/** Characters from the blank to `~`: five columns each, the lowest bit at the top. */
const SHAPES = [
  '000000000000005f00000007000700147f147f14242a7f2a12231308646236495522500005030000001c2241000041221c00',
  '14083e081408083e080800503000000808080808006060000020100804023e5149453e00427f400042615149462141454b31',
  '1814127f1027454545393c4a49493001710905033649494936064949291e0036360000005636000008142241001414141414',
  '00412214080201510906324979413e7e1111117e7f494949363e414141227f4141221c7f494949417f090909013e4149497a',
  '7f0808087f00417f41002040413f017f081422417f404040407f020c027f7f0408107f3e4141413e7f090909063e4151215e',
  '7f09192946464949493101017f01013f4040403f1f2040201f3f4038403f63140814630708700807615149454300007f4141',
  '020408102041417f000004020102044040404040000102040020545454787f4844443838444444203844447f483854545418',
  '087e090102085454543c7f0804047800447d40002040443d00007f10284400417f40007c041804787c080404783844444438',
  '7c14141408081414187c7c080404084854545420043f4440203c4040207c1c2040201c3c4030403c44281028440c5050503c',
  '4464544c44000836410000007f000000413608001008081008',
].join('');
const [COLUMNS, ROWS] = [5, 7];
/** The pitch of a character, and the pane, in dots of the display. */
const PITCH = COLUMNS + 1.2;
const FIRST = ' '.charCodeAt(0);
const [WIDTH, HEIGHT] = [1056, 150];
/** Unlit dots, and lit ones. */
const [BEHIND, UNLIT, LIT] = ['#3f5200', '#4a6000', '#e2f814'];

/** The columns of a character. */
export function columnsOf(character: string): number[] {
  if (character === BLOCK) return Array<number>(COLUMNS).fill(2 ** ROWS - 1);
  const at = (character.charCodeAt(0) - FIRST) * COLUMNS * 2;
  return Array.from({ length: COLUMNS }, (_, i) => parseInt(SHAPES.slice(at + i * 2, at + i * 2 + 2), 16) || 0);
}

function draw(pen: CanvasRenderingContext2D, text: string) {
  pen.fillStyle = BEHIND;
  pen.fillRect(0, 0, WIDTH, HEIGHT);
  const wide = WIDTH / ((text.length + 1) * PITCH);
  const high = HEIGHT / (ROWS * 2.25);
  const top = (HEIGHT - ROWS * high) / 2;
  [...text].forEach((character, n) => columnsOf(character).forEach((column, x) => {
    for (let y = 0; y < ROWS; y += 1) {
      pen.fillStyle = (column >> y) & 1 ? LIT : UNLIT;
      pen.fillRect(((n + 0.5) * PITCH + 0.6 + x) * wide, top + y * high, wide * 0.9, high * 0.9);
    }
  }));
}

/** Lays the picture over the pane from edge to edge: the model has no place for one there. */
function spread(pane: BufferGeometry): BufferGeometry {
  const geometry = pane.clone();
  geometry.computeBoundingBox();
  const { min, max } = geometry.boundingBox!;
  const at = geometry.attributes.position;
  const uv = Array.from({ length: at.count }, (_, i) => [
    (at.getX(i) - min.x) / (max.x - min.x), (at.getY(i) - min.y) / (max.y - min.y),
  ]).flat();
  geometry.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
  return geometry;
}

export class Display {
  private text = '';
  private pen: CanvasRenderingContext2D | null = null;
  private lit: Mesh<BufferGeometry, MeshBasicMaterial> | null = null;

  constructor(private pane: Mesh) {}

  /** Shows a line, or nothing at all; says whether that is any change. */
  show(text: string): boolean {
    if (text === this.text) return false;
    this.text = text;
    if (text) this.write();
    if (this.lit) this.lit.visible = text !== '';
    return true;
  }

  private write() {
    this.pen ??= Object.assign(document.createElement('canvas'), { width: WIDTH, height: HEIGHT }).getContext('2d')!;
    draw(this.pen, this.text);
    this.lit ??= this.light(this.pen.canvas);
    this.lit.material.map!.needsUpdate = true;
  }

  private light(canvas: HTMLCanvasElement) {
    const map = new CanvasTexture(canvas);
    map.colorSpace = SRGBColorSpace;
    map.anisotropy = 8;
    const lit = new Mesh(spread(this.pane.geometry), new MeshBasicMaterial({
      map, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
    }));
    asItIs(lit);
    this.pane.add(lit);
    return lit;
  }
}
