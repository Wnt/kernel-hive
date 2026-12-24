import type { Board } from './boardTypes';
import { BEBOX, COMPAQ_386, COMPAQ_INTERNET, COMPAQ_RT101, HP_KU0316, K380, KB216, KB7953, MODEL_F, QUIETKEY_LIGHT, THINKPAD } from './morePcBoards';
import { COMPAQ, GATEWAY, MODEL_M, QUIETKEY } from './pcBoards';
import { VIC20 } from './vic20Board';

/** The machines whose model stands behind one of these keyboards. The others have the page's own (OnScreenKeyboard). */
const STATIONS: [Board, string[]][] = [
  [MODEL_M, ['win311', 'freedos', 'os2warp', 'aix432', 'pcgeos', 'minix2']],
  [GATEWAY, ['win95', 'slackware', 'magiccap', 'tinycore']],
  [COMPAQ, ['win2000', 'reactos', 'chokanji']],
  [QUIETKEY, ['winxp', 'ubuntu', 'freebsd411', 'helenos', 'kolibrios', 'aros']],
  [HP_KU0316, ['pcbsd', 'redstar2', 'redstar3', 'templeos', 'toaruos', 'alpine', 'qnx', 'openvms']],
  [QUIETKEY_LIGHT, ['rhapsody', 'debian22', 'suse64', 'redhat62']],
  [KB7953, ['netbsd14', 'nt4', 'oberon']],
  [COMPAQ_386, ['xenix', 'linux012', 'os213']],
  [COMPAQ_RT101, ['nt351']],
  [COMPAQ_INTERNET, ['win98se']],
  [BEBOX, ['beos']],
  [MODEL_F, ['vision', 'msdoswin1', 'bootos']],
  [THINKPAD, ['ninefront', 'openbsd']],
  [K380, ['haiku', 'ravynos', 'olo', 'win11']],
  [KB216, ['sculpt', 'serenityos']],
  [VIC20, ['vic20']],
];
const BOARDS = new Map(STATIONS.flatMap(([board, ids]) => ids.map((id) => [id, board] as const)));

export const boardFor = (stationId: string): Board | undefined => BOARDS.get(stationId);
