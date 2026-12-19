// The mod's draw, out of the app's engine.
//
//     node lab/backdrop/draw.mjs IN.json OUT.json [REPEAT]          timings: OUT also holds each draw's ms
//     deno run lab/backdrop/draw.mjs - -                            the mod's drawer: stdin to stdout
//
// IN is {snapshot, dark, placement}; OUT is scene()'s {list, W, H, middle, placement}.
import { Buffer } from 'node:buffer';
import fs from 'node:fs';
import process from 'node:process';
import { scene } from './mod/hooks/page.gen.ts';

const [src, dst, repeat] = process.argv.slice(2);
const read = async () => {
  if (src !== '-') return fs.readFileSync(src, 'utf8');
  const parts = [];
  for await (const part of process.stdin) parts.push(Buffer.from(part));
  return Buffer.concat(parts).toString('utf8');
};
const input = JSON.parse(await read());
const ms = [];
let got;
for (let i = 0; i < Number(repeat || 1); i++) {
  const t = performance.now();
  got = scene(input.snapshot, { dark: input.dark !== false, placement: input.placement || null });
  ms.push(performance.now() - t);
}
if (dst === '-') process.stdout.write(JSON.stringify(got));
else fs.writeFileSync(dst, JSON.stringify({ ...got, ms }));
