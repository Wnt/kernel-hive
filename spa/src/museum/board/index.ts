import type { Board } from './boardTypes';
import { COMPAQ, GATEWAY, MODEL_M, QUIETKEY } from './pcBoards';
import { VIC20 } from './vic20Board';

/** The machines whose model stands behind one of these keyboards. The others have the page's own (OnScreenKeyboard). */
const STATIONS: [Board, string[]][] = [
  [MODEL_M, ['win311', 'freedos', 'os2warp', 'aix432', 'pcgeos', 'minix2']],
  [GATEWAY, ['win95', 'slackware', 'magiccap', 'tinycore']],
  [COMPAQ, ['win2000', 'reactos', 'chokanji']],
  [QUIETKEY, ['winxp', 'ubuntu', 'freebsd411', 'helenos', 'kolibrios', 'aros']],
  [VIC20, ['vic20']],
];
const BOARDS = new Map(STATIONS.flatMap(([board, ids]) => ids.map((id) => [id, board] as const)));

export const boardFor = (stationId: string): Board | undefined => BOARDS.get(stationId);
