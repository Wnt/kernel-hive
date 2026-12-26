// Works out normals beside the page: a tenth of a second for a large shape, in which
// a visitor who walks would stand still.
import { normalsOf } from './normals';

export interface NormalsAsk { id: number; at: Float32Array; index: Uint16Array | Uint32Array | null }
export interface NormalsAnswer { id: number; normals: Float32Array<ArrayBuffer> }

const post = (message: NormalsAnswer | 'ready', given: Transferable[] = []) => self.postMessage(message, { transfer: given });
self.onmessage = ({ data: { id, at, index } }: MessageEvent<NormalsAsk>) => {
  const normals = normalsOf(at, index);
  post({ id, normals }, [normals.buffer]);
};
post('ready');
