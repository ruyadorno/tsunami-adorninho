// Plays a tip (tools/levels/trace.mjs spin) or a level's way (tools/levels/trace.mjs 4) and prints
// what happened in it, step by step: for tuning a way by hand.
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = fileURLToPath(new URL('../..', import.meta.url));
const server = await createServer({ root, configFile: false, appType: 'custom', logLevel: 'error', server: { middlewareMode: true, hmr: false, ws: false }, optimizeDeps: { noDiscovery: true, include: [] } });
try {
  const { TIPS } = await server.ssrLoadModule('/src/levels/tips.ts');
  const { LEVELS } = await server.ssrLoadModule('/src/levels/index.ts');
  const { WAYS } = await server.ssrLoadModule('/src/levels/ways.ts');
  const { begin, step, IDLE } = await server.ssrLoadModule('/src/game/run.ts');
  const { botButtons } = await server.ssrLoadModule('/src/game/bot.ts');
  for (const name of process.argv.slice(2)) {
    const tip = TIPS.find((t) => t.id === name);
    const level = tip ? tip.level : LEVELS.find((l) => l.n === Number(name));
    const way = tip ? tip.way : WAYS[Number(name)];
    const long = tip ? tip.long : 90;
    const run = begin(level);
    let before = IDLE;
    console.log(`-- ${name}`);
    for (let i = 0; i < long * 60 && run.mode !== 'safe' && run.mode !== 'caught'; i++) {
      before = botButtons(run, way, before, i);
      step(run, before);
      for (const h of run.happened) console.log(`${String(i).padStart(4)}  x ${run.x.toFixed(0).padStart(3)}  y ${run.y.toFixed(0).padStart(4)}  z ${run.z.toFixed(0).padStart(2)}  ${h.what}${h.trick ? ` ${h.trick}` : ''}${h.thing !== undefined ? ` #${h.thing}` : ''}`);
    }
    console.log(`     ends at x ${run.x.toFixed(0)} y ${run.y.toFixed(0)}, ${JSON.stringify(run.stats)}`);
  }
} finally {
  await server.close();
}
