// Finds a way through each level and writes them all to src/levels/ways.ts.
//
//   node tools/levels/solve.mjs          every level
//   node tools/levels/solve.mjs 4 7      only these, keeping the ways the others have
//
// A way is the buttons held, step by step. It wakes everybody, trips on nothing, loses nobody to
// the wave, and of the ways that do all that it is one that takes most of the pão de queijo with
// the fewest presses. It is found by trying every sensible press every fifteenth of a second and
// keeping the few hundred best runs at each moment (a beam search), with the game's own rules.
// tests/levels.test.ts plays what is written here, so run this after changing a level or a move,
// and look at what it prints: a level it cannot solve is a level nobody can finish clean.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const root = fileURLToPath(new URL('../..', import.meta.url));
const server = await createServer({ root, configFile: false, appType: 'custom', logLevel: 'error', server: { middlewareMode: true, hmr: false, ws: false }, optimizeDeps: { noDiscovery: true, include: [] } });
const EVERY = 4; // steps between decisions
const BEAM = 420;
const L = 1, J = 2, R = 4;

try {
  const { LEVELS } = await server.ssrLoadModule('/src/levels/index.ts');
  const { begin, step, fork, gapOf } = await server.ssrLoadModule('/src/game/run.ts');
  const { held } = await server.ssrLoadModule('/src/game/bot.ts');
  const { WAYS } = await server.ssrLoadModule('/src/levels/ways.ts');
  const { peopleIn } = await server.ssrLoadModule('/src/game/level.ts');
  const { FLIP, LINE, WHISTLE } = await server.ssrLoadModule('/src/tuning.ts');
  const idle = { left: false, right: false, jump: false, pressed: { left: false, right: false, jump: false } };
  const only = process.argv.slice(2).map(Number);
  const ways = { ...WAYS };

  /** Plays the masks of one decision on a copy. Returns undefined when the run is spoilt. */
  const advance = (node, masks) => {
    const run = fork(node.run);
    let before = node.before;
    let changes = node.changes;
    let last = node.mask;
    for (const mask of masks) {
      before = held(mask, before);
      if (mask !== last) changes += 1;
      last = mask;
      step(run, before);
      for (const h of run.happened) {
        if (h.what !== 'stumble' && h.what !== 'lost' && h.what !== 'caught' && h.what !== 'soft') continue;
        why[h.what] = (why[h.what] ?? 0) + 1;
        return undefined;
      }
      if (run.mode === 'safe') break;
    }
    return { run, before, mask: last, changes, masks, parent: node };
  };

  /** Why runs were given up, counted over the last moments of a search: what to look at when no way is found. */
  let why = {};

  const solve = (level) => {
    const things = level.things;
    const people = things.map((t, i) => (t.kind === 'person' ? i : -1)).filter((i) => i >= 0);
    let beam = [{ run: begin(level), before: idle, mask: 0, changes: 0, masks: [], parent: undefined }];
    let done;
    let reached = 0;
    for (let tick = 0; tick < (90 * 60) / EVERY && beam.length > 0 && !done; tick++) {
      const next = new Map();
      if (tick % 8 === 0) why = {};
      for (const node of beam) {
        const run = node.run;
        const holding = (node.mask & J) !== 0;
        const options = [];
        for (const side of [0, L, R]) {
          if (run.mode === 'air') {
            options.push(Array(EVERY).fill(side | (holding ? J : 0)));
            if (holding) options.push(Array(EVERY).fill(side));
            if (run.flip === 0 && run.z >= FLIP.from) options.push([side, side | J, side | J, side | J]);
          } else {
            options.push(Array(EVERY).fill(side));
            options.push([side | J, ...Array(EVERY - 1).fill(side | J)].map((m, k) => (holding && k === 0 ? side : m)));
            options.push([holding ? side : side | J, side | J, side, side]);
          }
        }
        if (run.mode === 'run') {
          options.push([L, 0, L, L], [R, 0, R, R]);
        }
        if (run.mode === 'spin' || run.mode === 'recover') options.push([J, J, J, J]);
        for (const masks of options) {
          const child = advance(node, masks);
          if (!child) continue;
          const r = child.run;
          // Somebody left behind asleep is not this way.
          // (Unless a lifeguard who is still ahead will whistle for them.)
          const behind = r.y - LINE.reach.ry - 4;
          const guards = people.filter((i) => things[i].who === 'salvavidas' && !r.gone[i] && things[i].y >= behind);
          if (people.some((i) => !r.gone[i] && things[i].y < behind && !guards.some((g) => Math.abs(things[g].y - things[i].y) <= WHISTLE.reach))) {
            why.passed = (why.passed ?? 0) + 1;
            continue;
          }
          if (r.mode === 'safe') {
            if (r.line.length === people.length && (!done || score(child) > score(done))) done = child;
            continue;
          }
          const key = `${Math.round(r.x / 4)}|${Math.round(r.vx / 34)}|${r.mode}|${Math.round(r.z / 8)}|${r.flip > 0 ? 1 : 0}|${child.mask & J}|${r.stats.pao >> 1}|${Math.floor(gapOf(r) / 5)}`;
          const there = next.get(key);
          if (!there || score(child) > score(there)) next.set(key, child);
        }
      }
      for (const n of next.values()) reached = Math.max(reached, n.run.y);
      if (process.env.SEE && tick % (Number(process.env.SEE) || 20) === 0) console.log(`  y ${Math.round(reached)}: ${next.size} runs, crates ${Math.max(0, ...[...next.values()].map((n) => n.run.stats.crates))}, gap ${Math.max(0, ...[...next.values()].map((n) => gapOf(n.run))).toFixed(1)} m, line ${Math.max(0, ...[...next.values()].map((n) => n.run.line.length))}, x ${Math.round(Math.min(...[...next.values()].map((n) => n.run.x)))}..${Math.round(Math.max(...[...next.values()].map((n) => n.run.x)))}, given up for ${JSON.stringify(why)}`);
      // The best runs of each kind are kept, and not only the best of all: a run that went out of
      // its way for a crate is behind for a moment, and is the only one left when the big wave comes.
      // A kind is how many crates it has opened, how far ahead of the water it is, which part of
      // the beach it is on and whether it is in the air.
      const kinds = new Map();
      for (const n of [...next.values()].toSorted((a, b) => guide(b, things, people) - guide(a, things, people))) {
        const kind = `${n.run.stats.crates}|${Math.floor(gapOf(n.run) / 5)}|${Math.floor(n.run.x / 48)}|${n.run.mode === 'air' ? 1 : 0}`;
        if (!kinds.has(kind)) kinds.set(kind, []);
        kinds.get(kind).push(n);
      }
      const each = Math.max(60, Math.ceil(BEAM / kinds.size));
      beam = [...kinds.values()].flatMap((runs) => runs.slice(0, each));
    }
    return done ?? { reached };
  };

  /** What makes one finished way better than another. */
  const score = (node) => node.run.stats.pao * 30 + node.run.stats.crates * 60 + node.run.tricks * 0.01 - node.changes * 3 + Math.min(20, node.run.stats.closest) * 4;
  /** What keeps a run in the beam: the same, and being on its way to whoever is next to wake. */
  const guide = (node, things, people) => {
    const r = node.run;
    const next = people.find((i) => !r.gone[i] && things[i].y >= r.y - LINE.reach.ry - 4);
    let pull = next === undefined || things[next].y - r.y > 260 ? 0 : Math.abs(things[next].x - r.x) * 1.2;
    // With the water not far behind, a crate that stops it or throws it back is somewhere to be going too.
    if (gapOf(r) < 17) {
      const crate = things.findIndex((t, i) => t.kind === 'crate' && t.holds !== 'pao' && !r.gone[i] && t.y > r.y + 8 && t.y - r.y < 140);
      if (crate >= 0) pull += Math.abs(things[crate].x - r.x) * 0.8;
    }
    // Where the wave keeps up with him, the ground a crate wins is what gets a run to the end.
    // Whoever is woken is worth more than being on the way to the next one, or the runs that have
    // just missed somebody would crowd out the ones that did not.
    return score(node) - pull + Math.min(20, gapOf(r)) * 6 + r.line.length * 400;
  };

  const record = (node) => {
    const masks = [];
    for (let n = node; n; n = n.parent) masks.unshift(...n.masks);
    const keys = [];
    for (const mask of masks) {
      const last = keys[keys.length - 1];
      if (last && last[1] === mask) last[0] += 1;
      else keys.push([1, mask]);
    }
    return keys;
  };

  let failed = 0;
  for (const level of LEVELS) {
    if (only.length > 0 && !only.includes(level.n)) continue;
    const t0 = Date.now();
    const found = solve(level);
    if (!found.run) {
      failed += 1;
      console.log(`level ${level.n}: NO WAY FOUND that wakes everybody and trips on nothing. The best runs got to y ${Math.round(found.reached)} of ${level.finish}, and ended by: ${JSON.stringify(why)}.`);
      continue;
    }
    const r = found.run;
    ways[level.n] = { keys: record(found) };
    console.log(`level ${level.n}: ${r.t.toFixed(1)} s, ${r.line.length}/${peopleIn(level)} people, ${r.stats.pao} pão, ${r.stats.crates} crates, ${r.stats.jumps} jumps, closest ${r.stats.closest.toFixed(1)} m, ${found.changes} presses, score ${r.score}  (${((Date.now() - t0) / 1000).toFixed(1)} s to find)`);
  }

  const lines = Object.keys(ways).map(Number).toSorted((a, b) => a - b).map((n) => `  ${n}: { keys: ${JSON.stringify(ways[n].keys)} },`);
  writeFileSync(new URL('../../src/levels/ways.ts', import.meta.url), `import type { Way } from '../game/bot';

/**
 * A way through each level that wakes everybody and trips on nothing, for the tests. Each is the
 * buttons held, as runs of steps: [how many steps, which buttons], with Left 1, Jump 2 and Right 4.
 * Written by \`node tools/levels/solve.mjs\`: do not edit it by hand, run that again.
 */
export const WAYS: Readonly<Record<number, Way>> = {
${lines.join('\n')}
};
`);
  if (failed) process.exitCode = 1;
} finally {
  await server.close();
}
