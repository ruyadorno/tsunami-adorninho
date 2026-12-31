import { describe, expect, it } from 'vitest';
import type { Level, Thing } from '../src/game/level';
import { type Buttons, IDLE, begin, follower, fork, gapOf, multiplier, step, tally } from '../src/game/run';
import { FLIP, LEAP, LINE, PAYS, PUSH, RUN, SOFT, SPIN, STEP, STUMBLE, SURF, WAVE, WIND } from '../src/tuning';

const level = (things: Thing[] = [], more: Partial<Level> = {}): Level => ({
  n: 0,
  place: 'seafront',
  hour: 'morning',
  length: 4000,
  finish: 3600,
  start: { x: 120, y: 200 },
  gap: 12,
  wave: 54,
  flowers: [0, 1, 2],
  things,
  ground: [{ ground: 'sand', from: 0, to: 4000 }],
  teaches: [],
  ...more,
});

const hold = (b: Partial<Omit<Buttons, 'pressed'>>, pressed: Partial<Buttons['pressed']> = {}): Buttons => ({ ...IDLE, ...b, pressed: { ...IDLE.pressed, ...pressed } });
const press = (name: 'left' | 'right' | 'jump'): Buttons => hold({ [name]: true }, { [name]: true });
const wait = (run: ReturnType<typeof begin>, seconds: number, b: Buttons = IDLE): void => {
  for (let i = 0; i < Math.round(seconds / STEP); i++) step(run, b);
};

describe('the run', () => {
  it('goes down the level by itself and the wave follows a little slower', () => {
    const run = begin(level());
    wait(run, 2);
    expect(run.y).toBeCloseTo(200 + RUN.speed * 2, 0);
    expect(gapOf(run)).toBeGreaterThan(12);
  });

  it('carves while a side is held and keeps a little of the turn after', () => {
    const run = begin(level());
    wait(run, 0.5, hold({ right: true }));
    const x = run.x;
    expect(x).toBeGreaterThan(140);
    wait(run, 0.5);
    expect(run.x).toBeGreaterThan(x);
    expect(run.vx).toBe(0);
  });

  it('never keeps the wave further behind than it is allowed to be', () => {
    const run = begin(level());
    wait(run, 30);
    expect(gapOf(run)).toBeLessThan(WAVE.far + 1);
  });
});

describe('the hop', () => {
  const castle: Thing = { kind: 'low', sprite: 'castle-big', x: 120, y: 260, rx: 14, ry: 6, h: 9 };

  it('trips on something low and loses ground to the wave', () => {
    const tripped = begin(level([castle]));
    const clean = begin(level());
    wait(tripped, 2);
    wait(clean, 2);
    expect(tripped.y).toBeLessThan(clean.y - 15);
    expect(gapOf(tripped)).toBeLessThan(gapOf(clean) - 3);
  });

  it('clears it with a held jump', () => {
    const run = begin(level([castle]));
    wait(run, 0.72);
    step(run, press('jump'));
    wait(run, 1.2, hold({ jump: true }));
    expect(run.y).toBeCloseTo(200 + RUN.speed * (0.72 + 1.2) + RUN.speed * STEP, 0);
  });

  it('clears it with a tap too, when the tap is well timed', () => {
    const run = begin(level([{ ...castle, ry: 4 }]));
    wait(run, 0.78);
    step(run, press('jump'));
    wait(run, 1.2);
    expect(run.y).toBeCloseTo(200 + RUN.speed * (0.78 + 1.2) + RUN.speed * STEP, 0);
  });

  it('is shorter when the button is let go', () => {
    const air = (held: boolean): number => {
      const run = begin(level());
      step(run, press('jump'));
      let steps = 0;
      while (run.mode === 'air' && steps++ < 200) step(run, hold({ jump: held }));
      return steps;
    };
    expect(air(false)).toBeLessThan(air(true) - 5);
  });
});

describe('the flip', () => {
  it('pays for a clean landing, times the line', () => {
    const run = begin(level());
    step(run, press('jump'));
    wait(run, 0.15, hold({ jump: true }));
    step(run, press('jump'));
    expect(run.flip).toBeGreaterThan(0);
    wait(run, 1.2);
    expect(run.mode).toBe('run');
    expect(run.score).toBe(FLIP.pays);
    expect(run.tricks).toBe(FLIP.pays);
  });

  it('pays nothing when he comes down on something', () => {
    const run = begin(level([{ kind: 'low', sprite: 'isopor', x: 120, y: 200 + RUN.speed * 0.78, rx: 20, ry: 10, h: 8 }]));
    step(run, press('jump'));
    wait(run, 0.15, hold({ jump: true }));
    step(run, press('jump'));
    wait(run, 1.2);
    expect(run.score).toBe(0);
  });
});

describe('the spin', () => {
  const twice = (run: ReturnType<typeof begin>, side: 'left' | 'right'): void => {
    step(run, press(side));
    wait(run, 0.08);
    step(run, press(side));
  };

  it('is a side pressed twice, and goes much further than a carve in the same time', () => {
    const spun = begin(level());
    twice(spun, 'right');
    expect(spun.mode).toBe('spin');
    wait(spun, SPIN.time + 0.05);
    const carved = begin(level());
    wait(carved, 0.08 + SPIN.time + 0.05, hold({ right: true }));
    expect(spun.x - 120).toBeGreaterThan(50);
    expect(spun.x).toBeGreaterThan(carved.x + 15);
  });

  it('is not made by two presses far apart', () => {
    const run = begin(level());
    step(run, press('left'));
    wait(run, SPIN.window + 0.1);
    step(run, press('left'));
    expect(run.mode).toBe('run');
  });

  it('lets a moving thing through and is paid for it', () => {
    const crab: Thing = { kind: 'mover', sprite: 'crab', x: 150, y: 200 + RUN.speed * 0.2, from: 149, to: 151, speed: 1, rx: 7, ry: 4, h: 6 };
    const run = begin(level([crab]));
    twice(run, 'right');
    wait(run, 0.6);
    expect(run.happened.length).toBe(0);
    expect(run.tricks).toBe(SPIN.dodge);
    expect(run.mode).toBe('run');
  });

  it('becomes a long leap with a jump, all the way across', () => {
    const run = begin(level([], { start: { x: 40, y: 200 } }));
    twice(run, 'right');
    wait(run, 0.2);
    step(run, press('jump'));
    expect(run.leaping).toBe(true);
    wait(run, 1);
    expect(run.x - 40).toBeGreaterThan(130);
    expect(run.tricks).toBe(LEAP.pays);
  });
});

describe('the line', () => {
  const sleeper: Thing = { kind: 'person', who: 'banhista', doing: 'sleep', x: 140, y: 260 };

  it('grows when he passes somebody close, and multiplies what he collects', () => {
    const run = begin(level([sleeper, { kind: 'pao', x: 120, y: 320 }]));
    wait(run, 2.2);
    expect(run.line).toEqual([0]);
    expect(multiplier(run)).toBe(2);
    expect(run.score).toBe(PAYS.pao * 2);
  });

  it('follows where he went, a beat behind', () => {
    const run = begin(level([sleeper]));
    wait(run, 3);
    const behind = follower(run, 0);
    expect(Math.abs(run.y - behind.y - RUN.speed * LINE.spacing)).toBeLessThanOrEqual(1);
  });

  it('loses its last person to the wave first, and him only at the end', () => {
    const run = begin(level([sleeper], { gap: 8, wave: 64 }));
    const seen: string[] = [];
    for (let i = 0; i < 60 * 20 && run.mode !== 'caught'; i++) {
      step(run, IDLE);
      for (const h of run.happened) seen.push(h.what);
    }
    expect(seen.filter((w) => w === 'wake' || w === 'lost' || w === 'caught')).toEqual(['wake', 'lost', 'caught']);
  });
});

describe('crates and parasols', () => {
  it('opens a crate he lands on and trips on one he runs into', () => {
    const crate: Thing = { kind: 'crate', colour: 'blue', holds: 'freeze', x: 120, y: 200 + RUN.speed * 0.45, };
    const landed = begin(level([crate]));
    step(landed, press('jump'));
    wait(landed, 0.6, hold({ jump: true }));
    expect(landed.gone[0]).toBe(true);
    expect(landed.frozen).toBeGreaterThan(0);
    const ran = begin(level([crate]));
    wait(ran, 0.6);
    expect(ran.gone[0]).toBe(false);
    expect(ran.mode).toBe('stumble');
  });

  it('bounces off a parasol he comes down on', () => {
    const run = begin(level([{ kind: 'parasol', sprite: 'parasol-red', x: 120, y: 200 + RUN.speed * 0.4 }]));
    step(run, press('jump'));
    wait(run, 0.5, hold({ jump: true }));
    expect(run.mode).toBe('air');
    expect(run.z).toBeGreaterThan(15);
  });
});

describe('the end of a level', () => {
  it('is safe past the finish and counts what he brought', () => {
    const run = begin(level([{ kind: 'person', who: 'turista', doing: 'idle', x: 130, y: 240 }], { finish: 400 }));
    wait(run, 5);
    expect(run.mode).toBe('safe');
    const t = tally(run, 3);
    expect(t.people).toBe(PAYS.person);
    expect(t.lives).toBe(3 * PAYS.life);
    expect(t.total).toBe(t.people + t.wave + t.lives);
  });
});

describe('what the later levels bring', () => {
  const sleeper = (x: number, y: number, who: 'banhista' | 'salvavidas' | 'vendedor' | 'caramelo' = 'banhista'): Thing => ({ kind: 'person', who, doing: 'idle', x, y });

  it('runs the line two abreast, so eight people are no longer than four', () => {
    const run = begin(level([sleeper(130, 230), sleeper(130, 250), sleeper(130, 270), sleeper(130, 290)]));
    wait(run, 4);
    expect(run.line.length).toBe(4);
    expect(follower(run, 0).y).toBe(follower(run, 1).y);
    expect(follower(run, 0).x).toBeLessThan(follower(run, 1).x);
    expect(Math.abs(run.y - follower(run, 3).y - RUN.speed * LINE.spacing * 2)).toBeLessThanOrEqual(1);
  });

  it('brings the wave closer in a surge, after saying so', () => {
    const calm = begin(level());
    const surged = begin(level([], { surges: [{ at: 320, long: 1.5 }] }));
    const seen: string[] = [];
    for (let i = 0; i < 60 * 5; i++) {
      step(calm, IDLE);
      step(surged, IDLE);
      for (const h of surged.happened) seen.push(h.what);
    }
    expect(seen).toEqual(['surge-warn', 'surge', 'surge-end']);
    expect(surged.stats.closest).toBeLessThan(calm.stats.closest - 5);
  });

  it('ends the warning of a surge he rides out on a board', () => {
    const run = begin(level([{ kind: 'board', x: 120, y: 300 }], { surges: [{ at: 420, long: 1.5 }] }));
    const seen: string[] = [];
    for (let i = 0; i < 60 * 6; i++) {
      step(run, IDLE);
      for (const h of run.happened) if (h.what.startsWith('surge')) seen.push(h.what);
    }
    expect(seen).toEqual(['surge-warn', 'surge-end']);
  });

  it('turns late on wet ground, and goes on turning after the button is let go', () => {
    const dry = begin(level());
    const wet = begin(level([], { rain: true }));
    for (const run of [dry, wet]) wait(run, 0.1, hold({ right: true }));
    expect(wet.vx).toBeLessThan(dry.vx * 0.6);
    for (const run of [dry, wet]) {
      wait(run, 0.3, hold({ right: true }));
      wait(run, 0.3);
    }
    expect(wet.vx).toBeGreaterThan(0);
    expect(dry.vx).toBe(0);
  });

  it('keeps him between the houses, and trips whoever arrives in front of a wall', () => {
    const alley = { from: 260, to: 600, ways: [[90, 150]] as const };
    const through = begin(level([], { alleys: [alley] }));
    wait(through, 1.2);
    wait(through, 3, hold({ right: true }));
    expect(through.x).toBeLessThan(150);
    expect(through.stats.stumbles).toBe(0);
    const wall = begin(level([], { alleys: [alley], start: { x: 30, y: 200 } }));
    wait(wall, 2);
    expect(wall.stats.stumbles).toBe(1);
    expect(wall.x).toBeGreaterThan(90);
  });

  it('takes the nearer way at a fork', () => {
    const fork2 = { from: 260, to: 600, ways: [[20, 100], [140, 220]] as const };
    const run = begin(level([], { alleys: [fork2], start: { x: 190, y: 200 } }));
    wait(run, 1.2);
    wait(run, 3, hold({ left: true }));
    expect(run.x).toBeGreaterThan(140);
  });

  it('drives traffic one way and round again', () => {
    const kombi: Thing = { kind: 'mover', sprite: 'kombi', x: -40, y: 900, from: -40, to: 280, speed: 100, rx: 22, ry: 6, h: 28, loop: true };
    const run = begin(level([kombi]));
    const seen: number[] = [];
    for (let i = 0; i < 60 * 5; i++) {
      step(run, IDLE);
      seen.push(run.moverX[0]!);
    }
    expect(Math.max(...seen)).toBeGreaterThan(280);
    // It never turns back: every step is forward, but for the one where it comes round.
    expect(seen.filter((x, i) => i > 0 && x < seen[i - 1]!).length).toBe(1);
  });

  it('throws something from the wave that slides past him, and a spin lets it through', () => {
    const cooler: Thing = { kind: 'thrown', sprite: 'isopor', x: 120, y: 260, speed: 130, rx: 9, ry: 6, h: 12 };
    const hit = begin(level([cooler]));
    wait(hit, 4);
    expect(hit.stats.stumbles).toBe(1);
    expect(hit.gone[0]).toBe(true);
    const aside = begin(level([cooler]));
    wait(aside, 1.2);
    wait(aside, 0.5, hold({ left: true }));
    wait(aside, 3);
    expect(aside.stats.stumbles).toBe(0);
  });

  it('throws the wave back with the red crate, and gives a life with the heart', () => {
    const at = 200 + RUN.speed * 0.5;
    const run = begin(level([{ kind: 'crate', colour: 'red', holds: 'push', x: 120, y: at }, { kind: 'crate', colour: 'heart', holds: 'life', x: 120, y: at + RUN.speed * 1.6 }]));
    const seen: string[] = [];
    const play = (seconds: number, b: Buttons): void => {
      for (let i = 0; i < Math.round(seconds / STEP); i++) {
        step(run, b);
        for (const h of run.happened) seen.push(h.what);
      }
    };
    step(run, press('jump'));
    const before = gapOf(run);
    play(0.9, hold({ jump: true }));
    expect(gapOf(run)).toBeGreaterThan(before + PUSH.metres / 2);
    play(0.5, IDLE);
    step(run, press('jump'));
    play(0.9, hold({ jump: true }));
    expect(seen).toContain('push');
    expect(seen).toContain('life');
  });

  it('rides the wave on the surfboard: nothing trips him, and it sets him down ahead of it', () => {
    const run = begin(level([{ kind: 'board', x: 120, y: 230 }, { kind: 'low', sprite: 'castle-big', x: 120, y: 330, rx: 14, ry: 4, h: 9 }, sleeper(130, 215)]));
    wait(run, 1);
    expect(run.surf).toBeGreaterThan(0);
    expect(gapOf(run)).toBeLessThan(4);
    wait(run, SURF.time);
    expect(run.surf).toBe(0);
    expect(run.stats.stumbles).toBe(0);
    expect(run.line.length).toBe(1);
    expect(gapOf(run)).toBeGreaterThan(SURF.after - 2);
  });

  it('wakes everybody near with the lifeguard, and counts the picolé vendor twice', () => {
    const run = begin(level([sleeper(130, 260, 'salvavidas'), sleeper(30, 300), sleeper(220, 340, 'vendedor'), sleeper(30, 700)], { finish: 500 }));
    wait(run, 6);
    expect(run.mode).toBe('safe');
    expect(run.line.length).toBe(3);
    expect(tally(run, 0).people).toBe(4 * PAYS.person);
  });

  it('fetches pão de queijo near the line once Caramelo is in it', () => {
    const run = begin(level([sleeper(130, 240, 'caramelo'), { kind: 'pao', x: 134, y: 300 }, { kind: 'pao', x: 150, y: 330 }]));
    wait(run, 3);
    expect(run.stats.pao).toBe(1);
  });

  it('can be played on from a copy without touching the original', () => {
    const run = begin(level([sleeper(130, 240)]));
    wait(run, 2);
    const copy = fork(run);
    wait(copy, 1, hold({ left: true }));
    expect(run.x).toBe(120);
    expect(copy.x).toBeLessThan(100);
    expect(copy.line).toEqual(run.line);
  });
});

describe('the line and the wave', () => {
  it('closes up when the water is at its heels, and only then loses its last', () => {
    const people: Thing[] = Array.from({ length: 6 }, (_, k) => ({ kind: 'person', who: 'banhista', doing: 'idle', x: 120, y: 220 + k * 14 }));
    const run = begin(level(people, { wave: 60 }));
    wait(run, 3);
    expect(run.line.length).toBe(6);
    const loose = run.y - follower(run, 5).y;
    // The foam comes to where the last row would be: they close up, and nobody is taken.
    run.waveY = run.y - loose + 4;
    wait(run, 0.1);
    expect(run.line.length).toBe(6);
    expect(run.y - follower(run, 5).y).toBeLessThan(loose - 4);
    // Closer than they can close up, it takes the last.
    run.waveY = run.y - 3 * LINE.tight * RUN.speed + 2;
    wait(run, 0.1);
    expect(run.line.length).toBeLessThan(6);
  });

  it('lets a long thing through once a spin has begun to let it through', () => {
    const coach: Thing = { kind: 'mover', sprite: 'coach', x: 120, y: 300, from: 120, to: 121, speed: 0.001, rx: 80, ry: 12, h: 60 };
    const run = begin(level([coach]));
    run.y = 300 - 12 - 12;
    step(run, press('left'));
    wait(run, 0.05);
    step(run, press('left'));
    expect(run.mode).toBe('spin');
    wait(run, 0.9);
    expect(run.stats.stumbles).toBe(0);
    expect(run.stats.dodges).toBe(1);
  });
});

describe('what a stumble costs', () => {
  /** Sandcastles in his way, one after another, each far enough on for the last stumble to be over. */
  const castles = (n: number): Thing[] => Array.from({ length: n }, (_, i): Thing => ({ kind: 'low', sprite: 'castle-big', x: 120, y: 280 + i * 110, rx: 14, ry: 6, h: 9 }));
  const play = (things: Thing[], more: Partial<Level> = {}): ReturnType<typeof begin> => {
    const run = begin(level(things, { gap: 16, wave: 59, ...more }));
    for (let i = 0; i < 60 * 9 && run.mode !== 'caught'; i++) step(run, IDLE);
    return run;
  };

  it('is about seven metres, and running wins next to none of it back', () => {
    const clean = play([]);
    const once = play(castles(1));
    expect(once.stats.stumbles).toBe(1);
    const cost = gapOf(clean) - gapOf(once);
    expect(cost).toBeGreaterThan(6.5);
    expect(cost).toBeLessThan(8.5);
    // Three of them are more than the furthest ahead he can ever be.
    expect(3 * cost).toBeGreaterThan(WAVE.far);
    expect((RUN.speed - 59) * STUMBLE.time).toBeLessThan(1);
  });

  it('lets him get away with two', () => {
    const run = play(castles(2));
    expect(run.stats.stumbles).toBe(2);
    expect(run.mode).not.toBe('caught');
    expect(gapOf(run)).toBeLessThan(5);
  });

  it('lets the wave have him at the third, from the start of a level or from as far ahead as he can be', () => {
    expect(play(castles(3)).mode).toBe('caught');
    expect(play(castles(3), { gap: WAVE.far }).mode).toBe('caught');
  });
});

describe('the end of the wave', () => {
  const sleeper: Thing = { kind: 'person', who: 'banhista', doing: 'sleep', x: 120, y: 260 };
  const short = (things: Thing[] = [], more: Partial<Level> = {}): Level => level(things, { finish: 700, length: 828, wave: 59, gap: 16, ...more });

  it('breaks when he is near the deck, and stops short of it', () => {
    const run = begin(short());
    const seen: string[] = [];
    let at = 0;
    for (let i = 0; i < 60 * 12 && run.mode !== 'safe'; i++) {
      step(run, IDLE);
      for (const h of run.happened) {
        seen.push(h.what);
        if (h.what === 'break') at = run.y;
      }
    }
    expect(seen).toEqual(['break', 'safe']);
    expect(700 - at).toBeGreaterThan(WAVE.breaks - 2);
    expect(run.waveY).toBeLessThanOrEqual(700 - WAVE.short);
    // What the gap pays is what it was when the wave broke.
    expect(tally(run, 0).wave).toBe(Math.floor(run.kept) * PAYS.metre);
    expect(run.kept).toBeGreaterThan(15);
  });

  it('reaches nobody once it has broken, whatever he trips on', () => {
    const castle: Thing = { kind: 'low', sprite: 'castle-big', x: 120, y: 600, rx: 14, ry: 6, h: 9 };
    const run = begin(short([sleeper, castle], { gap: 3 }));
    const seen: string[] = [];
    for (let i = 0; i < 60 * 14 && run.mode !== 'safe' && run.mode !== 'caught'; i++) {
      step(run, IDLE);
      for (const h of run.happened) seen.push(h.what);
      if (run.broken) expect(run.waveY).toBeLessThan(follower(run, 0).y);
    }
    expect(seen.filter((w) => ['wake', 'lost', 'caught', 'break', 'stumble', 'safe'].includes(w))).toEqual(['wake', 'break', 'stumble', 'safe']);
    expect(run.line).toHaveLength(1);
  });

  it('gives back after a surge what the surge took', () => {
    const calm = begin(level([], { wave: 59 }));
    const surged = begin(level([], { wave: 59, surges: [{ at: 320, long: 1.5 }] }));
    for (let i = 0; i < 60 * 4; i++) for (const run of [calm, surged]) step(run, IDLE);
    expect(gapOf(surged)).toBeLessThan(gapOf(calm) - 5);
    for (let i = 0; i < 60 * 4; i++) for (const run of [calm, surged]) step(run, IDLE);
    expect(gapOf(surged)).toBeCloseTo(gapOf(calm), 1);
  });
});

describe('what the new levels bring', () => {
  const weed: Thing = { kind: 'soft', sprite: 'sargaco-big', x: 120, y: 320, rx: 25, ry: 9 };
  const gull: Thing = { kind: 'low', sprite: 'bandeirinhas', x: 120, y: 260, rx: 30, ry: 4, h: 0, fly: 11 };

  it('slows him on soft ground, without a stumble, and says so once', () => {
    const run = begin(level([weed]));
    const clean = begin(level());
    const seen: string[] = [];
    for (let i = 0; i < 60 * 5; i++) {
      step(run, IDLE);
      step(clean, IDLE);
      seen.push(...run.happened.map((h) => h.what));
    }
    // The length of the patch under his feet, at two thirds of his speed.
    const long = 2 * (weed.ry + RUN.body.ry);
    expect(Math.abs(clean.y - run.y - (long / SOFT.slow - long))).toBeLessThan(2);
    expect(run.stats.stumbles).toBe(0);
    expect(seen.filter((w) => w === 'soft')).toHaveLength(1);
    expect(gapOf(run)).toBeLessThan(gapOf(clean) - 2);
  });

  it('lets a jump over soft ground cost nothing', () => {
    const run = begin(level([weed]));
    const clean = begin(level());
    wait(run, 1.72);
    step(run, press('jump'));
    wait(run, 1.2, hold({ jump: true }));
    wait(clean, 1.72 + 1.2 + STEP);
    expect(run.y).toBeCloseTo(clean.y, 5);
    expect(run.soft).toBe(false);
  });

  it('lets him run under what flies, and trips whoever jumps into it', () => {
    const under = begin(level([gull]));
    wait(under, 2);
    expect(under.stats.stumbles).toBe(0);

    const into = begin(level([gull]));
    wait(into, 0.72);
    step(into, press('jump'));
    wait(into, 1, hold({ jump: true }));
    expect(into.stats.stumbles).toBe(1);
  });

  it('blows him across in gusts, harder in the air, and never while it lulls', () => {
    const windy = (): ReturnType<typeof begin> => begin(level([], { winds: [{ from: 230, to: 2000, push: 60 }] }));
    const run = windy();
    wait(run, 0.45);
    expect(run.x).toBe(120);
    const seen: number[] = [];
    for (let i = 0; i < Math.round((WIND.blow + 0.1) / STEP); i++) {
      step(run, IDLE);
      for (const h of run.happened) if (h.what === 'wind') seen.push(h.push);
    }
    expect(seen).toEqual([60]);
    expect(run.x).toBeGreaterThan(120 + 60 * WIND.blow * 0.9);
    const blown = run.x;
    wait(run, WIND.lull - 0.2);
    expect(run.x).toBeCloseTo(blown, 0);

    const ground = windy();
    const air = windy();
    wait(ground, 0.4);
    wait(air, 0.4);
    step(ground, IDLE);
    step(air, press('jump'));
    wait(ground, 0.5);
    wait(air, 0.5, hold({ jump: true }));
    expect(air.x - 120).toBeGreaterThan((ground.x - 120) * 1.3);
  });

  it('ends the warning of a big wave that the red crate throws back', () => {
    const run = begin(level([{ kind: 'crate', colour: 'red', holds: 'push', x: 120, y: 300 }], { wave: 59, surges: [{ at: 250, long: 3 }] }));
    const seen: string[] = [];
    wait(run, 1.2);
    step(run, press('jump'));
    for (let i = 0; i < 90; i++) {
      step(run, hold({ jump: i < 12 }));
      seen.push(...run.happened.map((h) => h.what));
    }
    expect(seen).toContain('push');
    expect(seen.indexOf('surge-end')).toBeGreaterThanOrEqual(0);
    expect(seen.indexOf('surge-end')).toBeLessThanOrEqual(seen.indexOf('push'));
    expect(run.surge).toBe(0);
  });

  it('remembers the longest line that rode a surfboard', () => {
    const sleeper = (x: number, y: number): Thing => ({ kind: 'person', who: 'banhista', doing: 'sleep', x, y });
    const run = begin(level([sleeper(130, 215), sleeper(110, 225), { kind: 'board', x: 120, y: 250 }]));
    wait(run, 1.5);
    expect(run.surf).toBeGreaterThan(0);
    expect(run.stats.surfLine).toBe(2);
  });
});
