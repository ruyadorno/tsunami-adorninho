// Writes the levels as JSON for the painter of their pictures (tools/art/build_game.py ground).
//
//   node tools/levels/export.mjs
//
// The painter needs what is underfoot, where the houses stand and what hour it is, and takes them
// from the game's own level data through this file, so that the picture cannot disagree with it.
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = fileURLToPath(new URL('../..', import.meta.url));
const server = await createServer({ root, configFile: false, appType: 'custom', logLevel: 'error', server: { middlewareMode: true, hmr: false, ws: false }, optimizeDeps: { noDiscovery: true, include: [] } });
try {
  const { LEVELS } = await server.ssrLoadModule('/src/levels/index.ts');
  const { housesOf } = await server.ssrLoadModule('/src/game/level.ts');
  const out = LEVELS.map((level) => ({ ...level, houses: housesOf(level) }));
  const dir = new URL('../art/out/', import.meta.url);
  mkdirSync(dir, { recursive: true });
  writeFileSync(new URL('levels.json', dir), JSON.stringify(out));
  console.log(`wrote tools/art/out/levels.json (${out.length} levels)`);
} finally {
  await server.close();
}
