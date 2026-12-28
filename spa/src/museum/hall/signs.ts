// What is printed to be read in the hall: the boards at the doors of its rooms, and the
// cards and paper guides of the room the visitor is in.
import type { Scene } from 'three';
import { printBoard, standBoard, type StandingBoard } from './board';
import { clearCards, printCards } from './cards';
import type { Manuals } from './manuals';
import { drawBoard, fontsReady, type Label } from './paper';
import { gainOf, type HallMachine, type Place } from './place';
import { inOrder, type Tour } from './tour';

export const CRIMSON = '#94131a';

export class Signs {
  boards: StandingBoard[] = [];
  /** The room whose cards are printed. */
  part = -1;

  constructor(
    private tour: Tour,
    private labels: ReadonlyMap<string, Label>,
    private manuals: Manuals,
    private closed: () => boolean,
    private redraw: () => void,
  ) {}

  stand(hall: Place, scene: Scene) {
    this.boards = this.tour.boards.map((board) => standBoard(board, gainOf(hall.spec)));
    scene.add(...this.boards.map(({ group }) => group));
    void fontsReady().then(() => {
      if (this.closed()) return;
      for (const board of this.boards) {
        const { label, color } = this.tour.parts[board.part];
        const labels = inOrder(this.tour.parts[board.part], (id) => this.labels.get(id)?.sorted ?? this.labels.get(id)?.year).map((id) => this.labels.get(id)!);
        printBoard(board, drawBoard(label, color ?? CRIMSON, labels));
      }
      this.redraw();
    });
  }

  /** Prints the cards and guides of the room one is in, the nearest first, once it is there. */
  print(part: number, places: readonly (Place | null)[], [x, z]: readonly [number, number]) {
    const place = places[part];
    if (part === this.part || !place) return;
    clearCards(places[this.part]);
    this.part = part;
    const [color, over] = [this.tour.parts[part].color ?? CRIMSON, () => this.closed() || this.part !== part];
    const far = ({ holder: { matrixWorld: { elements } } }: HallMachine) => Math.hypot(elements[12] - x, elements[14] - z);
    void printCards(place, this.labels, color, far, over, this.redraw);
    void this.manuals.print(part, color, far, () => !over());
  }
}
