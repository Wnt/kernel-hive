import { APOLLO } from './apolloBoard';
import { A1000, A3000, A500 } from './amigaBoards';
import { APPLE_IIE, APPLE_IIE_F2, APPLE_IIGS } from './appleBoards';
import { ATARI_800XL, ATARI_ST, ATARI_TT } from './atariBoards';
import type { Board } from './boardTypes';
import { ARCHIMEDES, BBC, CPC, DRAGON, ORIC } from './britishBoards';
import { BEBOX, COMPAQ_386, COMPAQ_INTERNET, COMPAQ_RT101, HP_KU0316, ICL, K380, KB216, KB7953, MODEL_F, PRIUS, QUIETKEY_LIGHT, THINKPAD } from './morePcBoards';
import { COMPAQ, GATEWAY, MODEL_M, QUIETKEY } from './pcBoards';
import { HP_ITF } from './hilBoard';
import { CDC6600, DIALOGUE_80, SOROBAN, TELETYPE_33, TRS80, VT340 } from './firstBoards';
import { APPLE_ALUMINIUM, APPLE_WHITE } from './laterMacBoards';
import { C128, C64, PLUS4, VIC20 } from './commodoreBoards';
import { APPLE_PRO, EXTENDED_II, LISA, M0110 } from './macBoards';
import { NMS8250, NMS8250_SYMBOS, SV328, SVI728, SVI738, TURBO_R } from './msxBoards';
import { KAYPRO, KC85, MPF2, SAM } from './otherBoards';
import { CBM610, CBM8032, PET2001 } from './petBoards';
import { QL, SPECTRUM, ZX81 } from './sinclairBoards';
import { SYMBOLICS } from './symbolicsBoard';
import { IBM3278, VIP7801, VT100, VT100_PACKS, VT52 } from './terminalBoards';
import { FM_TOWNS, HP_ENHANCED, NEWS, NEXT, SGI_540, SGI_AT101, SGI_GRANITE, SGI_INDY, SGI_SLATE, SUN_COMPACT_1, SUN_TYPE_5, SUN_TYPE_7 } from './workstationBoards';
import { ALTO, PERQ, STAR, XEROX_1186, XEROX_6085 } from './xeroxBoards';

/** The machines whose model stands behind one of these keyboards. The others have the page's own (OnScreenKeyboard). */
const STATIONS: [Board, string[]][] = [
  [MODEL_M, ['win311', 'freedos', 'os2warp', 'aix432', 'p5550q', 'pcgeos', 'minix2', 'ps2m80']],
  [GATEWAY, ['win95', 'slackware', 'magiccap', 'tinycore']],
  [SGI_540, ['win2000']],
  [COMPAQ, ['reactos', 'chokanji', 'tru64', 'w2kalpha', 'proliant380']],
  [QUIETKEY, ['winxp', 'ubuntu', 'freebsd411', 'helenos', 'kolibrios', 'aros']],
  [HP_KU0316, ['pcbsd', 'redstar2', 'redstar3', 'templeos', 'toaruos', 'alpine', 'qnx', 'openvms', 'win2008']],
  [QUIETKEY_LIGHT, ['rhapsody', 'debian22', 'suse64', 'redhat62']],
  [KB7953, ['netbsd14', 'nt4', 'oberon']],
  [COMPAQ_386, ['xenix', 'linux012', 'os213']],
  [COMPAQ_RT101, ['nt351', 'palmpc']],
  [COMPAQ_INTERNET, ['win98se']],
  [BEBOX, ['bebox']],
  [PRIUS, ['beos']],
  [ICL, ['drsnx']],
  [MODEL_F, ['vision', 'msdoswin1', 'bootos']],
  [THINKPAD, ['ninefront', 'openbsd']],
  [K380, ['haiku', 'ravynos', 'olo', 'win11']],
  [KB216, ['sculpt', 'serenityos']],
  [VIC20, ['vic20']],
  [C64, ['c64', 'c64basic']],
  [C128, ['c128']],
  [PLUS4, ['plus4']],
  [PET2001, ['pet2001']],
  [CBM8032, ['cbm8032']],
  [CBM610, ['cbm2']],
  [A500, ['amiga']],
  [A1000, ['a1000']],
  [A3000, ['a3000', 'amix']],
  [ATARI_ST, ['atarist']],
  [ATARI_TT, ['ataritt']],
  [ATARI_800XL, ['atari800xl']],
  [APPLE_IIE, ['apple2e']],
  [APPLE_IIE_F2, ['apple2']],
  [APPLE_IIGS, ['apple2gs']],
  [SPECTRUM, ['zxspectrum']],
  [ZX81, ['zx81']],
  [QL, ['sinclairql']],
  [BBC, ['bbcmicro', 'armeval']],
  [ARCHIMEDES, ['riscos3']],
  [CPC, ['amstradcpc']],
  [ORIC, ['oricatmos']],
  [DRAGON, ['dragon32']],
  [SAM, ['samcoupe']],
  [KC85, ['kc854']],
  [NMS8250, ['msx2']],
  [NMS8250_SYMBOS, ['symbos']],
  [SVI728, ['svi728']],
  [SVI738, ['svi738']],
  [SV328, ['svi328', 'svi328cpm']],
  [TURBO_R, ['msxturbor']],
  [KAYPRO, ['cpm22']],
  [MPF2, ['mpf2']],
  [M0110, ['macsys1']],
  [LISA, ['lisa']],
  [EXTENDED_II, ['aux', 'macos753', 'copland', 'g3aio']],
  [APPLE_PRO, ['macos9', 'macosx', 'g4cube']],
  [APPLE_WHITE, ['g5', 'xserve']],
  [APPLE_ALUMINIUM, ['xserve2008']],
  [HP_ENHANCED, ['hpuxvue', 'c3700']],
  [HP_ITF, ['hp370']],
  [SGI_AT101, ['irix', 'indigo2']],
  [SGI_INDY, ['indyr4400']],
  [SGI_GRANITE, ['o2', 'octane', 'onyx2']],
  [SGI_SLATE, ['fuel']],
  [SUN_TYPE_5, ['sunos414', 'v120', 'blade1000', 'ultra80', 'ultra45', 'ultra40']],
  [SUN_TYPE_7, ['solaris']],
  [SUN_COMPACT_1, ['voyager']],
  [NEXT, ['nextstep']],
  [NEWS, ['newsos']],
  [FM_TOWNS, ['fmtowns']],
  [ALTO, ['alto']],
  [STAR, ['star']],
  [XEROX_6085, ['daybreak']],
  [XEROX_1186, ['medley']],
  [PERQ, ['perq']],
  [VT100, ['pdp11', 'vax43bsd']],
  [VT100_PACKS, ['decos']],
  [VT52, ['its']],
  [VIP7801, ['multics']],
  [IBM3278, ['mvs38']],
  [DIALOGUE_80, ['crayconsole', 'craystation']],
  [VT340, ['besm6']],
  [CDC6600, ['cdc6600']],
  [SOROBAN, ['pdp1']],
  [TELETYPE_33, ['pdp7']],
  [TRS80, ['trs80m3']],
  [SYMBOLICS, ['symbolics']],
  [APOLLO, ['domainos']],
];
const BOARDS = new Map(STATIONS.flatMap(([board, ids]) => ids.map((id) => [id, board] as const)));

export const boardFor = (stationId: string): Board | undefined => BOARDS.get(stationId);
