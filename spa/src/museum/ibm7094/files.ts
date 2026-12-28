// The few calls of WASI that s709 makes, over files that are only in memory.

interface File { data: Uint8Array; size: number }
interface Open { file?: File; at: number; folder?: true }

const [OK, NOT_OPEN, NOT_THERE, NO_SEEKING] = [0, 8, 44, 29];
const [CREATE, EMPTY] = [1, 8];
/** What may be written into one file: a program that prints for ever is stopped long before. */
const MOST = 32 * 1024 * 1024;

export class Files {
  private files = new Map<string, File>();
  private open: (Open | null)[] = [{ at: 0 }, { at: 0 }, { at: 0 }, { at: 0, folder: true }];
  memory!: WebAssembly.Memory;

  constructor(files: Record<string, Uint8Array>, private args: string[]) {
    for (const [name, data] of Object.entries(files)) this.files.set(name, { data, size: data.length });
  }

  /** How long a file is, and what is in it from a place on. */
  size(name: string) { return this.files.get(name)?.size ?? 0; }
  read(name: string, from = 0) {
    const file = this.files.get(name);
    return file ? file.data.slice(from, file.size) : new Uint8Array();
  }

  private get view() { return new DataView(this.memory.buffer); }
  private get bytes() { return new Uint8Array(this.memory.buffer); }

  private strings(list: string[], at: number, text: number) {
    const { view, bytes } = this;
    let to = text;
    list.forEach((one, i) => {
      view.setUint32(at + 4 * i, to, true);
      for (const sign of `${one}\0`) { bytes[to] = sign.charCodeAt(0); to += 1; }
    });
    return OK;
  }

  private sizes(list: string[], count: number, size: number) {
    this.view.setUint32(count, list.length, true);
    this.view.setUint32(size, list.reduce((sum, one) => sum + one.length + 1, 0), true);
    return OK;
  }

  /** Goes through the pieces of memory that a read or a write names, and tells how much of them was used. */
  private pieces(list: number, count: number, told: number, piece: (at: number, size: number) => number) {
    let all = 0;
    for (let i = 0; i < count; i += 1) all += piece(this.view.getUint32(list + 8 * i, true), this.view.getUint32(list + 8 * i + 4, true));
    this.view.setUint32(told, all, true);
    return OK;
  }

  private write(open: Open, from: number, size: number) {
    const { file } = open;
    if (!file) return size; // the emulator's own words, which nobody reads
    const end = open.at + size;
    if (end > MOST) throw new Error('too much written');
    if (end > file.data.length) {
      const more = new Uint8Array(Math.max(end, 2 * file.data.length));
      more.set(file.data);
      file.data = more;
    }
    file.data.set(this.bytes.subarray(from, from + size), open.at);
    open.at = end;
    file.size = Math.max(file.size, end);
    return size;
  }

  private pathOpen(at: number, size: number, how: number, told: number) {
    const name = new TextDecoder().decode(this.bytes.slice(at, at + size));
    let file = this.files.get(name);
    if (!file) {
      if (!(how & CREATE)) return NOT_THERE;
      file = { data: new Uint8Array(4096), size: 0 };
      this.files.set(name, file);
    }
    if (how & EMPTY) file.size = 0;
    this.view.setUint32(told, this.open.push({ file, at: 0 }) - 1, true);
    return OK;
  }

  private stat(fd: number, at: number) {
    const open = this.open[fd];
    if (!open) return NOT_OPEN;
    this.bytes.fill(0, at, at + 24);
    this.bytes[at] = open.folder ? 3 : open.file ? 4 : 2;
    this.bytes.fill(0xff, at + 8, at + 24); // it may do anything
    return OK;
  }

  imports(): WebAssembly.ModuleImports {
    const file = (fd: number) => this.open[fd]?.file;
    const known: Record<string, (...args: never[]) => number> = {
      args_get: (at: number, text: number) => this.strings(this.args, at, text),
      args_sizes_get: (count: number, size: number) => this.sizes(this.args, count, size),
      environ_get: () => OK,
      environ_sizes_get: (count: number, size: number) => this.sizes([], count, size),
      random_get: (at: number, size: number) => { this.bytes.fill(7, at, at + size); return OK; },
      clock_time_get: (_id: number, _by: bigint, told: number) => { this.view.setBigUint64(told, BigInt(0), true); return OK; },
      poll_oneoff: () => OK, // it never sleeps: the page gives it its time
      proc_exit: (code: number) => { throw new Error(`s709 ended with ${code}`); },
      fd_prestat_get: (fd: number, told: number) => {
        if (!this.open[fd]?.folder) return NOT_OPEN;
        this.view.setUint32(told, 0, true);
        this.view.setUint32(told + 4, 1, true);
        return OK;
      },
      fd_prestat_dir_name: (_fd: number, at: number) => { this.bytes[at] = 46; return OK; },
      fd_fdstat_get: (fd: number, at: number) => this.stat(fd, at),
      fd_fdstat_set_flags: () => OK,
      path_open: (_fd: number, _look: number, at: number, size: number, how: number, _r1: bigint, _r2: bigint, _flags: number, told: number) => (
        this.pathOpen(at, size, how, told)),
      fd_close: (fd: number) => { this.open[fd] = null; return OK; },
      fd_seek: (fd: number, by: bigint, from: number, told: number) => {
        const open = this.open[fd];
        if (!open?.file) return NO_SEEKING;
        open.at = Number(by) + [0, open.at, open.file.size][from];
        this.view.setBigUint64(told, BigInt(open.at), true);
        return OK;
      },
      fd_read: (fd: number, list: number, count: number, told: number) => this.pieces(list, count, told, (at, size) => {
        const [open, from] = [this.open[fd]!, file(fd)];
        if (!from) return 0;
        const piece = from.data.subarray(open.at, Math.min(from.size, open.at + size));
        this.bytes.set(piece, at);
        open.at += piece.length;
        return piece.length;
      }),
      fd_write: (fd: number, list: number, count: number, told: number) => (
        this.pieces(list, count, told, (at, size) => this.write(this.open[fd]!, at, size))),
    };
    return known as WebAssembly.ModuleImports;
  }
}
