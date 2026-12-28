// The recorded drives, and which one each machine is heard with (docs/lab/DRIVE-SOUNDS.md).
import type { DriveName } from '../../three/streamClient/drives';
import type { Kit } from './voice';

const JSONS = import.meta.glob<Kit>('./kits/*.json', { eager: true, import: 'default' });
const SOUNDS = import.meta.glob<string>('./kits/*.flac', { eager: true, import: 'default', query: '?url' });

/** What a case takes away from the sound of a drive inside it. */
const [IN_CASE_HZ, IN_CASE] = [5000, 0.6];
interface Heard { kit: string; level: number; hz?: number }
const inside = (kit: string, level = 1): Heard => ({ kit, level: level * IN_CASE, hz: IN_CASE_HZ });
const outside = (kit: string, level = 1): Heard => ({ kit, level });

/** By station and drive. A machine that is not here is silent: it has no moving disk, or no recording fits it. */
export const DRIVES_OF: Record<string, Partial<Record<DriveName, Heard>>> = {
  // Home computers
  a1000: { fd0: inside('amiga'), fd1: outside('amiga') },
  amiga: { fd0: inside('amiga'), fd1: outside('amiga') },
  a3000: { fd0: inside('teacfd235a'), hd: inside('ps1') },
  amigaos35: { fd0: inside('teacfd235c'), hd: inside('hdddosbox') },
  amix: { fd0: inside('teacfd235a'), hd: inside('ps1') },
  amstradcpc: { fd0: inside('cpc3') },
  apple2: { fd0: outside('disk2'), fd1: outside('disk2') },
  apple2e: { fd0: outside('disk2'), fd1: outside('disk2') },
  apple2gs: { fd0: outside('ps1fd35') },
  armeval: { fd0: outside('bbc525') },
  atarist: { fd0: inside('bem35') },
  bbcmicro: { fd0: outside('bbc525') },
  c128: { fd0: outside('alps1541') },
  c64: { fd0: outside('newtronics') },
  c64basic: { fd0: outside('newtronics') },
  msx2: { fd0: inside('mitsumid359') },
  msxturbor: { fd0: inside('mitsumid359') },
  riscos3: { fd0: inside('bem35'), hd: inside('ps55') },
  samcoupe: { fd0: inside('necfd1231a'), fd1: inside('necfd1231a') },
  symbos: { fd0: inside('mitsumid359') },
  vic20: { fd0: outside('newtronicsold') },
  // Early machines for work
  cbm2: { fd0: outside('sa400'), fd1: outside('sa400') },
  cbm8032: { fd0: outside('sa400'), fd1: outside('sa400') },
  cpm22: { fd0: inside('fd55'), fd1: inside('fd55') },
  pet2001: { fd0: outside('sa400'), fd1: outside('sa400') },
  trs80m3: { fd0: inside('sa400'), fd1: inside('sa400') },
  // PCs
  beos: { fd0: inside('necfd1231b'), hd: inside('wd102aa') },
  fmtowns: { fd0: inside('teacfd235a'), fd1: inside('teacfd235a') },
  freebsd411: { fd0: inside('samsungsfd321'), hd: inside('wd102aa') },
  freedos: { fd0: inside('teacfd235c'), hd: inside('hdddosbox') },
  linux012: { fd0: inside('teacfd235a'), hd: inside('ps1') },
  minix2: { fd0: inside('mitsumid359'), hd: inside('ps55') },
  msdoswin1: { fd0: inside('ibm525'), hd: inside('ps55') },
  nt351: { fd0: inside('teacfd235a'), hd: inside('ps55') },
  nt4: { fd0: inside('teacfd235c'), hd: inside('hdddosbox') },
  oberon: { fd0: inside('mitsumid359'), hd: inside('hdddosbox') },
  os213: { fd0: inside('ps1fd35'), hd: inside('ps1') },
  os2warp: { fd0: inside('ps1fd35'), hd: inside('hdddosbox') },
  palmpc: { fd0: inside('mitsumid359'), hd: inside('hdddosbox') },
  pcgeos: { fd0: inside('teacfd235a'), hd: inside('ps1') },
  ps2m80: { fd0: inside('alps'), hd: inside('ps1') },
  proliant380: { fd0: inside('teacfd235c'), hd: inside('wd102aa') },
  redhat62: { fd0: inside('samsungsfd321'), hd: inside('wd102aa') },
  slackware: { fd0: inside('mitsumid359'), hd: inside('hdddosbox') },
  suse64: { fd0: inside('samsungsfd321'), hd: inside('wd102aa') },
  win2000: { fd0: inside('necfd1231b'), hd: inside('wd102aa') },
  win311: { fd0: inside('teacfd235a'), hd: inside('ps55') },
  win95: { fd0: inside('mitsumid359'), hd: inside('hdddosbox') },
  win98se: { fd0: inside('samsungsfd321'), hd: inside('wd102aa') },
  winxp: { fd0: inside('necfd1231c'), hd: inside('hdddosbox') },
  xenix: { fd0: inside('ju475'), hd: inside('ps1') },
  chokanji: { fd0: inside('teacfd235c'), hd: inside('wd102aa') },
  debian22: { fd0: inside('mitsumid359'), hd: inside('wd102aa') },
  kolibrios: { fd0: inside('necfd1231c'), hd: inside('hdddosbox') },
  netbsd14: { fd0: inside('mitsumid359'), hd: inside('hdddosbox') },
  pcbsd: { hd: inside('toshibahdwr') },
  qnx: { hd: inside('toshibahdwr') },
  reactos: { fd0: inside('necfd1231c'), hd: inside('toshibahdwr') },
  redstar2: { hd: inside('toshibahdwr') },
  redstar3: { hd: inside('toshibahdwr') },
  rhapsody: { fd0: inside('necfd1231a'), hd: inside('hdddosbox') },
  solaris: { hd: inside('wd102aa') },
  ubuntu: { fd0: inside('necfd1231c'), hd: inside('wd102aa') },
  // Workstations and Macintoshes
  aix432: { hd: inside('hdddosbox') },
  aux: { hd: inside('ps1') },
  blade1000: { hd: inside('hdddosbox') },
  c3700: { hd: inside('hdddosbox') },
  domainos: { hd: inside('ps1') },
  fuel: { hd: inside('hdddosbox') },
  g4cube: { hd: inside('wd102aa') },
  g5: { hd: inside('toshibahdwr') },
  g3aio: { hd: inside('wd102aa') },
  hpuxvue: { hd: inside('hdddosbox') },
  indyr4400: { hd: inside('ps1') },
  irix: { hd: inside('ps1') },
  macos753: { hd: inside('ps1') },
  macos9: { hd: inside('wd102aa') },
  macosx: { hd: inside('wd102aa') },
  newsos: { fd0: inside('ps1fd35'), hd: inside('ps55') },
  nextstep: { hd: inside('ps1') },
  o2: { hd: inside('hdddosbox') },
  octane: { hd: inside('hdddosbox') },
  sunos414: { hd: inside('ps55') },
  tru64: { hd: inside('hdddosbox') },
  p5550q: { hd: inside('toshibahdwr') },
  ultra45: { hd: inside('toshibahdwr') },
  xserve: { hd: inside('toshibahdwr') },
  ultra80: { hd: inside('wd102aa') },
  v120: { hd: inside('hdddosbox') },
  w2kalpha: { hd: inside('hdddosbox') },
};

export const kitNames = () => Object.keys(JSONS).map((path) => path.slice('./kits/'.length, -'.json'.length));

const loaded = new Map<string, Promise<{ kit: Kit; buffer: AudioBuffer }>>();

export function loadKit(ctx: BaseAudioContext, name: string) {
  let kit = loaded.get(name);
  if (!kit) {
    kit = fetch(SOUNDS[`./kits/${name}.flac`])
      .then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(`${name}: ${answer.status}`))))
      .then((bytes) => ctx.decodeAudioData(bytes))
      .then((buffer) => ({ kit: JSONS[`./kits/${name}.json`], buffer }));
    loaded.set(name, kit);
    // Offline for a moment: the next one who comes asks again.
    kit.catch(() => loaded.delete(name));
  }
  return kit;
}
