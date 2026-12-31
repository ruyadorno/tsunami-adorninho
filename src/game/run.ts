import { ALLEY, BOUNCE, CARVE, FETCH, FLIP, HOP, LEAP, LINE, PAYS, PUSH, RUN, SOFT, SPIN, STEP, STUMBLE, SURF, SURGE, WAVE, WET, WHISTLE, WIND } from '../tuning';
import { VIEW } from '../config';
import type { Alley, Level, Thing } from './level';

/**
 * The rules of a run, with no picture in them: where he is, what he is doing, where the wave is,
 * who is behind him and what it has all paid. `step` moves it one sixtieth of a second on.
 */

/** What the three buttons are doing in one step. */
export interface Buttons {
  left: boolean;
  right: boolean;
  jump: boolean;
  /** True in the step a button went down. */
  pressed: { left: boolean; right: boolean; jump: boolean };
}

export const IDLE: Buttons = { left: false, right: false, jump: false, pressed: { left: false, right: false, jump: false } };

export type Mode = 'run' | 'air' | 'spin' | 'recover' | 'stumble' | 'caught' | 'safe';

/** Where he was at one step, which is where somebody behind him will be. */
export interface Trace {
  x: number;
  y: number;
  z: number;
  vx: number;
  vz: number;
  flip: number;
  air: boolean;
}

export type Trick = 'flip' | 'leap' | 'bounce' | 'dodge' | 'crate';

export type Happening =
  | { what: 'hop' | 'land' | 'spin' | 'leap' | 'flip-start' | 'stumble' | 'freeze' | 'push' | 'life' | 'caught' | 'safe' }
  | { what: 'surge-warn' | 'surge' | 'surge-end' | 'surf' | 'surf-end' | 'whistle' | 'break' }
  /** He has run into soft ground, and a gust of wind has begun to blow on him: to the right above zero. */
  | { what: 'soft' }
  | { what: 'wind'; push: number }
  | { what: 'trick'; trick: Trick; points: number; chain: number; x: number; y: number }
  | { what: 'pao'; thing: number; points: number }
  | { what: 'crate' | 'board' | 'thrown'; thing: number }
  | { what: 'wake'; thing: number; side: -1 | 1 }
  | { what: 'lost'; who: number; x: number; y: number };

/** What a run was like, for the stickers and for the count. */
export interface Stats {
  stumbles: number;
  jumps: number;
  flips: number;
  spins: number;
  leaps: number;
  bounces: number;
  dodges: number;
  crates: number;
  /** People the wave took from the line. */
  lost: number;
  /** The smallest gap there was, in metres. */
  closest: number;
  /** The longest chain of tricks. */
  chain: number;
  /** The most things one spin went through. */
  spinThrough: number;
  /** The longest line there was when a flip landed. */
  flipLine: number;
  /** Flips that went over something driving by. */
  overTraffic: number;
  surfs: number;
  /** The most people there were behind him while he rode the board. */
  surfLine: number;
  pao: number;
}

export interface Run {
  level: Level;
  t: number;
  mode: Mode;
  x: number;
  y: number;
  /** How high he is off the ground. */
  z: number;
  vx: number;
  vz: number;
  /** Which way the spin or the leap goes. */
  side: -1 | 1;
  /** How long the mode he is in has left, where it has an end. */
  left: number;
  /** 0 with no flip on, else how far through the flip he is, up to 1. */
  flip: number;
  flipFor: number;
  leaping: boolean;
  /** True for a plain hop, which letting go of Jump cuts short. */
  short: boolean;
  /** Time since the spin ended, for a leap pressed a moment late. */
  sinceSpin: number;
  /** A jump pressed just before landing waits this long for the ground. */
  wantJump: number;
  /** When each side was last pressed, for the second press that makes a spin. */
  lastPress: { left: number; right: number };
  /** Until when nothing can trip him again. */
  mercy: number;
  waveY: number;
  frozen: number;
  /** How long the surge that is on has left. */
  surge: number;
  /** The ground the last surge took and the water has still to give back, in pixels. */
  owed: number;
  /** True once the wave has broken short of the deck, and the gap there was then, in metres. */
  broken: boolean;
  kept: number;
  /** The surges that have been announced, and those that have begun, by index in `level.surges`. */
  warned: boolean[];
  surged: boolean[];
  /** How long he has left on the surfboard. */
  surf: number;
  /** True while he is in seaweed or mud, which slows him. */
  soft: boolean;
  /** How hard the wind is pushing him now, in pixels a second: to the right above zero, and zero in a lull or out of it. */
  wind: number;
  /** The stretch of wind he is in, by index in `level.winds` (or -1), and for how long he has been in it. */
  zone: number;
  gust: number;
  /** Things that are gone: pão taken, crates opened, people woken, what was thrown and has slid away. By index in `level.things`. */
  gone: boolean[];
  /** Where each moving thing is now, by index: across for a mover, down the level for something thrown. */
  moverX: number[];
  thrownY: number[];
  /** What has paid its trick and will not pay it twice: a mover a spin went through, a parasol he bounced off. */
  dodged: boolean[];
  /** Who is behind him, first to last, by index in `level.things`. */
  line: number[];
  trace: Trace[];
  score: number;
  /** What tricks alone have paid. */
  tricks: number;
  chain: number;
  chainUntil: number;
  /** What the spin that is on has gone through, and whether the flip that is on has been over traffic. */
  through: number;
  over: boolean;
  stats: Stats;
  happened: Happening[];
}

export function begin(level: Level, score = 0): Run {
  const things = level.things;
  return {
    level,
    t: 0,
    mode: 'run',
    x: level.start.x,
    y: level.start.y,
    z: 0,
    vx: 0,
    vz: 0,
    side: 1,
    left: 0,
    flip: 0,
    flipFor: 1,
    leaping: false,
    short: false,
    sinceSpin: 9,
    wantJump: 0,
    lastPress: { left: -9, right: -9 },
    mercy: 0,
    waveY: level.start.y - level.gap * WAVE.metre,
    frozen: 0,
    surge: 0,
    owed: 0,
    broken: false,
    kept: 0,
    warned: (level.surges ?? []).map(() => false),
    surged: (level.surges ?? []).map(() => false),
    surf: 0,
    soft: false,
    wind: 0,
    zone: -1,
    gust: 0,
    gone: things.map(() => false),
    moverX: things.map((t) => (t.kind === 'mover' ? t.x : 0)),
    thrownY: things.map(() => Number.NaN),
    dodged: things.map(() => false),
    line: [],
    trace: [],
    score,
    tricks: 0,
    chain: 0,
    chainUntil: 0,
    through: 0,
    over: false,
    stats: { stumbles: 0, jumps: 0, flips: 0, spins: 0, leaps: 0, bounces: 0, dodges: 0, crates: 0, lost: 0, closest: level.gap, chain: 0, spinThrough: 0, flipLine: 0, overTraffic: 0, surfs: 0, surfLine: 0, pao: 0 },
    happened: [],
  };
}

/**
 * A copy that can be played on without touching the original, for whoever tries more than one
 * way from the same moment. Only as much of his path as the line can still need is kept.
 */
export function fork(run: Run): Run {
  return {
    ...run,
    lastPress: { ...run.lastPress },
    warned: [...run.warned],
    surged: [...run.surged],
    gone: [...run.gone],
    moverX: [...run.moverX],
    thrownY: [...run.thrownY],
    dodged: [...run.dodged],
    line: [...run.line],
    trace: run.trace.slice(-Math.ceil((LINE.spacing * (run.line.length / 2 + 2)) / STEP)),
    stats: { ...run.stats },
    happened: [],
  };
}

/** The gap to the water in metres, as the WAVE display shows it. */
export const gapOf = (run: Run): number => Math.max(0, (run.y - run.waveY) / WAVE.metre);

/** What everything he collects is multiplied by: one, and one more for each person behind him. */
export const multiplier = (run: Run): number => 1 + run.line.length;

/**
 * Where the person in place `k` of the line is. They run two abreast: each row is where he was
 * one more spacing ago, and its two are a step to either side of his path. The wave only gets the
 * last of them once they cannot close up any more.
 */
export function follower(run: Run, k: number): Trace {
  const row = Math.floor(k / 2) + 1;
  // With the water at their heels they close up: the rows share what room there is.
  const rows = Math.ceil(run.line.length / 2);
  const room = (run.y - run.waveY - LINE.heels) / Math.max(1, rows) / RUN.speed;
  // A spacing is so much ground, however fast he covered it.
  const want = run.y - row * Math.max(LINE.tight, Math.min(LINE.spacing, room)) * RUN.speed;
  let i = run.trace.length - 1;
  while (i > 0 && run.trace[i]!.y > want) i -= 1;
  const at = run.trace[i] ?? { x: run.x, y: run.y, z: 0, vx: 0, vz: 0, flip: 0, air: false };
  const aside = (k % 2 === 0 ? -1 : 1) * LINE.aside;
  return { ...at, x: Math.max(RUN.edge - 4, Math.min(VIEW - RUN.edge + 4, at.x + aside)) };
}

const over = (t: { x: number; y: number }, rx: number, ry: number, x: number, y: number): boolean => {
  const dx = (x - t.x) / (rx + RUN.body.rx);
  const dy = (y - t.y) / (ry + RUN.body.ry);
  return dx * dx + dy * dy < 1;
};

function pay(run: Run, points: number): number {
  const got = points * multiplier(run);
  run.score += got;
  return got;
}

/** A trick pays more when it follows another closely. */
function trick(run: Run, name: Trick, points: number): void {
  run.chain = run.t <= run.chainUntil ? Math.min(PAYS.chainMost, run.chain + 1) : 1;
  run.chainUntil = run.t + PAYS.chain;
  run.stats.chain = Math.max(run.stats.chain, run.chain);
  const got = pay(run, points * run.chain);
  run.tricks += got;
  run.happened.push({ what: 'trick', trick: name, points: got, chain: run.chain, x: run.x, y: run.y });
}

function stumble(run: Run, push = 0): void {
  // On the board the water carries him over whatever is in the way.
  if (run.t < run.mercy || run.surf > 0) return;
  run.mode = 'stumble';
  run.left = STUMBLE.time;
  run.mercy = run.t + STUMBLE.mercy;
  run.vx = push;
  run.vz = 0;
  run.z = 0;
  run.flip = 0;
  run.leaping = false;
  run.chain = 0;
  run.chainUntil = 0;
  run.stats.stumbles += 1;
  run.happened.push({ what: 'stumble' });
}

function jump(run: Run, up: number, short = false): void {
  run.mode = 'air';
  run.short = short;
  run.vz = up;
  run.z = Math.max(run.z, 0.01);
  run.wantJump = 0;
  run.over = false;
  run.stats.jumps += 1;
}

function open(run: Run, i: number, t: Extract<Thing, { kind: 'crate' }>): void {
  run.gone[i] = true;
  run.stats.crates += 1;
  run.happened.push({ what: 'crate', thing: i });
  trick(run, 'crate', PAYS.crate);
  // A wave that has broken already has nothing left to freeze or to throw back: the crate only pays.
  if (run.broken && t.holds !== 'life') return;
  if (t.holds === 'freeze') {
    run.frozen = WAVE.frozen;
    run.happened.push({ what: 'freeze' });
  } else if (t.holds === 'push') {
    run.waveY -= PUSH.metres * WAVE.metre;
    // A big wave that was on is thrown back with the rest, so its warning is over too.
    if (run.surge > 0) run.happened.push({ what: 'surge-end' });
    run.surge = 0;
    run.owed = 0;
    run.happened.push({ what: 'push' });
  } else if (t.holds === 'life') {
    run.happened.push({ what: 'life' });
  }
}

/** The stretch between houses he is in, if he is in one. */
function alleyAt(level: Level, y: number): Alley | undefined {
  return level.alleys?.find((a) => y >= a.from && y < a.to);
}

/** Between houses he is kept in one of the ways through, and whoever meets a wall head on is turned into the nearest one. */
function walls(run: Run): void {
  const alley = alleyAt(run.level, run.y);
  if (!alley) return;
  let best = alley.ways[0]!;
  let least = Infinity;
  for (const way of alley.ways) {
    const d = run.x < way[0] ? way[0] - run.x : run.x > way[1] ? run.x - way[1] : 0;
    if (d < least) {
      least = d;
      best = way;
    }
  }
  const lo = best[0] + ALLEY.edge;
  const hi = best[1] - ALLEY.edge;
  if (run.x >= lo && run.x <= hi) return;
  const out = run.x < lo ? lo - run.x : run.x - hi;
  // A brush against a wall only stops the turn. Arriving in front of one is a stumble, and a shove along it.
  if (out > ALLEY.edge + 2) stumble(run);
  const shove = Math.min(out, ALLEY.shove * STEP);
  run.x += run.x < lo ? shove : -shove;
  if (run.mode !== 'spin' && !run.leaping) run.vx = 0;
  else if (out <= ALLEY.edge + 2) run.x = run.x < lo ? lo : hi;
}

/** One step of his own moves: the buttons, then where they take him. */
function move(run: Run, b: Buttons): void {
  const dt = STEP;
  run.sinceSpin += dt;
  run.wantJump = b.pressed.jump ? HOP.buffer : Math.max(0, run.wantJump - dt);
  // Soft ground holds whoever is on it. The board rides over it, and so does a jump.
  let forward: number = run.surf > 0 ? SURF.speed : run.soft && run.mode !== 'air' ? RUN.speed * SOFT.slow : RUN.speed;

  // A side pressed twice is a spin. The first press has already begun a carve, so nothing waited for the second.
  for (const [name, side] of [['left', -1], ['right', 1]] as const) {
    if (!b.pressed[name]) continue;
    const again = run.t - run.lastPress[name] <= SPIN.window;
    run.lastPress[name] = run.t;
    if (again && run.mode === 'run') {
      run.mode = 'spin';
      run.side = side;
      run.left = SPIN.time;
      run.lastPress[name] = -9;
      run.through = 0;
      run.stats.spins += 1;
      run.happened.push({ what: 'spin' });
    }
  }

  const grip = run.level.rain ? WET.grip : 1;
  const steer = (b.right ? 1 : 0) - (b.left ? 1 : 0);
  const carve = (share: number): void => {
    if (steer !== 0) run.vx = Math.max(-CARVE.max, Math.min(CARVE.max, run.vx + steer * CARVE.accel * share * dt));
    else run.vx -= Math.sign(run.vx) * Math.min(Math.abs(run.vx), CARVE.brake * share * dt);
  };

  if (run.mode === 'run') {
    carve(grip);
    if (run.wantJump > 0) {
      const late = run.sinceSpin <= LEAP.grace;
      if (late) leap(run);
      else {
        jump(run, HOP.up, true);
        run.happened.push({ what: 'hop' });
      }
    }
  } else if (run.mode === 'spin') {
    run.vx = run.side * SPIN.speed;
    run.left -= dt;
    if (b.pressed.jump) leap(run);
    else if (run.left <= 0) {
      run.mode = 'recover';
      run.left = SPIN.recover;
      run.sinceSpin = 0;
      run.vx = 0;
    }
  } else if (run.mode === 'recover') {
    run.vx = 0;
    run.left -= dt;
    if (b.pressed.jump) leap(run);
    else if (run.left <= 0) run.mode = 'run';
  } else if (run.mode === 'air') {
    if (run.leaping) run.vx = run.side * LEAP.side;
    else carve(CARVE.air);
    if (b.pressed.jump && run.flip === 0 && run.z >= FLIP.from) {
      // The flip turns once over the time the new jump will take to come down.
      run.vz = FLIP.up;
      run.short = false;
      run.flipFor = (FLIP.up + Math.sqrt(FLIP.up * FLIP.up + 2 * HOP.gravity * run.z)) / HOP.gravity;
      run.flip = 0.0001;
      run.wantJump = 0;
      run.happened.push({ what: 'flip-start' });
    }
    // A hop let go early is a short one. A flip, a leap and a bounce go all the way.
    if (run.short && !b.jump && run.vz > HOP.cut) run.vz = HOP.cut;
    run.vz -= HOP.gravity * dt;
    run.z += run.vz * dt;
    if (run.flip > 0) run.flip = Math.min(1, run.flip + dt / run.flipFor);
  } else if (run.mode === 'stumble') {
    forward = RUN.speed * STUMBLE.slow;
    run.vx *= 0.9;
    run.left -= dt;
    if (run.left <= 0) run.mode = 'run';
  }

  // The wind is not a turn of his: it moves him across whatever he does, and more when his feet are
  // off the ground. It comes in gusts, and the first one as he runs into it.
  const winds = run.level.winds ?? [];
  const zone = winds.findIndex((w) => run.y >= w.from && run.y < w.to);
  run.gust = zone === run.zone ? run.gust + dt : 0;
  run.zone = zone;
  const wind = zone >= 0 && run.gust % (WIND.blow + WIND.lull) < WIND.blow ? winds[zone]!.push : 0;
  if (wind !== 0 && run.wind === 0) run.happened.push({ what: 'wind', push: wind });
  run.wind = wind;
  const blown = wind * (run.mode === 'air' ? WIND.air : 1);
  run.x = Math.max(RUN.edge, Math.min(VIEW - RUN.edge, run.x + (run.vx + blown) * dt));
  if (run.x === RUN.edge || run.x === VIEW - RUN.edge) run.vx = run.mode === 'spin' || run.leaping ? run.vx : 0;
  run.y += forward * dt;
  walls(run);
}

function leap(run: Run): void {
  jump(run, LEAP.up);
  run.leaping = true;
  run.vx = run.side * LEAP.side;
  run.stats.leaps += 1;
  run.happened.push({ what: 'leap' });
}

/** What he has come down on, if anything, and what that does. */
function land(run: Run): void {
  const things = run.level.things;
  const flipped = run.flip > 0;
  const leapt = run.leaping;
  run.z = 0;
  run.vz = 0;
  run.flip = 0;
  run.leaping = false;
  run.mode = 'run';
  run.happened.push({ what: 'land' });
  for (let i = 0; i < things.length; i++) {
    const t = things[i]!;
    if (run.gone[i]) continue;
    if (t.kind === 'crate' && over(t, 10, 8, run.x, run.y)) open(run, i, t);
    else if (t.kind === 'low' && t.fly === undefined && over(t, t.rx, t.ry, run.x, run.y)) return stumble(run);
    else if (t.kind === 'tall' && over(t, t.rx, t.ry, run.x, run.y)) return stumble(run);
    else if (t.kind === 'mover' && t.fly === undefined && over({ x: run.moverX[i]!, y: t.y }, t.rx, t.ry, run.x, run.y)) return stumble(run);
  }
  if (run.mode !== 'run') return;
  if (flipped) {
    run.stats.flips += 1;
    run.stats.flipLine = Math.max(run.stats.flipLine, run.line.length);
    if (run.over) run.stats.overTraffic += 1;
    trick(run, 'flip', FLIP.pays);
  }
  if (leapt) trick(run, 'leap', LEAP.pays);
  if (leapt) run.vx = run.side * CARVE.max * 0.5;
}

function wake(run: Run, i: number, side: -1 | 1): void {
  run.gone[i] = true;
  run.line.push(i);
  run.happened.push({ what: 'wake', thing: i, side });
}

/**
 * Something that moves has reached him: a spin lets it through, height clears it, anything else
 * trips. What flies is the other way up: it has only whoever is as high as it is.
 */
function meet(run: Run, i: number, h: number, fly?: number): void {
  if (fly !== undefined) {
    if (run.z >= fly) stumble(run);
    return;
  }
  // What a spin let through goes on through, however long it is.
  if (run.dodged[i]) return;
  if (run.mode === 'spin') {
    run.dodged[i] = true;
    run.through += 1;
    run.stats.dodges += 1;
    run.stats.spinThrough = Math.max(run.stats.spinThrough, run.through);
    trick(run, 'dodge', SPIN.dodge);
  } else if (run.z < h) stumble(run);
  else if (run.flip > 0 && h >= 20) run.over = true;
}

/** One step of everything he can touch. */
function touch(run: Run): void {
  const things = run.level.things;
  const onGround = run.mode === 'run' || run.mode === 'spin' || run.mode === 'recover' || run.mode === 'stumble';
  const fetches = run.line.some((i) => {
    const t = things[i]!;
    return t.kind === 'person' && t.who === 'caramelo';
  });
  let soft = false;
  for (let i = 0; i < things.length; i++) {
    const t = things[i]!;
    if (t.kind === 'mover') {
      const span = t.to - t.from;
      if (t.loop) {
        // It drives across, and round again from the other side after a moment out of view.
        const lap = Math.abs(span) + 80;
        const gone = (((Math.abs(t.x - t.from) + run.t * t.speed) % lap) + lap) % lap;
        run.moverX[i] = t.from + Math.sign(span) * gone;
      } else {
        // It walks whether he is near or not, back and forth between its two ends.
        const phase = ((run.t * t.speed) / span) % 2;
        run.moverX[i] = t.from + span * (phase < 1 ? phase : 2 - phase);
      }
    }
    if (run.gone[i]) continue;
    if (t.kind === 'thrown') {
      let at = run.thrownY[i]!;
      if (Number.isNaN(at)) {
        if (run.y < t.y) continue;
        at = run.waveY + 6;
        run.happened.push({ what: 'thrown', thing: i });
      }
      at += t.speed * STEP;
      run.thrownY[i] = at;
      if (at > run.y + 170) run.gone[i] = true;
      else if (over({ x: t.x, y: at }, t.rx, t.ry, run.x, run.y)) meet(run, i, t.h);
      else run.dodged[i] = false;
      continue;
    }
    if (Math.abs(t.y - run.y) > 40) continue;
    switch (t.kind) {
      case 'pao':
        if (over(t, fetches ? FETCH.reach : 6, fetches ? FETCH.reach : 6, run.x, run.y)) {
          run.gone[i] = true;
          run.stats.pao += 1;
          run.happened.push({ what: 'pao', thing: i, points: pay(run, PAYS.pao) });
        }
        break;
      case 'person':
        if (run.mode !== 'stumble' && over(t, LINE.reach.rx, LINE.reach.ry, run.x, run.y)) {
          wake(run, i, t.x < run.x ? -1 : 1);
          if (t.who !== 'salvavidas') break;
          // The lifeguard blows the whistle, and everybody near gets up at once.
          run.happened.push({ what: 'whistle' });
          for (let k = 0; k < things.length; k++) {
            const other = things[k]!;
            if (other.kind === 'person' && !run.gone[k] && Math.abs(other.y - t.y) <= WHISTLE.reach) wake(run, k, other.x < run.x ? -1 : 1);
          }
        }
        break;
      case 'low':
        if (t.fly !== undefined) {
          if (run.z >= t.fly && over(t, t.rx, t.ry, run.x, run.y)) stumble(run);
        } else if (run.z < t.h && over(t, t.rx, t.ry, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 30);
        break;
      case 'soft':
        if (onGround && run.surf <= 0 && over(t, t.rx, t.ry, run.x, run.y)) soft = true;
        break;
      case 'tall':
        // Too tall to get over and too solid to get through: he is turned aside as well as tripped.
        if (over(t, t.rx, t.ry, run.x, run.y)) {
          stumble(run);
          run.x += (run.x < t.x ? -1 : 1) * 150 * STEP;
        }
        break;
      case 'crate':
        if (onGround && over(t, 10, 8, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 40);
        break;
      case 'board':
        if (onGround && over(t, 9, 7, run.x, run.y)) {
          run.gone[i] = true;
          run.surf = SURF.time;
          if (run.surge > 0) run.happened.push({ what: 'surge-end' });
          run.surge = 0;
          run.stats.surfs += 1;
          run.happened.push({ what: 'board', thing: i }, { what: 'surf' });
        }
        break;
      case 'parasol':
        // One parasol throws him up once: at the top of that bounce he is still over its far edge.
        if (run.mode === 'air' && run.vz < 0 && !run.dodged[i] && over(t, BOUNCE.reach, BOUNCE.reach * 0.6, run.x, run.y)) {
          run.dodged[i] = true;
          run.vz = BOUNCE.up;
          run.short = false;
          run.flip = 0;
          run.stats.bounces += 1;
          trick(run, 'bounce', BOUNCE.pays);
        } else if (onGround && over(t, 3, 2, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 50);
        break;
      case 'mover':
        if (over({ x: run.moverX[i]!, y: t.y }, t.rx, t.ry, run.x, run.y)) meet(run, i, t.h, t.fly);
        else run.dodged[i] = false;
        break;
      default:
        break;
    }
  }
  if (soft && !run.soft) run.happened.push({ what: 'soft' });
  run.soft = soft;
}

/** Where the last of the line is, or he himself with nobody behind him. */
function tail(run: Run): number {
  return run.line.length > 0 ? follower(run, run.line.length - 1).y : run.y;
}

/**
 * Where the front of a broken wave is a moment later: it runs on slower and slower and stops short
 * of the deck, and never comes past `behind`. The scene asks too, once the run is over.
 */
export function spent(waveY: number, level: Level, behind: number, dt: number): number {
  const stop = level.finish - WAVE.short;
  const on = waveY + Math.min(level.wave, Math.max(0, stop - waveY) * WAVE.spent) * dt;
  return Math.max(waveY, Math.min(on, stop, behind));
}

/** One step of the wave, and of whoever it reaches. */
function chase(run: Run): void {
  const dt = STEP;
  const surges = run.broken ? [] : (run.level.surges ?? []);
  surges.forEach((s, k) => {
    if (!run.warned[k] && run.y >= s.at - RUN.speed * SURGE.warn) {
      run.warned[k] = true;
      run.happened.push({ what: 'surge-warn' });
    }
    if (!run.surged[k] && run.y >= s.at) {
      run.surged[k] = true;
      // On a board he rides it out: what was announced is over without having come.
      if (run.surf > 0) {
        run.happened.push({ what: 'surge-end' });
        return;
      }
      run.surge = s.long;
      run.happened.push({ what: 'surge' });
    }
  });

  if (!run.broken && run.y >= run.level.finish - WAVE.breaks) {
    // High ground ahead: the wall of water comes down, and what is left of it reaches nobody.
    run.broken = true;
    run.kept = gapOf(run);
    // A surge that is on, or only announced, is over with the wave.
    if (run.surge > 0 || run.warned.some((w, k) => w && !run.surged[k])) run.happened.push({ what: 'surge-end' });
    run.surged = run.warned.map((w, k) => w || run.surged[k] === true);
    run.surge = 0;
    run.frozen = 0;
    if (run.surf > 0) {
      run.surf = 0;
      run.happened.push({ what: 'surf-end' });
    }
    run.happened.push({ what: 'break' });
  }
  if (run.broken) {
    run.waveY = spent(run.waveY, run.level, Math.min(run.y, tail(run)) - LINE.heels, dt);
    return;
  }

  if (run.surf > 0) {
    // On the board the wave is the ride: it stays at his heels and takes nobody.
    run.stats.surfLine = Math.max(run.stats.surfLine, run.line.length);
    run.surf = Math.max(0, run.surf - dt);
    run.waveY = run.y - SURF.heels;
    if (run.surf === 0) {
      run.waveY = run.y - SURF.after * WAVE.metre;
      run.happened.push({ what: 'surf-end' });
    }
    return;
  }

  if (run.frozen > 0) run.frozen = Math.max(0, run.frozen - dt);
  else if (run.surge > 0) {
    run.surge = Math.max(0, run.surge - dt);
    run.waveY += SURGE.speed * dt;
    run.owed += (SURGE.speed - run.level.wave) * dt;
    if (run.surge === 0) run.happened.push({ what: 'surge-end' });
  } else {
    const far = gapOf(run) > WAVE.far;
    // After a surge the water draws back what it took.
    const back = Math.min(run.owed, SURGE.back * dt);
    run.owed -= back;
    run.waveY += (far ? WAVE.catchUp : run.level.wave) * dt - back;
  }
  run.stats.closest = Math.min(run.stats.closest, gapOf(run));
  // It takes the last of the line first: they float off, and what he collects is worth less.
  while (run.line.length > 0) {
    const last = follower(run, run.line.length - 1);
    if (last.y > run.waveY) break;
    const who = run.line.pop()!;
    run.stats.lost += 1;
    run.happened.push({ what: 'lost', who, x: last.x, y: last.y });
  }
  if (run.waveY >= run.y) {
    run.mode = 'caught';
    run.happened.push({ what: 'caught' });
  }
}

/** Moves the run on by one step. What happened in it is in `run.happened` until the next step. */
export function step(run: Run, buttons: Buttons): Run {
  run.happened = [];
  if (run.mode === 'caught' || run.mode === 'safe') return run;
  run.t += STEP;
  const wasAir = run.mode === 'air';
  move(run, buttons);
  if (wasAir && run.mode === 'air' && run.z <= 0) land(run);
  touch(run);
  run.trace.push({ x: run.x, y: run.y, z: run.z, vx: run.vx, vz: run.vz, flip: run.flip, air: run.mode === 'air' });
  if (run.y >= run.level.finish && run.mode !== 'air') {
    run.mode = 'safe';
    run.surf = 0;
    run.happened.push({ what: 'safe' });
    return run;
  }
  chase(run);
  return run;
}

/** What somebody brought to the deck pays there: the picolé vendor brings the cart, and pays double. */
function worth(run: Run, i: number): number {
  const t = run.level.things[i]!;
  return t.kind === 'person' && t.who === 'vendedor' ? 2 * PAYS.person : PAYS.person;
}

/** What the end of a level pays, line by line. Tricks were paid as they were done and are only shown. */
export function tally(run: Run, lives: number): { people: number; wave: number; tricks: number; lives: number; total: number } {
  const people = run.line.reduce((sum, i) => sum + worth(run, i), 0);
  // The gap that counts is the one he had when the wave broke.
  const wave = Math.floor(run.broken ? run.kept : gapOf(run)) * PAYS.metre;
  const forLives = lives * PAYS.life;
  return { people, wave, tricks: run.tricks, lives: forLives, total: people + wave + forLives };
}
