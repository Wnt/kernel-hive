// How long the graphics card works on a picture, where the browser tells (Chrome and Edge on a computer).
import type { WebGLRenderer } from 'three';

interface Timer { TIME_ELAPSED_EXT: number }

export class CardClock {
  private timer: Timer | null;
  private gl: WebGL2RenderingContext;
  private asked: WebGLQuery[] = [];
  /** Milliseconds of the last picture whose time is known; null before, or where nothing is told. */
  last: number | null = null;

  constructor(renderer: WebGLRenderer) {
    this.gl = renderer.getContext() as WebGL2RenderingContext;
    this.timer = this.gl.getExtension('EXT_disjoint_timer_query_webgl2') as Timer | null;
  }

  time<T>(draw: () => T): T {
    const { gl, timer, asked } = this;
    // The answer comes some pictures later; nobody waits for it.
    while (asked.length && gl.getQueryParameter(asked[0], gl.QUERY_RESULT_AVAILABLE)) {
      const query = asked.shift()!;
      this.last = (gl.getQueryParameter(query, gl.QUERY_RESULT) as number) / 1e6;
      gl.deleteQuery(query);
    }
    const query = timer && asked.length < 8 ? gl.createQuery() : null;
    if (!query || !timer) return draw();
    gl.beginQuery(timer.TIME_ELAPSED_EXT, query);
    try {
      return draw();
    } finally {
      gl.endQuery(timer.TIME_ELAPSED_EXT);
      asked.push(query);
    }
  }
}
