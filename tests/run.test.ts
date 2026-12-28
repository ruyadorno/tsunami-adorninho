import { describe, expect, it } from 'vitest';
import type { Level, Thing } from '../src/game/level';
import { type Buttons, IDLE, begin, follower, gapOf, multiplier, step, tally } from '../src/game/run';
import { FLIP, LEAP, LINE, PAYS, RUN, SPIN, STEP, WAVE } from '../src/tuning';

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
    expect(run.y - behind.y).toBeCloseTo(RUN.speed * LINE.spacing, 0);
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
