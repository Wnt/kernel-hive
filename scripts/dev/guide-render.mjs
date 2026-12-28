// Draws the pages of the hall's paper guides as PNG files, without a browser:
//     NODE_PATH=<dir with @napi-rs/canvas> node scripts/dev/guide-render.mjs <out dir> <station|file.json> ...
// It runs the page's own drawing code (spa/src/museum/hall/manualPage.ts), so what does
// not fit here does not fit in the hall. Says how large each page's letters came out:
// under 34, or 40 on the first page, there are too many words (docs/lab/PAPER-GUIDES.md).
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire, registerHooks } from 'node:module';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const museum = join(dirname(fileURLToPath(import.meta.url)), '../../spa/src/museum');
const { createCanvas } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('@napi-rs/canvas');
const STUB = 'data:text/javascript,export const CanvasTexture = null, SRGBColorSpace = "", onceDrawn = null;';
registerHooks({
  resolve(name, context, next) {
    if (name === 'three' || name === './lean') return { url: STUB, shortCircuit: true };
    return next(name.startsWith('./') && !/\.\w+$/.test(name) ? `${name}.ts` : name, context);
  },
});
/** How large the words of a page came out: they are measured unseen first, and then written. */
let [measured, letters] = [false, 0];
globalThis.document = {
  createElement: () => {
    const canvas = createCanvas(1, 1);
    const pen = canvas.getContext('2d');
    const { fillText } = pen;
    pen.fillText = (...words) => {
      if (!pen.globalAlpha) measured = true;
      else if (measured) letters ||= Number(/^500 (\d+)px/.exec(pen.font)?.[1] ?? 0);
      fillText.apply(pen, words);
    };
    canvas.getContext = () => pen;
    return canvas;
  },
};
const { drawManual } = await import(join(museum, 'hall/manualPage.ts'));

const [out, ...guides] = process.argv.slice(2);
if (!guides.length) throw new Error('usage: guide-render.mjs <out dir> <station|file.json> ...');
mkdirSync(out, { recursive: true });
let bad = 0;
for (const guide of guides) {
  const manual = JSON.parse(readFileSync(guide.endsWith('.json') ? guide : join(museum, `manuals/${guide}.json`), 'utf8'));
  manual.pages.forEach((page, i) => {
    [measured, letters] = [false, 0];
    const canvas = drawManual(manual, i, '#9b3a37', 700);
    const path = join(out, `${basename(guide, '.json')}-${i + 1}.png`);
    writeFileSync(path, canvas.toBuffer('image/png'));
    const small = letters < (i ? 34 : 40);
    if (small) bad += 1;
    console.log(path, `letters ${letters}${small ? '  TOO MANY WORDS' : ''}`);
  });
}
process.exitCode = bad ? 1 : 0;
